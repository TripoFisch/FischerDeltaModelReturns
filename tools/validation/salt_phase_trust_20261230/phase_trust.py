"""Require evidence that the hydraulic tide can carry the proposed shape."""

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from repeat_rank import aligned, apply as control

NAMES = ("common", "coherent", "projection", "continuous")


def support(x, y, change):
    a = x - x.mean()
    b = y - y.mean()
    c = change - change.mean()
    product = np.dot(a, a) * np.dot(b, b)
    r = max(0.0, np.dot(a, b)) / np.sqrt(product) if product > 1.0e-15 else 0.0
    energy = np.dot(c, c)
    alpha = np.clip(np.dot(c, b - a) / energy, 0.0, 1.0) if energy > 1.0e-15 else 0.0
    return min(1.0, r**2), alpha


def rolling(pairs, raw):
    windows = sliding_window_view(raw, 100)[
        np.clip(np.arange(len(raw)) - 49, 0, len(raw) - 100)
    ]
    q = (
        (windows < raw[:, None]).sum(1) + 0.5 * (windows == raw[:, None]).sum(1)
    ) / 100.0
    grid = (np.arange(100) + 0.5) / 100.0
    values = []
    for x, y in pairs:
        knots = (np.arange(len(x)) + 0.5) / len(x)
        z = np.interp(grid, knots, np.sort(y) - np.sort(x))
        values.append(z - z.mean())
    common = aligned(np.stack(values))
    if raw[:100].std() < 1.0e-10:
        return np.zeros_like(raw)
    scale = np.minimum(1.0, windows.std(axis=1) / raw[:100].std())
    return 0.5 * np.interp(q, grid, common - common.mean()) * scale


def apply(train, raw, uniform, valid):
    prior, _ = control(train, raw, uniform, valid)
    base = prior["common"]
    out = {k: np.broadcast_to(uniform, raw.shape).copy() for k in NAMES}
    out["common"] = base
    weights = []
    for j in np.flatnonzero(valid):
        pairs = []
        scores = []
        for i in range(3):
            y = train[-(i + 1) * 100 : -100 * i or None, j]
            ok = np.isfinite(y) & (y >= 0)
            if ok.sum() < 75:
                continue
            x = raw[:100, j][ok]
            pairs.append((x, y[ok]))
            scores.append(support(x, y[ok], base[:100, j][ok] - uniform[j]))
        if len(scores) < 2:
            continue
        trust = float(np.median([r[0] for r in scores]))
        projection = float(min(r[1] for r in scores))
        weights.append([int(j), trust, projection])
        out["coherent"][:, j] += trust * (base[:, j] - uniform[j])
        out["projection"][:, j] += projection * (base[:, j] - uniform[j])
        out["continuous"][:, j] += trust * rolling(pairs, raw[:, j])
    return out, {"weights": weights}
