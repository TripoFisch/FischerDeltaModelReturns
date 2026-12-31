"""Forecast-only station operators. No observations or reference forecasts."""

import cmath
import math
from itertools import pairwise

import numpy as np

PERIOD = 12.4206  # principal lunar semidiurnal period, in hours
W = 2 * math.pi / PERIOD
RESPONSE = {
    "delay": cmath.exp(-0.5j * W),
    "advance": cmath.exp(0.5j * W),
    "paths": 0.5 * (1 + math.cos(1)),
    "storage": 0.5 + 0.5 / (1 + 1j),
}
TRIALS = (*RESPONSE, "front")
# Separate an unresolved semidiurnal signal from an offset and a ramp.
# A complex weight rotates the wave. Its real part gives the station value.
HOURS = np.arange(24, dtype=float)
WAVE = np.exp(1j * W * HOURS)
DESIGN = np.column_stack((np.ones(24), HOURS - 11.5, WAVE.real, WAVE.imag))
PROJECT = np.linalg.pinv(DESIGN)


def limit(x, change, bounds, weights=None):
    """Keep the arithmetic daily mean. Apply one scale to all 24 increments."""
    if weights is None:
        change = change - change.mean()
    elif weights.sum():
        # The two endmembers must stay fixed. Center over interior points
        # only, otherwise an outward endpoint would force zero gain.
        change = change - weights * (change.sum() / weights.sum())
    lo, hi = bounds
    alpha = 1.0
    for value, d in zip(x, change):
        if d < 0:
            alpha = min(alpha, (value - lo) / -d)
        if d > 0 and math.isfinite(hi):
            alpha = min(alpha, (hi - value) / d)
    y = np.clip(x + alpha * change, lo, hi)
    if abs(float(y.mean() - x.mean())) > 1e-10 * max(1, abs(x.mean())):
        raise ValueError("mean changed")
    return y


def operators(values):
    """Modify the wave on a complete forecast day, or sharpen its front."""
    x = np.asarray(values, dtype=float)
    if x.shape != (24,) or not np.isfinite(x).all() or x.min() < 0:
        raise ValueError("invalid station day")
    if np.ptp(x) == 0:
        return {name: x.copy() for name in TRIALS}
    _, _, cosine, sine = PROJECT @ x
    wave = complex(cosine, -sine) * WAVE
    out = {
        name: limit(x, ((h - 1) * wave).real, (0.0, math.inf))
        for name, h in RESPONSE.items()
    }
    # At the gauge, a front may be narrower than the area-averaged transition.
    f = (x - x.min()) / np.ptp(x)
    shape = f * f * (3 - 2 * f)
    out["front"] = limit(x, np.ptp(x) * (shape - f), (x.min(), x.max()), f * (1 - f))
    return out


def hourly(times):
    return len(times) == 24 and all(b - a == 3600 for a, b in pairwise(times))


def block(rows):
    """Rows contain one physical record and one publication-relative day."""
    times = sorted(t for t, _ in rows)
    if len(set(times)) != len(times):
        return "ambiguous", {}
    if not hourly(times):
        return "incomplete" if len(times) < 24 else "irregular", {}
    by_time = dict(rows)
    values = [by_time[t] for t in times]
    changed = operators(values)
    return "hourly", {
        t: (by_time[t], *(float(changed[name][i]) for name in TRIALS))
        for i, t in enumerate(times)
    }


def trailing(first, second):
    """Use a forecast-only trailing window for a shorter second lead day."""
    if len(second) not in (22, 23):
        return block(second)
    if not hourly(sorted(t for t, _ in first)):
        return block(second)
    rows = sorted(first + second)[-24:]
    status, values = block(rows)
    if status != "hourly":
        return block(second)
    times = sorted(t for t, _ in second)
    if times != [t for t, _ in rows[-len(times) :]]:
        return block(second)
    y = np.array([values[t] for t in times])
    x = y[:, 0].copy()
    extrema = np.array([v for _, v in rows])
    for i, name in enumerate(TRIALS, 1):
        if name == "front":
            lo, hi = min(extrema), max(extrema)
            weights = (x - lo) * (hi - x)
            y[:, i] = limit(x, y[:, i] - x, (lo, hi), weights)
        else:
            y[:, i] = limit(x, y[:, i] - x, (0.0, math.inf))
    return "trailing", {t: tuple(map(float, row)) for t, row in zip(times, y)}
