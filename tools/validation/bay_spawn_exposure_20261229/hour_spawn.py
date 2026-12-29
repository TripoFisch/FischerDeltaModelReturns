"""Timing and duration of warm and cold water within a daily mean forecast."""

import numpy as np

from prepare_spawn import average
from score_spawn import longest, stats, yesno

HOURLY = ("raw", "daily", "flat", "yesterday", "three", "harmonic", "sky", "moving")


def shape(x, flow):
    """All profiles are conditioned on pre-launch hours and always have zero mean."""
    h = x["hourly"][:, :, -7:, :]
    anomalies = h - average(h)[..., None]
    last = np.nan_to_num(anomalies[:, :, -1, :])
    median = anomalies[:, :, -3:, :]
    # Omit missing values rather than treating sensor silence as zero heat.
    valid = np.isfinite(median).sum(-2) > 0
    middle = np.zeros_like(last)
    middle[valid] = np.nanmedian(median.swapaxes(-2, -1)[valid], axis=-1)
    omega = 2 * np.pi * np.arange(1, 25) / 24
    b = np.stack(
        [np.sin(omega), np.cos(omega), np.sin(2 * omega), np.cos(2 * omega)], axis=-1
    )
    matrix = np.tile(b, (7, 1))
    signal = anomalies.reshape(-1, 7 * 24)
    out = np.zeros((len(signal), 24))
    for i, v in enumerate(signal):
        ok = np.isfinite(v)
        if ok.sum() >= 72:
            out[i] = b @ np.linalg.lstsq(matrix[ok], v[ok], rcond=None)[0]
    cycle = out.reshape(last.shape)
    each = {"yesterday": last, "three": middle, "harmonic": cycle}
    result = {
        k: (z - z.mean(-1, keepdims=True))[:, :, None, :] for k, z in each.items()
    }
    amplitude = np.ptp(x["met"], axis=2)
    scale = np.sqrt(
        np.maximum(3.0, amplitude[:, 1:]) / np.maximum(3.0, amplitude[:, :1])
    ).clip(0.65, 1.4)
    result["sky"] = result["harmonic"] * scale[:, None, :, None]
    # The riffle has no corresponding flow here. Preserve its unscaled cycle.
    ix = [0, 0, 0, 1, 1, 2, 2, 3, 2]
    current = x["history"][:, 8:, -1][:, ix, None]
    v = np.sqrt(np.maximum(0.1, current) / np.maximum(0.1, flow[:, ix])).clip(0.8, 1.2)
    v[:, 8] = 1.0
    result["moving"] = result["harmonic"] * np.where(np.isfinite(v), v, 1.0)[..., None]
    for z in result.values():
        assert np.max(abs(z.mean(-1))) < 1e-10
    return result


def profiles(x, t, q):
    def flat(v):
        return np.broadcast_to(v[..., None], v.shape + (24,))

    base = t["prior"]
    modes = {"raw": flat(t["hold"]), "daily": flat(t["mean"]), "flat": flat(base)}
    for k, v in shape(x, q["prior"]).items():
        modes[k] = base[..., None] + v
        np.testing.assert_allclose(modes[k].mean(-1), base, atol=1e-10, rtol=0)
    return modes


def hours(v, target, threshold, sign):
    p = (v - threshold) * sign
    t = (target - threshold) * sign
    valid = (np.isfinite(v) & np.isfinite(target)).all(-1)
    keep = np.where(valid[..., None], v - target, np.nan)
    actual = (t > 0).sum(-1)
    predicted = (p > 0).sum(-1)
    length = longest(t > 0)
    forecast = longest(p > 0)
    degree = (np.maximum(0, p) - np.maximum(0, t)).sum(-1)
    return {
        "possible": valid.size,
        "n": valid.sum(),
        "error": stats(keep),
        "week2": stats(keep[:, :, 7:]),
        "day14": stats(keep[:, :, -1]),
        "degree_hours": stats(degree[valid]),
        "hour_count": stats((predicted - actual)[valid]),
        "run": stats((forecast - length)[valid]),
        "three": yesno(forecast >= 3, length >= 3, valid),
        "six": yesno(predicted >= 6, actual >= 6, valid),
    }


def gates(q, c):
    missed = []
    for key in ("error", "week2", "hour_count", "degree_hours", "run"):
        if not c[key] or q[key]["mae"] >= c[key]["mae"]:
            missed.append(key + "-mae")
    for key in ("error", "week2", "day14"):
        if not c[key] or q[key]["rmse"] > c[key]["rmse"]:
            missed.append(key + "-rmse")
    for key in ("six", "three"):
        if not c[key]["hits"] + c[key]["miss"] or not c[key]["false"] + c[key]["clear"]:
            missed.append(key + "-untested")
        for v in ("miss", "false"):
            if q[key][v] > c[key][v]:
                missed.append(key + "-" + v)
    return missed


def compare(t, observed, sites, threshold=17.5, sign=1):
    models = {}
    for key, z in t.items():
        row = models[key] = hours(z[:, sites], observed[:, sites], threshold, sign)
        if key not in HOURLY[:3]:
            row["lost"] = {c: gates(row, models[c]) for c in HOURLY[:3]}
            row["passed"] = not any(row["lost"].values())
    return models
