"""Use prior tidal days to check the timing of a simulated salt pulse."""

import sys
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

CYCLE = 24.841202 * 4
CORE = np.arange(8, 90)
LAGS = np.arange(-8, 9)
NAMES = ("wave", "limb", "crossing")


def earlier(y):
    """Match the core forecast instants to the preceding three lunar days."""
    p = (len(y) - 1) + (CORE + 1) - CYCLE * np.arange(1, 4)[:, None]
    if p.min() < 0 or p.max() > len(y) - 1:
        raise ValueError("Insufficient preceding observations")
    y = np.where(np.isfinite(y) & (y >= 0), y, np.nan)
    return np.interp(p.ravel(), np.arange(len(y)), y).reshape(p.shape)


def agreement(y, x):
    a = y - y.mean()
    b = x - x.mean(axis=1, keepdims=True)
    den = np.linalg.norm(a) * np.linalg.norm(b, axis=1)
    return np.divide(b @ a, den, out=np.zeros(len(b)), where=den > 1.0e-12)


def choose(scores):
    """Only accept one well-defined positive peak in each earlier cycle."""
    peaks = []
    for v in scores:
        best = v.max()
        idx = np.flatnonzero(abs(v - best) < 1.0e-10)
        if len(idx) != 1 or best <= 0 or best <= v[8]:
            return 0
        peaks.append(int(LAGS[idx[0]]))
    if len(peaks) != 3 or min(peaks) * max(peaks) <= 0:
        return 0
    return min(peaks, key=abs)


def infer(samples, x):
    curves = x[CORE[None, :] + LAGS[:, None]]
    result = {k: [] for k in NAMES}
    for y in samples:
        ok = np.isfinite(y)
        if ok.sum() < 62:
            return dict.fromkeys(NAMES, 0)
        a, b = y[ok], curves[:, ok]
        result["wave"].append(agreement(a, b))
        both = ok[:-1] & ok[1:]
        result["limb"].append(
            agreement(np.diff(y)[both], np.diff(curves, axis=1)[:, both])
        )
        result["crossing"].append(
            agreement(
                np.sign(a - np.median(a)),
                np.sign(b - np.median(b, axis=1, keepdims=True)),
            )
        )
    return {k: choose(rows) for k, rows in result.items()}


def adjust(x, shift):
    """Positive selection uses a later simulated sample, advancing the pulse."""
    t = np.arange(len(x))
    avg = sliding_window_view(x, 100).mean(axis=1)
    surge = x - avg[np.clip(t - 49, 0, len(avg) - 1)]
    return surge[np.clip(t + shift, 0, len(x) - 1)] - surge


def predict(train, raw, shift, valid, base, decay):
    out = {k: raw + base * decay for k in NAMES}
    info = []
    for j in np.flatnonzero(valid):
        estimates = infer(earlier(train[:, j]), raw[:, j])
        info.append({"index": int(j), **estimates})
        for key, lag in estimates.items():
            if lag:
                out[key][:, j] += decay[:, 0] * adjust(raw[:, j], lag)
    return out, info


if __name__ == "__main__":
    from freeze_memory import freeze

    freeze(Path(sys.argv[1]), Path(sys.argv[2]), sys.modules[__name__])
