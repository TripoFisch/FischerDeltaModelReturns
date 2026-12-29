"""Grid sensitivity and paired complete-site uncertainty before transfer."""

from __future__ import annotations

import sys

import numpy as np

from lt_momentum import METHODS
from lt_score import evaluate, stage_keys
from lt_sources import read, save


def compare(a, b):
    q = abs(a.discharge / b.discharge - 1.0)
    x = abs(a.fraction - b.fraction)
    return {
        "n": len(q),
        "q_max": max(q),
        "core_max": max(x),
        "q_or_core_over_01": int(((q > 0.01) | (x > 0.01)).sum()),
    }


def resolution(key):
    a, b, c = (evaluate(key, n=n)[-1] for n in (48, 96, 192))
    return {
        k: {
            "coarse": compare(a[k], b[k]),
            "fine": compare(b[k], c[k]),
            "max_residual": max(r[k].momentum.max() for r in (a, b, c)),
        }
        for k in METHODS
    }


def bootstrap(scores, keys, quantity, ref, rng, cluster=False):
    data = np.array(
        [
            [
                scores[k][quantity][ref]["rmsle"],
                scores[k][quantity]["velocity"]["rmsle"],
                scores[k][quantity][ref]["p50"],
                scores[k][quantity]["velocity"]["p50"],
            ]
            for k in keys
        ]
    )
    if cluster:
        # Northern Ireland's Section 6 and Section 14 share a river.
        merged = (1.0 * data[keys.index("MAN6")] + data[keys.index("MN14")]) / 2
        merged[:2] = np.sqrt(
            (data[keys.index("MAN6"), :2] ** 2 + data[keys.index("MN14"), :2] ** 2) / 2
        )
        data = np.vstack([merged, data[[key not in {"MAN6", "MN14"} for key in keys]]])
    ref, velocity, med_a, med_b = data.T
    n = len(data)
    idx = rng.integers(0, n, size=(4000, n))
    rmse = np.sqrt(np.mean(ref[idx] ** 2, axis=1)) - np.sqrt(
        np.mean(velocity[idx] ** 2, axis=1)
    )
    shift = np.median(med_a[idx], axis=1) - np.median(med_b[idx], axis=1)
    return {
        "sites": n,
        "wins": int((velocity < ref).sum()),
        "over_five": int((velocity > ref * 1.05).sum()),
        "reduction": np.sqrt(np.mean(ref**2)) - np.sqrt(np.mean(velocity**2)),
        "interval": np.quantile(rmse, [0.025, 0.975]).tolist(),
        "median_points": np.median(med_a) - np.median(med_b),
        "median_interval": np.quantile(shift, [0.025, 0.975]).tolist(),
    }


def run(stage):
    groups = stage_keys(stage)
    sites = read("flow-" + stage + "-standard")["sites"]
    grid = {key: resolution(key) for key in sites}
    rng = np.random.default_rng(291993)
    bounds = {}
    for name, keys in groups.items():
        for cluster in (False, True) if name == "field" else (False,):
            label = name + "-rivers" if cluster else name
            bounds[label] = {
                k: {
                    ref: bootstrap(sites, keys, k, ref, rng, cluster)
                    for ref in ("divided", "exchange")
                }
                for k in ("all", "upper", "adjusted")
            }
    save("checks-" + stage, {"mesh": grid, "uncertainty": bounds})
    print(len(grid), list(bounds))


if __name__ == "__main__":
    run(sys.argv[1])
