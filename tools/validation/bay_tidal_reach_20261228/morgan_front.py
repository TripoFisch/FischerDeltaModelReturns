"""Separate a recent temperature trend from daily heating and tidal cycling.

Fit only the recent hourly residuals available at issue. The extrapolation
retains the original thermal decay and has no future trend or harmonics.
"""

from pathlib import Path

import numpy as np

from morgan_response import replay


def front(clock, stop, residuals, source):
    """Estimate the daily level at the last reading, without extending a slope."""
    last = clock["last"]
    fallback = {"amplitude": clock["anomaly"], "tau_days": 14.0}
    if len(residuals) < 58 or last < stop - 2 * source.H:
        return {**fallback, "fallback": "insufficient hourly support"}
    times = sorted(residuals)
    assert times[-1] == last <= stop and times[0] > stop - 72 * source.H
    t = (np.asarray(times) - last) / source.H
    y = np.array([residuals[k] for k in times], dtype=float)
    if not np.isfinite(y).all():
        raise ValueError("nonfinite thermal history")
    cols = [np.ones_like(t), t / 24]
    for period_hours in (24.0, 12.4206):
        phase = (2 * np.pi / period_hours) * t
        cols.extend((np.cos(phase), np.sin(phase)))
    coefficients, _, rank, _ = np.linalg.lstsq(np.column_stack(cols), y, rcond=None)
    if rank < len(cols):
        return {**fallback, "fallback": "rank deficient"}
    intercept = float(coefficients[0])
    level = float(np.clip(intercept, y.min(), y.max()))
    return {
        "amplitude": level,
        "tau_days": 14.0,
        "fallback": None,
        "bounded": intercept != level,
        "intercept": intercept,
        "lower": float(y.min()),
        "upper": float(y.max()),
        "slope_C_per_day": float(coefficients[1]),
        "daily_amplitude_C": float(np.hypot(*coefficients[2:4])),
        "lunar_amplitude_C": float(np.hypot(*coefficients[4:6])),
    }


if __name__ == "__main__":
    replay("front", front, 72, Path(__file__).with_name("morgan-front.json"))
