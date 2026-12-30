"""Causal water-source fractions as a proposed similarity measure."""

import os

import numpy as np
from coherent import DAY, panel, prior
from inputs import HERE, SITES, digest, load
from summarize import report

# Protocol consumed dynamically by score.forecast.
__all__ = ["NAMES", "panel", "predict"]
NAMES = ("kinship", "weighted", "closest", "old", "half")
ORIGIN = HERE.parent / "delta_water_tags_20261230/water.json"


def water(key, source, info, t, data):
    from pathlib import Path

    folder = Path(os.environ["X"]) / "tags"
    assert report(folder) == load(ORIGIN)
    file = folder / (key + ".npz")
    receipt = load(file.with_suffix(".json"))
    assert receipt["water"] == info["water"] and receipt["origin"] == info["issue"]
    with np.load(file) as f:
        assert list(f["sites"]) == list(SITES)
        np.testing.assert_array_equal(f["times"][: len(t)], t)
        z = np.stack(
            [f[k] for k in ("initial", "marine", "drainage", "other")], axis=-1
        )
    error = float(np.max(abs(z.sum(axis=-1) - 1.0)))
    assert abs(error - receipt["six_sites_partition_max"]) < 1e-12
    # Earlier overlap checks allow one percentage point for the sum at
    # the measurement channels, not for fluxes or tracer mass conservation.
    if error > 0.01 or float(z.min()) < -1e-7 or float(z.max()) > 1.0000001:
        raise ValueError(
            (
                "Invalid source concentrations",
                key,
                error,
                float(z.min()),
                float(z.max()),
            )
        )
    z = z[: len(t)].clip(0.0, 1.0)
    return {
        "sources": z / z.sum(axis=-1, keepdims=True),
        "mismatch": error,
        "input_sha": digest(file),
    }


def window(q):
    dates = np.arange(len(q))
    avg = np.lib.stride_tricks.sliding_window_view(q, 100, axis=0).mean(axis=-1)
    return np.column_stack(
        [np.interp(dates, np.arange(len(a)) + 49.5, a) for a in avg.T]
    )


def predict(x):
    i = x["index"]
    station, _, n = prior(x["panel"], i)
    y = x["pair"]
    if n < 400:
        return {k: y for k in NAMES}, {"n": n}
    z = x["sources"]
    common = np.minimum(z[:, station, :], z[:, i : i + 1, :]).sum(axis=-1)
    assert common.min() >= 0 and common.max() <= 1 + 1e-12
    weight = window(common) ** 2
    total = weight.sum(axis=1)
    slow = x["slow"]
    local = slow[:, i]
    peer = slow[:, station]
    pooled = np.divide(
        (weight * peer).sum(axis=1), total, out=local.copy(), where=total > 0
    )
    match = (weight == weight.max(axis=1, keepdims=True)) & (weight > 0)
    near = np.divide(
        (peer * match).sum(axis=1), match.sum(axis=1), out=local.copy(), where=total > 0
    )
    initial = window(z[:, i : i + 1, 0])[:, 0]
    scale = -0.5 * np.expm1(-np.maximum(np.arange(1, len(y) + 1) / DAY - 1, 0.0))
    delta = scale * (pooled - local)
    primary = weight.mean(axis=1) * delta
    trial = {
        "kinship": y + primary,
        "weighted": y + delta,
        "old": y + initial * primary,
        "half": y + scale * (np.median(peer, axis=1) - local),
        "closest": y + scale * (near - local),
    }
    return trial, {
        "mismatch": x["mismatch"],
        "input_sha": x["input_sha"],
        "mean_weight": float(weight.mean()),
        "min_overlap": float(common.min()),
    }
