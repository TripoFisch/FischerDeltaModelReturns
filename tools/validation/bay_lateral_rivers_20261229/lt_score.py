"""Matched known-stage estimates with separate unadjusted and adjusted results."""

from __future__ import annotations

import sys

import numpy as np

from lt_calibrate import estimate, reference, sections
from lt_momentum import METHODS
from lt_sources import WEIR, G, save

VARIANTS = {
    "standard": ("standard", "standard"),
    "separate": ("standard", "separate"),
    "limits": ("standard", "limits"),
    "low": ("low", "standard"),
    "high": ("high", "standard"),
    "uniform": ("uniform", "standard"),
    "archive": ("archive", "standard"),
}


def split(h):
    unique = np.unique(h)
    cutoff = unique[int(2 * len(unique) / 3)]
    train = h < cutoff
    assert np.any(train) and np.any(~train)
    return train


def correction(log_error, train):
    # A single scale applied after computing the hydraulic solution.
    # The predicted distribution of flow across the section is unchanged.
    return -float(np.median(log_error[train]))


def stats(samples):
    values = [x for x in samples if len(x)]
    if not values:
        return {"n": 0}
    pooled = np.concatenate(values)
    relative = np.expm1(pooled)
    return {
        "n": len(pooled),
        "sites": len(values),
        "rmsle": np.sqrt(np.mean([np.mean(x * x) for x in values])),
        "p50": np.median([np.median(abs(np.expm1(x))) for x in values]) * 100,
        "p90_pooled": np.quantile(abs(relative), 0.9) * 100,
        "rmsle_pooled": np.sqrt(np.mean(pooled * pooled)),
        "bias_factor": np.exp(np.mean(pooled)),
    }


def evaluate(key, variant="standard", n=96):
    rough, extent = VARIANTS[variant]
    wet, q = reference(key, n, extent)
    legal = split(wet.stage)
    fr = q / wet.spaces / np.sqrt(G * wet.spaces / wet.lengths)
    by, power, raw = {}, {}, {}
    for method in METHODS:
        r = estimate(key, method, wet, rough)
        errors = np.log(r.discharge / q)
        adjust = correction(errors, legal)
        by[method] = {
            "all": errors,
            "train": errors[legal],
            "upper": errors[~legal],
            "adjusted": errors[~legal] + adjust,
            "rapid": errors[fr > 1.0],
            "slow": errors[fr <= 1.0],
        }
        power[method] = {
            "scale": np.exp(adjust),
            "peak_defect": r.momentum.max(),
            "steps": r.iterations,
            "negative": int((r.net_power < -1.0e-12).sum()),
            "negative_faces": int((r.forming > 1.0e-12).sum()),
            "lowest_W_per_density": r.net_power.min(),
            "highest_W_per_density": r.net_power.max(),
        }
        raw[method] = r
    return by, power, raw


def summarize(vals, keys):
    fields = ("all", "train", "upper", "adjusted", "rapid", "slow")
    return {
        field: {
            method: stats([vals[k][method][field] for k in keys]) for method in METHODS
        }
        for field in fields
    }


def stage_keys(stage):
    groups = sections()
    if stage == "development":
        del groups["field"]
        return groups
    if stage != "field":
        raise ValueError(stage)
    from lt_lock import check

    check()
    return {"field": groups["field"]}


def evaluate_groups(stage, variant):
    series = stage_keys(stage)
    keys = [k for group in series.values() for k in group]
    evaluated = {}
    balances = {}
    for k in keys:
        evaluated[k], balances[k], _ = evaluate(k, variant)
    groups = {name: summarize(evaluated, g) for name, g in series.items()}
    sites = {key: summarize(evaluated, [key]) for key in keys}
    if stage == "field":
        for name, f in (("weirs", True), ("other", False)):
            groups[name] = summarize(evaluated, [k for k in keys if (k in WEIR) == f])
    out = {"groups": groups, "sites": sites, "balances": balances}
    save("flow-" + stage + "-" + variant, out)
    print(variant, len(sites), sum(r["all"]["divided"]["n"] for r in sites.values()))


if __name__ == "__main__":
    stage = sys.argv[1]
    for variant in VARIANTS if stage == "field" else ["standard"]:
        evaluate_groups(stage, variant)
