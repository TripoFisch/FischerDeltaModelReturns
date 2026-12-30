"""Peer trajectories from forecast arrays and earlier measurement changes."""

import numpy as np

NAMES = ("coherent", "half", "common", "depth", "delayed")
DAY = 96
WEEK = 7 * DAY


def smooth(p):
    dates = np.arange(len(p))
    windows = np.lib.stride_tricks.sliding_window_view(p, 100, axis=0)
    slow = windows.mean(axis=-1)
    answer = np.column_stack(
        [np.interp(dates, np.arange(len(slow)) + 49.5, series) for series in slow.T]
    )
    return answer - answer[0]


def panel(past, depth, point, channel, column):
    if (
        past.shape != depth.shape
        or len(past) != WEEK
        or past.shape[1] != point.shape[1]
        or point.shape != channel.shape
        or not np.all(depth > 0)
    ):
        raise ValueError("Expected one week per channel and aligned forecasts")
    return {
        "panel": past,
        "slow": smooth(point),
        "index": column,
        "whole": point,
        "mean_depth": depth.mean(axis=0),
        "channel": channel,
    }


def prior(past, index, delay=0):
    available = np.isfinite(past).copy()
    if delay:
        available[-delay:] = False
    ready = (available[-100:].sum(axis=0) >= 80) & available[-5:].any(axis=0)
    selected = np.flatnonzero(ready & (np.arange(len(ready)) != index))
    if len(selected) < 3 or not ready[index]:
        return selected, 0.0, 0
    z = np.where(available, past, np.nan)
    delta = z[DAY:] - z[:-DAY]
    keep = np.isfinite(delta[:, index]) & (
        np.isfinite(delta[:, selected]).sum(axis=1) >= 3
    )
    n = int(keep.sum())
    if n < 400:
        return selected, 0.0, n
    a = delta[keep, index]
    b = np.nanmedian(delta[keep][:, selected], axis=1)
    scale = np.linalg.norm(a) * np.linalg.norm(b)
    cosine = float(np.clip(a @ b / scale, 0.0, 1.0)) if scale > 0 else 0.0
    return selected, cosine**2, n


def predict(x):
    i = x["index"]
    stations, w, n = prior(x["panel"], i)
    late, v, k = prior(x["panel"], i, delay=4)
    info = {
        "n": n,
        "n_peers": len(stations),
        "coherence": w,
        "delayed_n": k,
        "delayed_weight": v,
    }
    y = x["pair"]
    if n < 400:
        return {key: y for key in NAMES}, info
    path = x["slow"]
    mean = np.median(path[:, stations], axis=1)
    deficit = mean - path[:, i]
    factor = -np.expm1(-np.maximum(np.arange(1, len(y) + 1) / DAY - 1, 0.0))
    depth = x["mean_depth"]
    hydro = np.median(path[:, stations] * depth[stations] / depth[i], axis=1)
    old = np.median(path[:, late], axis=1) if k >= 400 else path[:, i]
    delta = {
        "coherent": w * deficit,
        "half": 0.5 * deficit,
        "common": deficit,
        "depth": w * (hydro - path[:, i]),
        "delayed": v * (old - path[:, i]),
    }
    return {label: y + factor * d for label, d in delta.items()}, info
