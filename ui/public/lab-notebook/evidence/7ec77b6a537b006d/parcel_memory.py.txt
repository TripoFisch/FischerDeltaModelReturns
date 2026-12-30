"""Water replacement proxies for a decaying station-level adjustment."""

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

NAMES = ("travel", "returning", "dilution")


def memory(x, offset):
    """Bound the memory by one, even as a front moves back upstream."""
    x = np.asarray(x, dtype=float)
    if (
        x.ndim != 1
        or len(x) < 100
        or not np.isfinite(x).all()
        or x.min() < 0
        or not np.isfinite(offset)
    ):
        raise ValueError(
            "Expected nonnegative simulated concentrations and a finite adjustment"
        )
    means = sliding_window_view(x, 100).mean(axis=1)
    level = means[np.clip(np.arange(len(x)) - 49, 0, len(means) - 1)]
    spread = float(np.ptp(np.quantile(x[:100], [0.1, 0.9])))
    scale = max(spread, abs(float(offset)))
    if scale == 0:
        return {name: np.ones_like(x) for name in NAMES}
    path = np.cumsum(abs(np.diff(level, prepend=level[0])))
    return {
        "travel": np.exp(-path / scale),
        "returning": np.exp(-abs(level - level[0]) / scale),
        "dilution": np.minimum(1, level / level[0])
        if level[0] > 0
        else np.ones_like(level),
    }


def predict(train, raw, shift, valid, base, decay):
    """Modify the level term only. Keep the phase-dependent change intact."""
    out = {name: base.copy() for name in NAMES}
    details = []
    for j in np.flatnonzero(valid):
        weights = memory(raw[:, j], shift[j])
        item = {"index": int(j), "offset": float(shift[j])}
        for key, w in weights.items():
            assert np.all((w >= 0) & (w <= 1))
            out[key][:, j] += shift[j] * (w - 1.0)
            item[key] = [float(w[i]) if i < len(w) else None for i in (95, 479, -1)]
        details.append(item)
    return {key: raw + decay * z for key, z in out.items()}, details
