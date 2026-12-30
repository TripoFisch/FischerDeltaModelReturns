"""Repeat only those features that recent measured tides have in common."""

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from front import ranked

NAMES = ("median", "common", "moving")


def aligned(days):
    """Shape shared by all tides, in conductivity units."""
    low = np.min(days, axis=0)
    high = np.max(days, axis=0)
    return np.maximum(0.0, low) + np.minimum(0.0, high)


def moving(pairs, raw):
    # Mid-ranks inside local 25-hour windows. Keep a full window at each edge.
    windows = sliding_window_view(raw, 100)[
        np.clip(np.arange(len(raw)) - 49, 0, len(raw) - 100)
    ]
    q = (
        (windows < raw[:, None]).sum(1) + 0.5 * (windows == raw[:, None]).sum(1)
    ) / 100.0
    amplitudes = []
    for x, y in pairs:
        grid = (np.arange(len(x)) + 0.5) / len(x)
        d = np.sort(y) - np.sort(x)
        amplitudes.append(np.interp(q, grid, d - d.mean()))
    scale = raw[:100].std()
    if scale < 1.0e-10:
        return np.zeros_like(raw)
    return np.median(amplitudes, axis=0) * np.minimum(1.0, windows.std(axis=1) / scale)


def apply(train, raw, uniform, valid):
    out = {name: np.broadcast_to(uniform, raw.shape).copy() for name in NAMES}
    counts = {2: 0, 3: 0}
    for j in np.flatnonzero(valid):
        pairs = []
        for i in range(3):
            y = train[-100 * (i + 1) : -100 * i or None, j]
            ok = np.isfinite(y) & (y >= 0.0)
            if ok.sum() >= 75:
                pairs.append((raw[:100, j][ok], y[ok]))
        if len(pairs) < 2:
            continue
        counts[len(pairs)] += 1
        motion = moving(pairs, raw[:, j])
        for start in range(0, len(raw), 100):
            sl = slice(start, start + 100)
            days = np.stack([ranked(x, y, raw[sl, j]) for x, y in pairs])
            for key, z in (
                ("median", np.median(days, axis=0)),
                ("common", aligned(days)),
                ("moving", motion[sl]),
            ):
                out[key][sl, j] += 0.5 * (z - z.mean())
    for x in out.values():
        for i in range(0, len(raw), 100):
            np.testing.assert_allclose(
                x[i : i + 100].mean(0), uniform, atol=1.0e-7, rtol=0.0
            )
    return out, {"two_tides": counts[2], "three_tides": counts[3]}
