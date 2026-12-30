"""Inverse consistency of all monotone discharge curves on the observed lift samples."""

import itertools
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
from address import save
from boundary import hours
from fields import PAIRS, geometry, inputs, read
from forcing import AREA, EVENT
from frame import level, tile
from precip import HERE, digest
from scipy.optimize import linprog

CAP = 780 * 0.3048**3
DAYS = tuple(a for a, b in PAIRS) + (PAIRS[-1][1],)


def envelope(bounds):
    """Lower and upper interval means of each unit step at each lift threshold."""
    thresholds = np.r_[
        -np.inf,
        np.unique(np.concatenate([v for lo, hi, n in bounds for v in (lo, hi)])),
    ]
    lower = []
    upper = []
    for lo, hi, n in bounds:
        assert lo.shape == hi.shape and np.all(lo <= hi) and n >= len(lo) > 0
        lower.append(np.searchsorted(np.sort(hi), thresholds, side="right") / n)
        upper.append(
            (np.searchsorted(np.sort(lo), thresholds, side="right") + n - len(lo)) / n
        )
    # Remove steps indistinguishable over all three intervals.
    conditions = np.unique(np.vstack((lower, upper)), axis=1)
    low, high = np.split(conditions, 2)
    assert np.all(low <= high) and np.all(high <= 1.0) and np.all(low >= 0.0)
    return low, high


def solve(bounds, required):
    low, high = envelope(bounds)
    n = low.shape[1]
    a = np.vstack((low, -high))
    b = np.r_[required, -np.array(required)]
    result = linprog(np.ones(n), A_ub=a, b_ub=b, method="highs-ds")
    assert result.status in (0, 2), result.message
    actual = None
    if result.success:
        x = result.x
        assert x.min() >= -1e-7 and np.all(a @ x <= b + 1e-7)
        actual = float(x.sum())
        assert abs(actual - result.fun) < 1e-7
    # Minimize absolute worst interval miss when a common capacity bound applies.
    matrix = np.column_stack((a, -np.ones(len(a))))
    matrix = np.vstack((matrix, np.r_[np.ones(n), 0.0]))
    rhs = np.r_[b, CAP]
    limited = linprog(np.r_[np.zeros(n), 1.0], A_ub=matrix, b_ub=rhs, method="highs-ds")
    assert limited.success and min(limited.x) >= -1e-7
    assert np.all(matrix @ limited.x <= rhs + 1e-7)
    err = float(limited.fun)
    assert (actual is not None and actual <= CAP + 1e-6) == (err < 1e-7)
    return {
        "candidates": n,
        "min_capacity_m3_s": actual,
        "min_worst_error_at_780_m3_s": err,
    }


def test():
    q = [np.array(x, dtype=float) for x in ([1.0, 2.0], [2.0, 3.0], [3.0, 4.0])]
    b = [(r, r, 2) for r in q]
    assert solve(b, [3.0, 3.0, 3.0])["min_capacity_m3_s"] == 3
    assert solve(b, [4.0, 2.0, 0.0])["min_capacity_m3_s"] == 4
    bad = solve(b, [0.0, 2.0, 4.0])
    assert (
        bad["min_capacity_m3_s"] is None and bad["min_worst_error_at_780_m3_s"] == 2.0
    )
    assert solve([(r, r, 4) for r in q], [0.0, 2.0, 4.0])["min_capacity_m3_s"] == 8
    assert (
        solve([(r - 5.0, r + 5.0, 2) for r in q], [0.0, 2.0, 4.0])["min_capacity_m3_s"]
        == 4
    )
    return 5


