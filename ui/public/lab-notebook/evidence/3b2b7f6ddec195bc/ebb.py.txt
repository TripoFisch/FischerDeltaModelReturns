"""Matched ebbs and changes of majority at junction 360."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import benicia as b
import fork
import numpy as np
import replay


def ebbs(wet):
    """Maximal true intervals with an observed non-ebb on either side."""
    boundaries = np.diff(np.r_[False, wet, False].astype(int))
    starts = np.flatnonzero(boundaries == 1)
    stops = np.flatnonzero(boundaries == -1)
    return [(a, z) for a, z in zip(starts, stops, strict=True) if a and z < len(wet)]


def switches(classes, diff):
    """Only transitions supported by four consecutive qualifying readings."""
    out = {"to454": [], "to440": []}
    for i in range(2, len(classes) - 1):
        a = classes[i - 2 : i + 2]
        if np.array_equal(a, [-1, -1, 1, 1]):
            key = "to454"
        elif np.array_equal(a, [1, 1, -1, -1]):
            key = "to440"
        else:
            continue
        d = diff[i - 2 : i + 2]
        out[key].append(d[a == 1].mean() - d[a == -1].mean())
    return {k: np.mean(v) for k, v in out.items() if v}


def summaries(values):
    if not values:
        return {"n": 0}
    return {
        "n": len(values),
        "median": np.median(values),
        "negative": int(sum(x < 0 for x in values)),
        "mean": np.mean(values),
    }


def compare(windows, share, eligible, obs, shift=0, band=0.0, error=0.0):
    gaps = []
    delay = []
    switches_by_ebb = {"to440": [], "to454": []}
    counts = np.zeros(2, dtype=int)
    missing = partial = 0
    for a, z in windows:
        ticks = np.arange(a, z)
        target = ticks + shift
        val = obs[target]
        valid = (target >= a) & (target < z) & np.isfinite(val).all(axis=1)
        if not np.any(valid):
            missing += 1
            continue
        diff = (1 + error) * val[:, 1] - (1 - error) * val[:, 0]
        accepted = eligible[ticks] & valid
        branch = share[ticks]
        cls = np.where(
            accepted,
            (branch > 0.5 + band).astype(int) - (branch < 0.5 - band).astype(int),
            0,
        )
        sel = (cls == -1, cls == 1)
        n = np.array([v.sum() for v in sel])
        if min(n) < 2:
            partial += 1
            continue
        counts += n
        gaps.append(np.median(diff[sel[1]]) - np.median(diff[sel[0]]))
        delay.append((np.median(ticks[sel[1]]) - np.median(ticks[sel[0]])) / (z - a))
        for key, v in switches(cls, diff).items():
            switches_by_ebb[key].append(v)
    return {
        "complete": len(windows),
        "no_pairs": missing,
        "one_class_insufficient": partial,
        "paired_samples_440_454": counts.tolist(),
        "mud_gap": summaries(gaps),
        "later_fraction": summaries(delay),
        "switches": {k: summaries(v) for k, v in switches_by_ebb.items()},
    }


def study(clock, ports, observed):
    assert np.all(np.diff(clock) == 900)
    share, masks = fork.proportions(ports)
    windows = ebbs(masks["ebb"])
    settings = {
        "all": {},
        "early_observation": {"shift": -1},
        "late_observation": {"shift": 1},
        "deadband": {"band": 0.05},
        "diminished": {"error": -0.10},
        "enhanced": {"error": 0.10},
    }
    results = {}
    for index, name in enumerate(("full", "week1", "week2")):
        selected = [
            (a, z)
            for a, z in windows
            if index == 0
            or (a + z) / 2 < 7 * 96
            and index == 1
            or (a + z) / 2 >= 7 * 96
            and index == 2
        ]
        results[name] = {
            k: compare(selected, share, masks["both_in"], observed, **kw)
            for k, kw in settings.items()
        }
    whole = results["full"]["all"]
    guards = {
        "paired_samples": min(whole["paired_samples_440_454"]) >= 60,
        "enough_ebbs": whole["mud_gap"]["n"] >= 10
        and all(
            results[name]["all"]["mud_gap"]["n"] >= 5 for name in ("week1", "week2")
        ),
        "direction": whole["mud_gap"].get("negative", 0)
        >= 0.7 * max(1, whole["mud_gap"]["n"]),
        "medians": all(
            r["mud_gap"].get("median", 0) < 0
            for tests in results.values()
            for r in tests.values()
        ),
        "switch_support": all(s["n"] >= 5 for s in whole["switches"].values()),
        "switch_signs": all(s.get("median", 0) < 0 for s in whole["switches"].values()),
    }
    return {"tests": results, "guards": guards, "passes": all(guards.values())}


def run(water, archive, backfill):
    if (
        replay.digest(archive) != b.prior.ARCHIVE
        or replay.digest(backfill) != b.check.SNAPSHOT
    ):
        raise ValueError("No verified sediment archive")
    with patch.object(fork, "study", study):
        return {
            d: fork.paired_run(water, backfill if d == "11-19" else archive, d)
            for d in replay.DATES
        }


if __name__ == "__main__":
    result = run(*map(Path, sys.argv[1:4]))
    Path(sys.argv[4]).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    for d, x in result.items():
        print(d, x["guards"], x["tests"]["full"]["all"])
        for name, row in x["tests"].items():
            print(
                name,
                [
                    (k, round(float(r["mud_gap"].get("median", 0.0)), 2))
                    for k, r in row.items()
                ],
            )
