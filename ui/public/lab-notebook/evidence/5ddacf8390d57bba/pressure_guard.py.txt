"""A fail-closed, native-time hydrostatic screen. No production routing."""
from __future__ import annotations

from dataclasses import dataclass
import re

import numpy as np

from pressure_messages import TIMES, require

HOURS = np.array(TIMES, dtype=int) - 12
SECONDS = HOURS*3600
RHO = 1025.
GRAVITY = 9.80665
PRODUCT = "ecmwf/ifs/oper/fc/msl/0p25"
HASH = re.compile("[0-9a-f]{64}")


@dataclass(frozen=True)
class Weather:
    product: str
    site: str
    pressure_station: str
    unit: str
    origin: int
    valid: tuple[int, ...]
    modified: int
    received: int
    hpa: tuple[float, ...]
    source_digest: str
    distance_km: float


@dataclass(frozen=True)
class Control:
    site: str
    pressure_station: str
    cutoff: int
    valid: tuple[int, ...]
    level_unit: str
    datum: str
    y: tuple[float, ...]
    lookback_hpa: tuple[float, ...]
    history_received: int
    history_end: int
    source_digest: str


def response(control, weather, *, enabled=False, release=None, retrospective=False, lag=False):
    """Unsupported input always returns the original immutable stage tuple."""
    y = control.y
    if not enabled:
        return y, "disabled"
    try:
        require(isinstance(control, Control) and isinstance(weather, Weather), "unavailable")
        require(control.site == weather.site and control.pressure_station == weather.pressure_station,
                "station mismatch")
        require(control.level_unit == "m" and bool(control.datum) and weather.unit == "hPa", "units or datum")
        require(weather.product == PRODUCT and 0 <= weather.distance_km <= 40, "source")
        t = control.cutoff
        require(t % 86400 == 43200 and weather.origin == t-43200, "initialization")
        require(weather.origin <= weather.modified <= t and weather.modified <= weather.received, "weather clock")
        require(control.history_end == t and control.history_received >= control.history_end, "history clock")
        if not retrospective:
            require(release is not None and t <= release < t+SECONDS[1], "release clock")
            require(max(weather.received, control.history_received) <= release, "late receipt")
        require(HASH.fullmatch(weather.source_digest) and HASH.fullmatch(control.source_digest), "source digest")
        require(weather.valid == control.valid == tuple(t + SECONDS), "native time")
        p = np.asarray(weather.hpa, dtype=float)
        q = np.asarray(control.lookback_hpa, dtype=float)
        a = np.asarray(y, dtype=float)
        require(a.shape == p.shape == HOURS.shape and np.isfinite(a).all(), "stage support")
        require(((p > 800) & (p < 1100)).all(), "weather support")
        require(q.shape == (1681,) and np.isfinite(q[-1]) and not np.isinf(q).any(), "pressure cutoff")
        require(np.isfinite(q[1:]).reshape(-1, 10).any(axis=1).mean() >= .8, "pressure history")
        good = q[np.isfinite(q)]
        require(((good > 800) & (good < 1100)).all(), "pressure range")
        # One local seven-day mean, no newly estimated scale or lag. On
        # longer leads use the actual elapsed interval in the relaxation.
        change = -100*(p-good.mean()) / (RHO*GRAVITY)
        if lag:
            for j, elapsed in enumerate(np.diff(HOURS), 1):
                keep = np.exp(-elapsed/6.)
                change[j] += keep*(change[j-1]-change[j])
        result = a + (change-change[0]*np.maximum(0., 1.-HOURS/24.))
        require(np.isfinite(result).all() and result[0] == a[0], "invalid correction")
        return tuple(result.tolist()), "historical" if retrospective else "ready"
    except (ValueError, TypeError, OverflowError, AttributeError) as exc:
        return y, "unsupported: " + str(exc)
