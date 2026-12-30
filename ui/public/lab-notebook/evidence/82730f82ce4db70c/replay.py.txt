"""Offline recurring CDEC plan, with real planner and in-memory synthetic observations.

These subclasses live here only. The HTTP transport is replaced by a local
fixture. No model defaults, service credentials or issued data are involved.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import io
import json
from collections import Counter
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import fdmr_store
from fdmr_adapters import cdec
from fdmr_runner import cycle, fetch
from fdmr_runner.region import Gauge, Region
from fdmr_store import Store, Value

TEMP = "water_temperature"
CLOCK = {"E": 900, "H": 3600, "D": 86400}
MIDNIGHT = cdec.to_utc("2026-06-30 00:00")
NOW = MIDNIGHT + 300
PREVIOUS = NOW - 60
GROUP = ("AAA", "BBB", "CCC")
CONTROL = cdec.CdecAdapter
PLANS = (
    "gauge-H",
    "gauge-E",
    "gauge-D",
    "station-H",
    "delta-H",
    "batch-H",
    "batch-E",
    "batch-D",
)
CASES = (
    "delayed",
    "outage",
    "ordinary",
    "spike",
    "recent",
    "complete",
    "misaligned",
    "unknown",
    "stale",
    "partial",
)


class Boundary(CONTROL):
    """After an empty reply only, recognize a reporting pair across the left edge."""

    due_ticks = 1

    def _has_recoverable_gap(self, stations, parameters, duration, start, end):
        if super()._has_recoverable_gap(stations, parameters, duration, start, end):
            return True
        step = CLOCK.get(duration)
        if not step:
            return False
        for site in stations:
            for name in parameters:
                key = (cdec.SOURCE, site, name)
                # At most one reporting tick before the HTTP window. A
                # second tick is read only to verify the observed cadence.
                last = self.store.last_value(*key, start - step, end)
                if last is None or (last.t - cdec.PST) % step:
                    continue
                # Restrict extra probes to incremental queries with either a
                # one-second cursor or a single held tick in the first slot.
                if last.t != start - 1 and not start <= last.t < start + step:
                    continue
                if last.t + self.due_ticks * step >= end:
                    continue
                previous = self.store.last_value(*key, last.t - step, last.t)
                if previous is None or previous.t != last.t - step:
                    continue
                sensor = cdec.SENSORS[name]
                low, high = sensor.plausible
                if self.store.unit(*key) == sensor.unit and all(
                    low <= v.value <= high for v in (previous, last)
                ):
                    return True
        return False

    def _probe(self, url, stations, by_number, duration, start, end):
        # In the original helper "start" only bounds the local lookup and
        # response filter. The HTTP request is already the original URL.
        step = CLOCK[duration]
        for row, adjacent in super()._probe(
            url, stations, by_number, duration, start - step, end
        ):
            if cdec.to_utc(row["date"]) >= start:
                yield row, adjacent


class Grace(Boundary):
    """Wait an extra interval on the newly eligible paths only."""

    due_ticks = 2


READERS = {"control": CONTROL, "boundary": Boundary, "grace": Grace}


def layout(plan):
    if plan == "contested":
        return [("gauge", "H", ("RIV",)), ("batch", "H", GROUP)]
    if plan == "fast-single":
        return [("gauge", "E", ("RIV",)), ("batch", "D", GROUP)]
    if plan == "two-new":
        return [("gauge", "H", ("RIV",)), ("batch", "D", GROUP)]
    if plan == "two-groups":
        return [("batch", "D", GROUP), ("batch", "H", ("DDD", "EEE", "FFF"))]
    route, rate = plan.split("-")
    return [(route, rate, GROUP if route == "batch" else ("RIV",))]


def cutoff(case, step, site):
    if case == "complete":
        return MIDNIGHT
    if case == "one-late" or (case == "recent" and site == "RIV"):
        return MIDNIGHT - step
    if case == "stale":
        return MIDNIGHT - 21 * fetch.DAY
    if case == "misaligned":
        return MIDNIGHT - max(10800, 3 * step) + 60
    return MIDNIGHT - max(10800, 3 * step)


def readings(db, sites):
    return {
        (site, t): (value, flag, receipt)
        for site in sites
        for t, value, flag, receipt in db.snapshot_values(
            cdec.SOURCE, site, TEMP, MIDNIGHT - 25 * fetch.DAY, NOW, NOW
        )
    }


def populate(db, lines, case):
    for _, rate, sites in lines:
        step = CLOCK[rate]
        for site in sites:
            if case == "unknown":
                continue
            end = cutoff(case, step, site)
            dates = range(end, MIDNIGHT - 23 * fetch.DAY - 1, -step)
            held = [Value(t, 15.0, "A") for t in dates]
            db.put_values(cdec.SOURCE, site, TEMP, "degC", held)


class LocalPage:
    """Simulate one service per run with calendar dates in CDEC's fixed clock."""

    def __init__(self, case, lines):
        self.case = case
        self.expected = {sites: rate for _, rate, sites in lines}
        self.calls = Counter()
        self.urls = {}

    def get_json(self, url):
        q = parse_qs(urlsplit(url).query)
        sites = tuple(q["Stations"][0].split(","))
        rate = self.expected[sites]
        assert q["dur_code"] == [rate] and q["SensorNums"] == ["25"]
        label = ",".join(sites)
        self.calls[label] += 1
        assert self.urls.setdefault(label, url) == url
        assert self.calls[label] <= 2
        available = (
            self.case in {"ordinary", "partial"}
            or (self.case == "single-out" and len(sites) > 1)
            or (self.case == "group-out" and len(sites) == 1)
        )
        if self.case == "outage" or (not available and self.calls[label] == 1):
            return []
        if self.case == "partial":
            sites = sites[:1]
        first = cdec.to_utc(q["Start"][0] + " 00:00")
        last = cdec.to_utc(q["End"][0] + " 00:00")
        step = CLOCK[rate]
        rows = []
        for site in sites:
            latest = cutoff(self.case, step, site)
            for t in range(max(first, latest - step), min(last, MIDNIGHT) + 1, step):
                # The page proposes changed held values to check receipt protection.
                value = 17.0 if t <= latest else 16.0
                if self.case == "spike" and t == latest + step:
                    value = 30.0
                rows.append(
                    {
                        "date": datetime.fromtimestamp(t - cdec.PST, UTC).strftime(
                            "%Y-%m-%d %H:%M"
                        ),
                        "stationId": site,
                        "SENSOR_NUM": 25,
                        "durCode": rate,
                        "value": value,
                        "units": "DEG C",
                        "dataFlag": "R",
                    }
                )
        return rows


