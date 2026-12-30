"""Detect short provisional excursions without filtering any observation."""

from __future__ import annotations

import json
import sys
from contextlib import closing
from datetime import datetime
from pathlib import Path

import numpy as np
from actual_hold import ORIGIN, SITES, STEP
from ledger_cases import receipt
from receipts import save
from source_case import connect, epoch, frame, issues, load_window

SITE = SITES["vernalis"]
T = int(datetime.fromisoformat("2026-11-25T20:45:00+00:00").timestamp())
HOURS = (2, 6, 24)
VARS = {"major": (2.0, 5.0), "mild": (0.1, 1.0)}
PHASES = (
    Path(__file__).resolve().parents[1] / "budget216_clock_20261230" / "results.json"
)


def alarm(prior, now, elapsed):
    return (
        (elapsed > 0)
        & (elapsed <= 8)
        & (np.abs(now - prior) > np.maximum(5.0, 2.0 * np.abs(prior)))
    )


def reviewed(a, b, c, n, m, mult, floor):
    expected = (a * m + c * n) / (n + m)
    jump = abs(b - expected)
    return (
        ((b - a) * (c - b) < 0)
        & (abs(c - a) <= 0.25 * jump)
        & (jump > np.maximum(floor, mult * np.maximum(abs(a), abs(c))))
    )


def count(q):
    """Operate only within each original test window, never across a date pair."""
    valid = np.flatnonzero(np.isfinite(q))
    sample = q[valid]
    leading = alarm(sample[:-1], sample[1:], np.diff(valid))
    idx = valid[1:-1]
    n = np.diff(valid)[:-1]
    m = np.diff(valid)[1:]
    summary = {
        "valid": len(valid),
        "edges": min(2, len(valid)),
        "past_support": int(np.sum(np.diff(valid) <= 8)),
        "one_sided": int(leading.sum()),
    }
    returns = {}
    for name, (mult, floor) in VARS.items():
        yes = reviewed(sample[:-2], sample[1:-1], sample[2:], n, m, mult, floor)
        for h in HOURS:
            eligible = np.maximum(n, m) <= 4 * h
            use = yes & eligible
            summary[f"support_{h}"] = int(eligible.sum())
            summary[f"valid_outside_{h}"] = len(idx) - int(eligible.sum())
            summary[f"{name}_{h}"] = int(use.sum())
            if name == "major":
                summary[f"rapid_{h}"] = int(np.sum(use & (n == 1) & (m == 1)))
                summary[f"one_sided_confirmed_{h}"] = int(np.sum(use & leading[:-1]))
                returns[str(h)] = idx[use]
    return summary, returns


def near(q, i):
    where = np.flatnonzero(np.isfinite(q))
    before = where[where < i]
    after = where[where > i]
    if not len(before) or not len(after) or not np.isfinite(q[i]):
        raise ValueError("Unsupported target")
    left = int(before[-1])
    right = int(after[0])
    a, b, c = q[left], q[i], q[right]
    x = a + (c - a) * (i - left) / (right - left)
    return {
        "prior_steps": i - left,
        "next_steps": right - i,
        "up_or_down": int(np.sign(b - x)),
        "negative_reading": bool(b < 0),
        "signed_departure_m3s": b - x,
        "rate_times_quarter_Mm3": (b - x) * STEP * 1.0e-6,
        "neighbor_disagreement": abs(a - c),
        "multiple": abs(b - x) / max(abs(a), abs(c))
        if max(abs(a), abs(c)) > 0
        else None,
        "one_sided": bool(alarm(a, b, i - left)),
        "abs_departure_under_opposing_5pct": max(
            0.0, abs(b - x) - 0.05 * (abs(b) + abs(x))
        ),
    }


def feeds(q, i, distance, velocity, direction):
    info = {}
    scales = []
    for k, d in distance.items():
        shift = 0 if velocity is None else d / (velocity * STEP)
        idx = round(i - shift)
        if abs(idx + shift - i) > 0.500001 or idx < 48 or idx + 48 >= len(q[k]):
            raise ArithmeticError("Support outside the original reach")
        samples = q[k][idx - 48 : idx + 49]
        good = np.isfinite(samples)
        item = {
            "samples": int(good.sum()),
            "travel_h": shift * 0.25,
            "missing_point": not np.isfinite(q[k][idx]),
        }
        if good.any():
            low = np.nanmin(samples)
            high = np.nanmax(samples)
            item["range"] = high - low
            item["stressed_range"] = high - low + 0.05 * (abs(high) + abs(low))
        if np.isfinite(q[k][idx]):
            scales.append(q[k][idx])
        info[k] = item
    available = all("range" in z for z in info.values())
    high = sum(z["stressed_range"] for z in info.values()) if available else None
    return {
        "inputs": info,
        "simultaneous_sum": sum(scales) if len(scales) == len(distance) else None,
        "sum_of_ranges": sum(z["range"] for z in info.values()) if available else None,
        "stressed_sum_of_ranges": high,
        "remaining_if_all_changes_aligned": max(0.0, direction - high)
        if available
        else None,
    }


def examine(q, raw, t, r, major):
    i = (T - t) // STEP
    if t + i * STEP != T:
        raise ValueError("Off the measurement clock")
    z = near(q[SITE], i)
    z["qualifier"] = raw[SITE][T][1]
    z["fetch_lag_hours"] = (raw[SITE][T][2] - T) / 3600
    z["time"] = epoch(T)
    z["prior_time"] = epoch(T - z["prior_steps"] * STEP)
    z["next_time"] = epoch(T + z["next_steps"] * STEP)
    z["review_flag"] = {k: bool((i - 1) in ids) for k, ids in major.items()}
    z["inputs"] = {
        str(speed): feeds(
            q, i, r["dist_m"], speed, z["abs_departure_under_opposing_5pct"]
        )
        for speed in (None, 0.5, 1.0, 2.0)
    }
    prior = json.loads(PHASES.read_bytes())
    old = prior["cases"]["11-19"]["source"]
    if old["max_error_at"] != z["time"]:
        raise ValueError("Different extreme")
    z["hold_share"] = old["max_abs_error"] ** 2 / prior["overall"]["all"]["ss"]
    return z


def run(path):
    meta = receipt()
    r = meta["network"]["routes"]["vernalis"]
    series = {}
    events = {}
    with closing(connect(Path(path))) as db:
        for day, t in issues().items():
            raw = load_window(db, day, receipt=meta)
            q = {s: a[ORIGIN:] for s, a in frame(raw, t, STEP).items()}
            for key, z in q.items():
                report, flags = count(z[1:])
                series.setdefault(key, {})[day] = report
                if key == SITE and day == "11-19":
                    events = examine(q, raw, t, r, flags)
    totals = {}
    for key, rows in series.items():
        totals[key] = {
            label: sum(v[label] for v in rows.values())
            for label in next(iter(rows.values()))
        }
    full = {k: sum(v[k] for v in totals.values()) for k in next(iter(totals.values()))}
    return {"extreme": events, "station": totals, "aggregate": full, "by_start": series}


if __name__ == "__main__":
    data = run(sys.argv[1])
    save(data, sys.argv[2])
    z = data["extreme"]
    print({k: v for k, v in z.items() if k != "inputs"})
    for k, p in z["inputs"].items():
        print(
            k,
            {m: x for m, x in p.items() if m != "inputs"},
            [s["samples"] for s in p["inputs"].values()],
        )
    print(data["aggregate"])
    print(
        [
            (s, w["one_sided"], w["major_2"], w["major_6"], w["major_24"])
            for s, w in data["station"].items()
            if w["one_sided"] or w["major_24"]
        ]
    )
