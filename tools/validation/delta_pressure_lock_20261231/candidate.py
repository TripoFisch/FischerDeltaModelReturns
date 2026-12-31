"""Pure optional weather perturbation to an existing signed stage forecast.

The caller retains the control on every invalid or missing input. This
research function has no network access, acquisition loop or public default.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
import re
from typing import Sequence

import numpy as np

STEP = 900
WEEK = 7 * 96
HORIZON = 2 * WEEK


@dataclass(frozen=True)
class References:
    level: str
    pressure: str
    datum: str
    pressure_units: str
    model: str


@dataclass(frozen=True)
class Evidence:
    sources: References
    cutoff: int
    initialized: int
    distances_km: float
    received: tuple[int, ...]
    input_sha256: str
    observation_time: Sequence[int]
    earlier_hpa: Sequence[float]
    hourly_time: Sequence[int]
    forecast_hpa: Sequence[float]


def apply(control, cutoff, release, expected, payload, *, enabled=False, floor=None):
    """Times are UTC epoch seconds. Control contains the 1,344 future levels in m."""
    if not enabled:
        return control, "disabled"
    if not isinstance(payload, Evidence) or not isinstance(expected, References):
        return control, "missing"
    try:
        if payload.sources != expected or expected.pressure_units != "hPa" or not expected.datum:
            return control, "source"
        if (not isinstance(cutoff, int) or cutoff % 3600 or payload.cutoff != cutoff
                or not isinstance(release, int) or not cutoff <= release < cutoff + 4*3600
                or not isinstance(payload.initialized, int) or payload.initialized % 43200
                or not 12*3600 <= cutoff - payload.initialized <= 24*3600):
            return control, "clock"
        if (len(payload.received) != 6 or any(not isinstance(t, int) or not cutoff <= t <= release
                                               for t in payload.received)
                or not re.fullmatch("[0-9a-f]{64}", payload.input_sha256)):
            return control, "receipt"
        if not 0 <= payload.distances_km <= 40:
            return control, "station"
        if not (np.array_equal(payload.observation_time, cutoff+STEP*np.arange(-WEEK, 1)) and
                np.array_equal(payload.hourly_time, cutoff+3600*np.arange(337))):
            return control, "sequence"
        with np.errstate(all="raise"):
            original = np.asarray(control, dtype=float)
            p = np.asarray(payload.earlier_hpa, dtype=float)
            weather = np.asarray(payload.forecast_hpa, dtype=float)
            if (original.shape != (HORIZON,) or not np.isfinite(original).all() or
                    (floor is not None and not isfinite(floor))):
                return control, "control"
            if p.shape != (WEEK+1,) or weather.shape != (337,) or not np.isfinite(weather).all():
                return control, "extent"
            finite = np.isfinite(p)
            if not finite[-1] or np.isinf(p).any() or finite[1:].reshape(-1, 4).any(axis=1).mean() < .8:
                return control, "lookback"
            if not (np.all((p[finite] > 800) & (p[finite] < 1100)) and
                    np.all((weather > 800) & (weather < 1100))):
                return control, "range"
            h = np.arange(HORIZON+1)/4
            mslp = np.interp(h, np.arange(337), weather)
            response = -100 * (mslp - np.mean(p[finite])) / (1025 * 9.80665)
            adjustment = response - response[0] * np.maximum(0, 1-h/24)
            result = original + adjustment[1:]
            if floor is not None:
                result = np.maximum(floor, result)
            return result, "applied"
    except (ValueError, TypeError, OverflowError, FloatingPointError, IndexError):
        return control, "malformed"