def run_plans(db, lines, reader, client):
    gauges = []
    stations = []
    structures = []
    feeds = []
    for route, rate, sites in lines:
        for site in sites:
            meta = {"source": cdec.SOURCE, "site": site, "duration": rate, "name": site}
            if route == "gauge":
                gauges.append(Gauge(reach="river", role="main", parameter=TEMP, **meta))
            elif route == "station":
                stations.append({**meta, "quantities": [TEMP]})
            elif route == "delta":
                feeds.append({**meta, "parameter": TEMP})
            elif route == "batch":
                structures.append({**meta, "show": [TEMP]})
    # Mirror the hourly cycle's 16-day horizon, no channel surveys, one host.
    scheduled = cycle.fetch_args("hourly")
    horizon = int(scheduled[scheduled.index("--days") + 1])
    args = argparse.Namespace(
        pause=0,
        fresh=30,
        region="synthetic",
        store=":memory:",
        forecast_only=False,
        no_measurements="--no-measurements" in scheduled,
    )
    region = Region("synthetic", "Synthetic", "UTC", [], gauges, stations)
    with patch.object(fetch, "UsgsAdapter", return_value=None):
        r = fetch.Run(
            args,
            region,
            db,
            NOW,
            NOW - horizon * fetch.DAY,
            overlays={"structures": structures},
        )
    r.measured_gauges = {}
    r.cdec = reader(db, client)
    with patch.object(fetch.delta, "feeds", return_value=feeds):
        # No USGS gauges are declared. No discovery or virtual gauge data.
        fetch.plan_gauges(r, None)
        fetch.plan_stations(r)
        fetch.plan_map_stations(r)
        fetch.plan_delta_feeds(r)
    assert set(r.queues) <= {fetch.host_of("cdec")}
    # Follow-up study only. The original and immediate readers do not
    # supply a finish callback and leave the ordinary queue untouched.
    if r.queues and hasattr(r.cdec, "finish"):
        r.queues[fetch.host_of("cdec")].append(r.cdec.finish)
    r.run()
    assert not r.failed, r.failed
    return r.attempts


def trial(plan, case, reader):
    lines = layout(plan)
    sites = [s for _, _, group in lines for s in group]
    store = Store()
    clock = SimpleNamespace(time=lambda: PREVIOUS)
    client = LocalPage(case, lines)
    waits = []
    try:
        with (
            patch.object(fdmr_store, "time", clock),
            patch.object(cdec, "monotonic", lambda: 2000.0),
            patch.object(cdec, "sleep", waits.append),
            patch.object(cdec, "_next_empty_probe", 0.0),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            populate(store, lines, case)
            old = readings(store, sites)
            clock.time = lambda: NOW
            jobs = run_plans(store, lines, reader, client)
            final = readings(store, sites)
            changes = sum(old[k] != final[k] for k in old)
            if case not in {"ordinary", "partial", "single-out", "group-out"}:
                assert changes == 0
            new = final.keys() - old.keys()
            assert all(final[k][1:] == ("R", NOW) for k in new)
            assert jobs == len(client.calls)
            retries = sum(client.calls.values()) - jobs
            assert retries in (0, 1)
            assert waits == [cdec.BACKOFF_S] * retries
            return {
                "requests": dict(client.calls),
                "url_digest": hashlib.sha256(
                    json.dumps(client.urls, sort_keys=True).encode()
                ).hexdigest(),
                "jobs": jobs,
                "probes": retries,
                "prior_receipts": len(old),
                "changed": changes,
                "fills": {site: sum(k[0] == site for k in new) for site in sites},
                "spikes_kept": sum(final[k][0] == 30.0 for k in new),
            }
    finally:
        store.close()


def evaluate():
    results = {}
    for plan in PLANS + ("contested",):
        results[plan] = {}
        for case in CASES:
            outcomes = {
                label: trial(plan, case, candidate)
                for label, candidate in READERS.items()
            }
            results[plan][case] = outcomes
    return results


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
