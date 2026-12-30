"""Signed travel diagnostics. Never used to alter a forecast."""

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

HOURS = 12.420601
PERIOD = HOURS * 60


def wrap(x):
    return (x + PERIOD / 2) % PERIOD - PERIOD / 2


def blocks(n):
    q = np.floor(np.arange(n) / (8 * HOURS)).astype(int)
    if q.max() and (q == q.max()).sum() < 4 * HOURS:
        q[q == q.max()] -= 1
    return q


def fit(times, data):
    h = (times - times[0]) * 0.25
    a = 2 * np.pi * h / HOURS
    m = np.column_stack(
        [
            np.ones(len(a)),
            h / 24.0,
            np.cos(a * 0.5),
            np.sin(a * 0.5),
            np.cos(a),
            np.sin(a),
        ]
    )
    coef, _, rank, _ = np.linalg.lstsq(m, data, rcond=None)
    if rank != 6:
        raise ValueError("Underdetermined timing")
    amp = np.hypot(coef[4], coef[5])
    delay = np.arctan2(coef[5], coef[4]) * (PERIOD / (2 * np.pi))
    noise = np.sqrt(np.mean((data - m @ coef) ** 2, axis=0))
    return delay, amp, noise, (amp >= 5.0) & (amp >= 0.5 * noise)


def increments(a, b):
    """Positive lag means b follows a. Discard all changes touching a gap."""
    x = np.diff(a)[12:-12]
    z = sliding_window_view(np.diff(b), 25)
    ok = np.isfinite(x) & np.isfinite(z).all(1)
    n = int(ok.sum())
    if n < max(48, 0.5 * len(x)):
        return n, None, None
    x = x[ok] - x[ok].mean()
    z = z[ok] - z[ok].mean(axis=0)
    den = np.linalg.norm(x) * np.linalg.norm(z, axis=0)
    v = np.divide(x @ z, den, out=np.zeros(25), where=den > 1.0e-12)
    i = int(np.argmax(v))
    good = 0 < i < 24 and v[i] >= 0.3 and np.sum(abs(v - v[i]) < 1.0e-10) == 1
    return n, float(v[i]), 15 * (i - 12) if good else None


def pairs(matrix):
    """Columns are ordered pairs. Estimate all harmonics on common valid times."""
    n = len(matrix)
    valid = np.isfinite(matrix).all(axis=1)
    if valid.mean() < 0.8:
        return []
    mask = blocks(n)
    t = np.arange(n)
    x = matrix.copy()
    x[~valid] = np.nan
    results = []
    for k in range(-1, int(mask.max()) + 1):
        use = valid & (mask != k)
        phase, amp, noise, support = fit(t[use], x[use])
        lag = wrap(phase[1::2] - phase[::2])
        results.append((lag, support[::2] & support[1::2], amp, noise))
    lag, ok, amp, noise = results[0]
    deviations = np.stack([wrap(r[0] - lag) for r in results[1:]])
    uncertainty = np.max(abs(deviations), axis=0)
    stable = np.stack([r[1] for r in results]).all(axis=0) & (uncertainty <= 60)
    rows = []
    for i, z in enumerate(lag):
        j = i * 2
        count, corr, shift = increments(x[:, j], x[:, j + 1])
        rows.append(
            {
                "n": int(valid.sum()),
                "lag": float(z),
                "amplitude_a": float(amp[j]),
                "amplitude_b": float(amp[j + 1]),
                "noise_a": float(noise[j]),
                "noise_b": float(noise[j + 1]),
                "strong": bool(ok[i]),
                "omission": float(uncertainty[i]),
                "stable": bool(stable[i]),
                "increments": count,
                "peak": corr,
                "shift": shift,
            }
        )
    return rows
