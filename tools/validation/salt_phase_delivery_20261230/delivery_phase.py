"""Replay water level and shape adjustment with the delivered station history only."""

import numpy as np
from phase_trust import apply, support
from partition import fading


def available(data, mode):
    v = data.copy()
    if mode in ("hour", "six"):
        v[-{"hour": 4, "six": 24}[mode] :] = np.nan
    elif mode == "spike":
        for col in v.T:
            ok = np.flatnonzero(np.isfinite(col))
            if len(ok):
                col[ok[-1]] *= 1.3
    else:
        assert mode == "now"
    return v


def variants(history, raw):
    delta, ok = fading(history, raw)
    y, _ = apply(history, raw, delta, ok)
    uniform = np.broadcast_to(delta, raw.shape)
    weight = np.zeros(len(delta))
    for j in np.flatnonzero(ok):
        scores = []
        for i in range(3):
            z = history[-100 * (i + 1) : -100 * i or None, j]
            mask = np.isfinite(z) & (z >= 0)
            if mask.sum() >= 75:
                scores.append(
                    support(raw[:100, j][mask], z[mask], y["common"][:100, j][mask])[0]
                )
        if len(scores) >= 2:
            weight[j] = min(scores)
    fraction = np.mean(np.isfinite(history[-100:]) & (history[-100:] >= 0), axis=0)
    parts = dict(
        uniform=uniform,
        coherent=y["coherent"],
        continuous=y["continuous"],
        minimum=uniform + weight * (y["common"] - uniform),
        coverage=uniform + fraction**2 * (y["continuous"] - uniform),
    )
    decay = np.exp(-np.arange(1, len(raw) + 1)[:, None] / 480.0)
    return {k: np.maximum(0.0, raw + decay * change) for k, change in parts.items()}
