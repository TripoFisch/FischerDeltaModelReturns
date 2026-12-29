"""Sensitivity after the initial comparison. Never select mixture weights."""

import sys
from dataclasses import replace
from pathlib import Path

import fdmr_py as f
import numpy as np

from fc_data import catalog
from fc_fetch import read, save
from fc_lock import complete, require, seal
from fc_model import half, native
from fc_pulse import RAW
from fc_strips import shapes
from fc_trace import flume
from fc_waves import DT, score, smooth


def study(k):
    q = catalog()[k]
    measured = {r[0][0]: r for r in RAW[k]}
    lengths = list(measured)
    t = np.arange(0, 16 * max(lengths) / q.u + 1, DT)
    out = {L: {} for L in lengths}
    plans = [(n, 0.5, 1.0) for n in (12, 24, 48)] + [
        (24, 0.25, 1.0),
        (24, 0.5, 0.95),
        (24, 0.5, 1.05),
    ]
    for n, sigma, velocity in plans:
        g = half(flume(k, n, match=True))
        g = replace(g, u=g.u * velocity)
        curves = {}
        for L, name, x, p, diag in shapes(g, lengths, sigma=sigma):
            if name not in ("open_concentration", "flow_concentration"):
                continue
            assert diag["negative_weight"] < 1e-8 and abs(diag["sd_offset"]) < 1e-4
            # Restore the response amplitude before mixing source doses.
            curves[L, name] = np.interp(t, x, p, right=0) * diag["mass"]
        for L in lengths:
            y = measured[L]
            for w in (0.0, 0.25, 0.50, 0.75, 1.0):
                c = (1 - w) * curves[L, "open_concentration"] + w * curves[
                    L, "flow_concentration"
                ]
                out[L][f"{n}-{sigma}-{velocity}-{w}"] = score(t, c, y)
    _, eps = native(q.u, q.w, q.d, q.star)
    for name, diff in (("river", 0.23 * q.d * q.star), ("parabola", eps)):
        for i, L in enumerate(lengths):
            for ratio in (0.95, 1.0, 1.05):
                transit = L / (q.u * ratio)
                a = f.reach_arrivals(
                    [0.0] * 16384,
                    L,
                    q.u * ratio,
                    q.w,
                    diff,
                    0.0,
                    transit / 128,
                    8 * transit,
                    1966 + k + i,
                )
                assert np.all(np.isfinite(a))
                bins = np.rint(np.array(a) / DT).astype(int)
                p = smooth(np.bincount(bins, minlength=len(t)).astype(float))
                out[L][f"{name}-{ratio}"] = score(t, p, measured[L])
    return out


def assess(runs):
    rows = {}
    names = list(next(iter(next(iter(runs.values())).values())))
    metrics = ("W1", "peak", "late", "centroid", "sd")
    subsets = {
        "all": list(runs),
        "meter_supported": [2800, 2900, 3000, 3100],
        "low_flow": [3200, 3400],
    }
    subsets.update({"omit_" + str(v): [k for k in runs if k != v] for v in runs})
    for label, keys in subsets.items():
        rows[label] = {
            m: {
                mtr: np.mean(
                    [np.mean([abs(p[m][mtr]) for p in runs[k].values()]) for k in keys]
                )
                for mtr in metrics
            }
            for m in names
        }
    baseline = read("distributions")
    for candidate, trial in (
        ("parabola", "parabola-1.0"),
        ("river", "river-1.0"),
        ("match_flow_concentration", "24-0.5-1.0-1.0"),
        ("match_open_concentration", "24-0.5-1.0-0.0"),
    ):
        for name in metrics:
            assert abs(baseline[candidate][name] - rows["all"][trial][name]) < 1e-9
    return rows


FILES = ["fc_follow.py", "input-plan.md", "clock-plan.md", "evaluated.json"]

if __name__ == "__main__":
    complete()
    if sys.argv[1] == "plan":
        assert not Path("follow.json").exists()
        seal("follow", FILES)
    elif sys.argv[1] == "test":
        require("follow")
        results = {k: study(k) for k in RAW}
        save("mixtures", assess(results))
        save("coordinates", results)
    elif sys.argv[1] == "receipt":
        require("follow")
        seal("checked", ["follow.json", "mixtures.json", "coordinates.json"])
    elif sys.argv[1] == "verify":
        require("follow")
        require("checked")
    else:
        raise ValueError("mode")
