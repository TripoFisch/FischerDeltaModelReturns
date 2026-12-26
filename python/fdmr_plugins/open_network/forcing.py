"""Observation times and interpolation shared by flow and salt boundaries."""

import numpy as np


def stamp(t: float) -> str:
    """A time as notes give it (UTC)."""
    import time as _time

    return _time.strftime("%Y-%m-%dT%H:%MZ", _time.gmtime(t))


def on_steps(times: np.ndarray, series: list[tuple[int, float]], what: str, max_gap_s: float = 6 * 3600) -> np.ndarray:
    """Interpolate readings onto the solver clock. Hold the nearest endpoint
    up to `max_gap_s` and reject longer gaps around a requested sample."""
    if not series:
        raise ValueError(f"{what}: no readings")
    t = np.array([s[0] for s in series], dtype=float)
    v = np.array([s[1] for s in series], dtype=float)
    if times[0] < t[0] - max_gap_s or times[-1] > t[-1] + max_gap_s:
        raise ValueError(f"{what}: readings cover {t[0]:.0f}-{t[-1]:.0f}, the run {times[0]:.0f}-{times[-1]:.0f}")
    i = np.searchsorted(t, times)
    gap = t[np.clip(i, 0, len(t) - 1)] - t[np.clip(i - 1, 0, len(t) - 1)]
    if (gap > max_gap_s).any():
        raise ValueError(f"{what}: a gap of {gap.max() / 3600:.1f} h in the readings")
    return np.interp(times, t, v)