def bounds(levels, volume, model, readings, offset):
    groups = []
    for k, (first, finish) in enumerate(PAIRS):
        start = datetime.fromisoformat(first) + timedelta(hours=offset)
        end = datetime.fromisoformat(finish) + timedelta(hours=offset)
        sampled = sorted((t, v) for t, v in readings.items() if start <= t < end)
        rates = np.array([(t - start) / (end - start) for t, v in sampled])
        y = np.array([v for t, v in sampled])
        v = volume[k] + rates * (volume[k + 1] - volume[k])
        height = np.interp(v, model.coordinate["volume"], model.levels)
        groups.append(
            (
                y - height,
                y - max(levels[k : k + 2]),
                y - min(levels[k : k + 2]),
                24 * (end - start).days,
            )
        )
    tests = {
        "observed": [(obs, obs, len(obs)) for obs, lo, hi, n in groups],
        "missing_free": [(obs, obs, n) for obs, lo, hi, n in groups],
        "endpoint_range": [(lo, hi, n) for obs, lo, hi, n in groups],
        "transfer_range": [(lo - 0.3, hi + 0.3, n) for obs, lo, hi, n in groups],
    }
    shift = [(lo + 0.3, hi + 0.3, n) for lo, hi, n in tests["observed"]]
    for a, b in zip(envelope(shift), envelope(tests["observed"]), strict=True):
        np.testing.assert_array_equal(a, b)
    return tests, [len(obs) for obs, lo, hi, n in groups]


def main():
    _metadata, data, times = inputs()
    model, beds, curve = geometry()
    readings, distance = hours(EVENT)
    for name, h in read(HERE / "checks.json")["sha256"].items():
        assert digest(HERE / name) == h
    rain = read(HERE / "budgets.json")
    additions = {"net": np.zeros(3)}
    intervals = np.array([(times[b] - times[a]).total_seconds() for a, b in PAIRS])
    for site, r in rain.items():
        series = [r["0"]["interval_mm_by_start"][a] for a, b in PAIRS]
        if None not in series:
            additions[site] = np.array(series) * 0.001 * AREA / intervals
    results = []
    for field, name in enumerate(("majority", "core")):
        for phase in (0, 1):
            ok = (tile == phase) & np.logical_and.reduce(
                [data[d][field] >= 0 for d in DAYS]
            )
            heights = [level(beds[field][ok], data[d][field][ok]) for d in DAYS]
            assert np.all(np.isfinite(heights))
            storage = [float(curve.volume(z)) for z in heights]
            net = -np.diff(storage) / intervals
            trials = {}
            for offset in (0, 12):
                sets, counts = bounds(heights, storage, model, readings, offset)
                trial = {}
                for source, extra in additions.items():
                    desired = net + extra
                    cases = {k: solve(v, desired) for k, v in sets.items()}
                    caps = [
                        np.inf
                        if r["min_capacity_m3_s"] is None
                        else r["min_capacity_m3_s"]
                        for r in cases.values()
                    ]
                    assert all(x + 1e-7 >= y for x, y in itertools.pairwise(caps))
                    trial[source] = {"required_m3_s": desired.tolist(), "tests": cases}
                    if not offset:
                        print(
                            name,
                            phase,
                            source,
                            "Q",
                            np.round(desired, 2),
                            "min",
                            np.round(caps, 2),
                            "error",
                            np.round(
                                [
                                    s["min_worst_error_at_780_m3_s"]
                                    for s in cases.values()
                                ],
                                3,
                            ),
                        )
                trials[str(offset)] = {"valid_hours": counts, "results": trial}
            results.append(
                {
                    "rule": name,
                    "phase": phase,
                    "cells": int(ok.sum()),
                    "heights_m": heights,
                    "volumes_m3": storage,
                    "comparisons": trials,
                }
            )
    save(
        HERE / "lift.json",
        {
            "controls": test(),
            "cases": results,
            "reference_capacity_m3_s": CAP,
            "distance_m": distance,
            "seconds": intervals.tolist(),
            "boundary_source": digest(Path(sys.modules["boundary"].__file__)),
            "sha256": {
                k: digest(HERE / k) for k in ("lift.py", "lift.md", "checks.json")
            },
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main()
