"""Try one pending incremental recovery only after the ordinary CDEC queue."""

from __future__ import annotations

import json
from dataclasses import dataclass
from unittest.mock import patch

import replay
from fdmr_adapters import cdec
from replay import CASES, CONTROL, PLANS, Grace, trial


@dataclass(frozen=True)
class Request:
    url: str
    sites: tuple[str, ...]
    parameters: tuple[str, ...]
    rate: str
    start: int
    end: int


class Capture:
    """Observe an already requested URL without issuing a second ordinary GET."""

    def __init__(self, client):
        self.client = client
        self.last = None

    def get_json(self, url):
        self.last = url
        return self.client.get_json(url)


class Resume(Grace):
    """Use the actual recovery branch, sensor conversion and held-time filters."""

    def __init__(self, store, client, url):
        super().__init__(store, client)
        self.url = url

    def _pages(self, stations, by_number, start, end, duration):
        # Recheck after ordinary jobs, then reuse the existing process reservation.
        if (
            self._has_recoverable_gap(
                stations, tuple(by_number.values()), duration, start, end
            )
            and cdec._reserve_empty_probe()
        ):
            yield from self._probe(self.url, stations, by_number, duration, start, end)


class Deferred(Grace):
    prefer_more_sites = False

    def __init__(self, store, client):
        super().__init__(store, Capture(client))
        self.pending = None

    def _has_recoverable_gap(self, stations, parameters, duration, start, end):
        arguments = (stations, parameters, duration, start, end)
        if CONTROL._has_recoverable_gap(self, *arguments):
            return True
        if not super()._has_recoverable_gap(*arguments):
            return False
        if self.pending is None or (
            self.prefer_more_sites and len(set(stations)) > len(set(self.pending.sites))
        ):
            self.pending = Request(
                self.client.last,
                tuple(stations),
                tuple(parameters),
                duration,
                start,
                end,
            )
        return False

    def finish(self):
        q = self.pending
        if q is None or cdec.monotonic() < cdec._next_empty_probe:
            return
        reader = Resume(self.store, self.client, q.url)
        reader.fetch_many(q.sites, q.parameters, q.start, q.end, q.rate)


class Widest(Deferred):
    prefer_more_sites = True


def outage_day(readers):
    """24 independent launches with one unchanged cache and no new reply."""
    out = {}
    initial = replay.NOW
    for plan in ("gauge-H", "contested"):
        out[plan] = {}
        for label, reader in readers.items():
            totals = {"jobs": 0, "probes": 0, "calls": 0}
            for hour in range(24):
                with patch.object(replay, "NOW", initial + 3600 * hour):
                    result = trial(plan, "outage", reader)
                assert not any(result["fills"].values()) and not result["changed"]
                totals["jobs"] += result["jobs"]
                totals["probes"] += result["probes"]
                totals["calls"] += sum(result["requests"].values())
            out[plan][label] = totals
    return out


def evaluate():
    readers = {
        "control": CONTROL,
        "immediate": Grace,
        "defer": Deferred,
        "widest": Widest,
    }
    results = {}
    for plan in PLANS + ("contested", "two-new", "two-groups", "fast-single"):
        results[plan] = {}
        for case in CASES + ("single-out", "group-out", "one-late"):
            jobs = {name: trial(plan, case, reader) for name, reader in readers.items()}
            results[plan][case] = jobs
    return {"cycles": results, "outage_day": outage_day(readers)}


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
