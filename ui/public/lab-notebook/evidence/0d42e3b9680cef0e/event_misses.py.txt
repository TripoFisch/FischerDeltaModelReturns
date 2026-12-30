"""Review the natural record and the prior controlled miss inventory separately."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from challenge_point import changed, clean_check, scheduled
from frontier import panels
from phase_projection import group
from receipts import save
from source_case import epoch
from warning_clock import LATENCIES, choose, followup, measures, merge, scored, tallies

REFERENCE = (
    Path(__file__).resolve().parents[1]
    / "budget216_injection_20261230"
    / "results.json"
)


def describe(p, d, j):
    i = d.front.index[j]
    left = max(0, i - 8)
    sample = p.x[left : i + 9]
    crossing = np.flatnonzero(
        (sample[:-1] * sample[1:] < 0) | (sample[:-1] == 0) | (sample[1:] == 0)
    )
    paired = np.isfinite(sample[:-1]) & np.isfinite(sample[1:])
    crossing = crossing[paired[crossing]]
    scale = d.scale[j]
    small = bool(max(abs(d.value[j]), abs(d.previous[j])) < 0.25 * scale)
    return {
        "site": p.site,
        "day": p.day,
        "observed": epoch(int(p.stamp(i))),
        "previous_magnitude": abs(d.previous[j]),
        "current_magnitude": abs(d.value[j]),
        "prior_scale": scale,
        "prior_small": small,
        "pairs": int(paired.sum()),
        "crossing_steps_after": (left + crossing + 1 - i).tolist(),
        "near_slack": small and len(crossing) > 0,
    }


def inventory(p, d):
    z = d.front
    ordinary = clean_check(d)["relative"]
    ids = scheduled(p, z)
    target = abs(d.value[ids]) >= 5.0
    synthetic = changed(d, np.zeros_like(d.value))["relative"][ids]
    failures = [describe(p, d, j) for j in ids[target & ~synthetic]]
    labels, waiting = followup(p, d)
    known = ordinary & (labels != "unknown")
    summary = {
        "eligible": int(d.eligible["motion"].sum()),
        "hits": int(ordinary.sum()),
        "confirmed": int(known.sum()),
        "seconds": int(waiting[known].sum()),
        "hour": tallies(measures(p, d, 1), ordinary, True),
        "challenge": int(target.sum()),
        "missed": len(failures),
    }
    for kind in ("returned", "sustained", "other", "unknown"):
        summary[kind] = int(np.sum(ordinary & (labels == kind)))
    detail = [
        {
            "site": p.site,
            "stamp": epoch(int(p.stamp(z.index[i]))),
            "receipt": epoch(int(z.receipt[i])),
            "jump": d.value[i] - d.previous[i],
            "followup": str(labels[i]),
            "seconds": int(waiting[i]) if known[i] else None,
        }
        for i in np.flatnonzero(ordinary)
    ]
    return summary, detail, failures


def study(path):
    feed = list(panels(path))
    expected = json.loads(REFERENCE.read_bytes())["clocks"]
    out = {}
    for c, delay in LATENCIES.items():
        station = {}
        classes = {}
        alarms = []
        missing = []
        for p in feed:
            row, events, failures = inventory(p, choose(p, delay))
            station.setdefault(p.site, []).append(row)
            classes.setdefault(group(p), []).append(row)
            alarms.extend(events)
            missing.extend(failures)
        by = {k: merge(v) for k, v in station.items()}
        for k, v in by.items():
            earlier = expected[c]["site"][k]
            base = earlier["ordinary"]["relative"]
            zero = earlier["injection"]["zero"]["five"]
            if [v["eligible"], v["hits"], v["challenge"], v["missed"]] != [
                base["eligible"],
                base["warnings"],
                zero["n"],
                zero["n"] - zero["relative"]["caught"],
            ]:
                raise ValueError("Changed cohort")
        out[c] = {
            "alerts": alarms,
            "misses": missing,
            "sites": scored(by),
            "group": scored({k: merge(v) for k, v in classes.items()}),
            "all": scored(merge(list(by.values()))),
        }
    results = [z["near_slack"] for v in out.values() for z in v["misses"]]
    return {"clock": out, "all_near_slack": bool(results) and all(results)}


if __name__ == "__main__":
    result = study(sys.argv[1])
    save(result, sys.argv[2])
    print(result["all_near_slack"])
    for c, z in result["clock"].items():
        print(c, z["all"], z["misses"])
        for k, w in z["group"].items():
            m = w["hour"]
            if w["hits"]:
                print(
                    k,
                    w["hits"],
                    w["sustained"],
                    m.get("prior_improved"),
                    m.get("prior_harmed"),
                    m["raw_rmse"],
                    m["prior_rmse"],
                )
