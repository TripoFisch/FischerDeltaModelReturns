"""Station-local information sets on the surviving receipt and uniform latency clocks."""

from __future__ import annotations

import json
import sys
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import numpy as np
from ledger_cases import receipt
from overlap import END, EXTRA, ORIGIN, archived
from receipts import save
from source_case import HORIZON, HOUR, PREFIX, connect, issues, load_window, source_keys

STEP = 900
MISSING = 1 << 50
REPORT = (
    Path(__file__).resolve().parents[1] / "budget216_bypass_20261230" / "results.json"
)


@dataclass(frozen=True)
class Panel:
    day: str
    site: str
    family: str
    base: int
    start: int
    x: np.ndarray
    fetched: np.ndarray

    def stamp(self, pos):
        return self.base + np.asarray(pos) * STEP

    @property
    def end(self):
        return self.stamp(len(self.x) - 1)

    def ready(self, delay_s):
        observed = self.stamp(np.arange(len(self.x)))
        availability = (
            np.maximum(self.fetched, observed)
            if delay_s is None
            else observed + int(delay_s)
        )
        return np.where(np.isfinite(self.x), availability, MISSING)


def grid(day, site, family, start, end, warm, raw):
    base = start - warm
    n = (end - base) // STEP + 1
    x = np.full(n, np.nan)
    fetched = np.full(n, MISSING, dtype=np.int64)
    for t, (v, _, arrival) in raw.items():
        if (t - base) % STEP or not base <= t <= end:
            raise ValueError("Invalid measurement clock")
        i = (t - base) // STEP
        x[i] = v
        fetched[i] = int(arrival)
    return Panel(day, site, family, base, warm // STEP, x, fetched)


def panels(path):
    meta = receipt()
    labels = source_keys()
    with closing(connect(Path(path))) as db:
        for day, t in issues().items():
            data = load_window(db, day, receipt=meta)
            for k, r in data.items():
                yield grid(
                    day, k, labels[k]["source"], t, t + HORIZON * HOUR, PREFIX * HOUR, r
                )
    # Existing public response archive. This one acquisition is after the open dates.
    raw, proof = archived()
    expected = json.loads(REPORT.read_bytes())["other_input"]
    for k in EXTRA:
        if proof[k]["sha256"] != expected[k]["sha256"]:
            raise ValueError("Unverified operation")
        fetched = int(datetime.fromisoformat(proof[k]["fetched"]).timestamp())
        data = {t: (q, None, fetched) for t, q in raw[k].items()}
        yield grid("11-19", k, "bypass", ORIGIN, END, 0, data)


@dataclass(frozen=True)
class Fronts:
    available: np.ndarray
    receipt: np.ndarray
    index: np.ndarray
    batch: np.ndarray
    before: np.ndarray
    samples: np.ndarray
    slots: np.ndarray
    at_slots: np.ndarray


def sequence(panel, delay_s=None):
    """Sort actual effective time first. Insert the whole batch before issuing a decision."""
    a = panel.ready(delay_s)
    ids = np.flatnonzero(a <= panel.end)
    order = ids[np.argsort(a[ids], kind="stable")]
    slots = panel.stamp(np.arange(panel.start + 1, len(a)))
    at_slots = np.full(len(slots), -1, dtype=int)
    if not len(order):
        z = np.array([], dtype=int)
        return Fronts(a, z, z, z, z, z, slots, at_slots)
    times, start, count = np.unique(a[order], return_index=True, return_counts=True)
    newest = np.maximum.reduceat(order, start)
    latest = np.maximum.accumulate(newest)
    position = np.searchsorted(times, slots, side="right") - 1
    ok = position >= 0
    at_slots[ok] = latest[position[ok]]
    if np.any(a[at_slots[ok]] > slots[ok]):
        raise ArithmeticError("Unseen observation")
    advanced = (latest > np.r_[-1, latest[:-1]]) & (latest > panel.start)
    i = latest[advanced]
    when = times[advanced]
    preceding = i[:, None] - np.arange(1, 97)[None, :]
    visible = (preceding >= 0) & (a[np.maximum(preceding, 0)] <= when[:, None])
    before = np.max(np.where(visible, preceding, -1), axis=1)
    if np.any(a[i] != when) or np.any(i <= before):
        raise ArithmeticError("Incorrect frontier")
    return Fronts(
        a, when, i, count[advanced], before, visible.sum(axis=1), slots, at_slots
    )


def summarize(p, z):
    pre = (z.before >= 0) & ((z.index - z.before) <= 8)
    age = z.receipt - p.stamp(z.index)
    current = (np.arange(len(p.x)) > p.start) & np.isfinite(p.x)
    slots = z.at_slots >= 0
    lag = z.slots - p.stamp(z.at_slots)
    return {
        "rows": int(current.sum()),
        "known_by_end": int(np.sum(current & (z.available <= p.end))),
        "advanced": len(z.index),
        "older_or_same_batch": int(np.sum(current & (z.available <= p.end)))
        - len(z.index),
        "in_large_batch": int(np.sum(z.batch >= 8)),
        "within_2h": int(pre.sum()),
        "prior_12_in_day": int(np.sum(z.samples >= 12)),
        "both": int(np.sum(pre & (z.samples >= 12))),
        "without_previous_day": int(np.sum(z.before < 0)),
        "initial_without_two_hours": int(bool(len(z.index)) and not pre[0]),
        "delay_0_to_30m": int(np.sum(age <= 1800)),
        "delay_30m_to_2h": int(np.sum((age > 1800) & (age <= 7200))),
        "delay_2h_to_day": int(np.sum((age > 7200) & (age <= 86400))),
        "delay_over_day": int(np.sum(age > 86400)),
        "aligned_slots": len(z.slots),
        "slots_with_measurement": int(slots.sum()),
        "slots_with_new_measurement": int((z.at_slots > p.start).sum()),
        "slots_stale_2h": int(np.sum(slots & (lag > 7200))),
    }


def combine(rows):
    keys = list(rows[0])
    result = {key: sum(a[key] for a in rows) for key in keys}
    if result["known_by_end"] != result["advanced"] + result["older_or_same_batch"]:
        raise ArithmeticError("Arrival count")
    if result["advanced"] != sum(
        v for k, v in result.items() if k.startswith("delay_")
    ):
        raise ArithmeticError("Age accounting")
    return result


def study(path):
    details = {}
    for p in panels(path):
        row = details.setdefault(p.family, {}).setdefault(p.site, {})
        row[p.day] = {
            "surviving": summarize(p, sequence(p)),
            "quarter": summarize(p, sequence(p, STEP)),
        }
        row[p.day]["early_write_stamps"] = int(
            np.sum(
                (p.fetched < p.stamp(np.arange(len(p.x))))
                & (np.arange(len(p.x)) > p.start)
            )
        )
    results = {}
    for label in ("surviving", "quarter"):
        results[label] = {}
        for family, subset in details.items():
            site = {
                g: combine([w[label] for w in days.values()])
                for g, days in subset.items()
            }
            score = combine(list(site.values()))
            n = sum(v["within_2h"] >= 100 for v in site.values())
            results[label][family] = {
                "station": site,
                "all": score,
                "at_least_100_stations": n,
                "screen_supported": n >= 3,
            }
    return {"stamps": results, "cases": details}


if __name__ == "__main__":
    out = study(sys.argv[1])
    save(out, sys.argv[2])
    for label, families in out["stamps"].items():
        for f, r in families.items():
            print(
                label,
                f,
                r["at_least_100_stations"],
                [
                    r["all"][k]
                    for k in (
                        "rows",
                        "known_by_end",
                        "advanced",
                        "within_2h",
                        "prior_12_in_day",
                        "both",
                        "in_large_batch",
                        "slots_with_measurement",
                        "slots_stale_2h",
                    )
                ],
            )
            if label == "surviving":
                print(
                    "Active at least once",
                    [
                        (s, w["advanced"], w["within_2h"])
                        for s, w in r["station"].items()
                        if w["advanced"]
                    ],
                )
