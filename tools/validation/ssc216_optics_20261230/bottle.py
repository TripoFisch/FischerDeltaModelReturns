"""Reconstruct the other bottle by relative optical response on exact pairs."""

import json
import sys
from pathlib import Path

import field
import numpy as np
import offsets
import score

METRICS = ("mae", "rmse", "log_mae")


def estimates(samples, optical, reverse=False, error=0.0):
    v = np.array(samples, dtype=float)
    x = np.array(optical, dtype=float)
    if (
        v.shape != (len(x), 2)
        or x.shape != (len(v), 4)
        or not np.isfinite(x).all()
        or np.min(v) <= 0
        or not np.isfinite(v).all()
    ):
        raise ValueError("Invalid paired support")
    upper, lower = v.T * np.array([[1 - error], [1 + error]])
    actual, a, b, _ = x.T
    same = (a + b) / 2
    methods = {
        "same_concentration": np.zeros(len(x)),
        "joint_upper": a,
        "joint_lower": b,
        "joint_mean": same,
        "as_sampled": actual,
        "joint_half": 0.5 * same,
        "joint_steep": 1.5 * same,
        "as_sampled_half": 0.5 * actual,
        "as_sampled_steep": 1.5 * actual,
    }
    src, dest = (lower, upper) if reverse else (upper, lower)
    return dest, {
        k: src * np.exp((-1 if reverse else 1) * r) for k, r in methods.items()
    }


def errors(dest, pred, mask):
    x = dest[mask]
    if not len(x):
        return {"n": 0}
    base = abs(x - pred["same_concentration"][mask])
    rows = {}
    for k, y in pred.items():
        q = y[mask]
        delta = q - x
        # A roundoff at equality should not create a win.
        diff = abs(delta) - base
        rows[k] = {
            "mae": abs(delta).mean(),
            "rmse": np.sqrt((delta**2).mean()),
            "log_mae": abs(np.log(q / x)).mean(),
            "bias": delta.mean(),
            "wins": int((diff < -1e-10).sum()),
            "losses": int((diff > 1e-10).sum()),
            "ties": int((abs(diff) <= 1e-10).sum()),
        }
    return {"n": len(x), "results": rows}


def compare(pairs, levels, days, reverse):
    n = len(days)
    ix = np.arange(n)
    observed, forecast = estimates(pairs, levels, reverse)
    largest = np.argmax(abs(observed - forecast["same_concentration"]))
    subsets = {"all": ix >= 0, "omit_largest": ix != largest}
    for k, names in (
        ("season", ("warm", "cool")),
        ("order", ("lower_first", "upper_first", "together")),
    ):
        for name in names:
            subsets[name] = np.array([v[k] == name for v in days])
    out = {k: errors(observed, forecast, v) for k, v in subsets.items()}
    for name, offset in (("diminished", -0.1), ("enhanced", 0.1)):
        target, pred = estimates(pairs, levels, reverse, offset)
        out[name] = errors(target, pred, ix >= 0)
    out["omit_each"] = [errors(observed, forecast, ix != j) for j in ix]
    guards = {}
    for method in forecast:

        def wins(z, metrics, method=method):
            return bool(
                z["n"]
                and all(
                    z["results"][method][m] < z["results"]["same_concentration"][m]
                    for m in metrics
                )
            )

        groups = [out["all"], out["warm"], out["cool"], *out["omit_each"]]
        guards[method] = {
            "all": wins(out["all"], METRICS),
            "season_and_omissions": all(wins(z, METRICS) for z in groups),
            "uncertainty": all(
                wins(out[k], METRICS[:2]) for k in ("diminished", "enhanced")
            ),
        }
    out["guards"] = guards
    return out


def run(path, site):
    rows, _, _ = offsets.visits(path, site)
    selected = []
    pairs = []
    levels = []
    lab = [
        p
        for p in score.pairs(score.read_samples()[site])
        if abs((p[0]["time"] - p[1]["time"]).total_seconds()) <= 900
    ]
    for d, pair in zip(rows, lab, strict=True):
        if d["matrix"] is not None:
            selected.append(d)
            pairs.append([r["ssc"] for r in pair])
            levels.append(d["matrix"])
    out = {"n": len(rows), "supported": len(selected)}
    for key, reverse in (("to_lower", False), ("to_upper", True)):
        out[key] = compare(pairs, levels, selected, reverse)
    return out


if __name__ == "__main__":
    source = Path(sys.argv[1])
    data = {k: run(source, k) for k in (field.BEN, field.MAL)}
    Path(sys.argv[2]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    for site, d in data.items():
        for way in ("to_lower", "to_upper"):
            values = d[way]["all"]["results"]
            print(
                site,
                way,
                [
                    (
                        k,
                        *[round(float(values[k][m]), 3) for m in METRICS],
                        values[k]["wins"],
                        values[k]["losses"],
                    )
                    for k in ("same_concentration", "as_sampled", "joint_mean")
                ],
                d[way]["guards"]["as_sampled"],
            )
