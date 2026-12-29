"""Treat the bed, not the repeated discharge, as the resampling unit."""

from dataclasses import replace

import numpy as np

from rp_data import rows, subsets
from rp_physics import METHODS, depth
from rp_scores import ladder
from rp_sources import read, save


def by_group(v, p):
    blind = replace(v.grade(), h=None, r=None, u=None, us=None, u_us=None)
    groups = np.unique(v.group)
    scores = []
    for k in METHODS:
        error2 = ((depth(blind, p, k) - v.h) * 1000.0) ** 2
        scores.append([np.mean(error2[v.group == g]) for g in groups])
    return np.asarray(scores).T


def resample(v, p, rng):
    err = by_group(v, p)
    K = len(err)
    draws = rng.integers(0, K, (5000, K))
    boot = np.sqrt(err[draws].mean(axis=1))
    observed = np.sqrt(err.mean(axis=0))
    out = {}
    for base in ("manning", "fitted_n"):
        j = METHODS.index(base)
        items = {}
        for i, k in enumerate(METHODS):
            gain = boot[:, j] - boot[:, i]
            items[k] = {
                "n": K,
                "rmse_reduction_mm": observed[j] - observed[i],
                "range": np.quantile(gain, [0.025, 0.975]).tolist(),
                "wins": int(np.sum(err[:, i] < err[:, j])),
                "losses": int(np.sum(err[:, i] > err[:, j])),
            }
        out[base] = items
    return out


if __name__ == "__main__":
    d = rows()
    s = subsets(d)
    sets = ladder(s["test"]) | {k: v for k, v in s.items() if k.startswith("block")}
    p = read("calibration")
    rng = np.random.default_rng(292026)
    res = {k: resample(v, p, rng) for k, v in sets.items()}
    save("resampling", res)
    print("Repeated discharge comparison complete")
