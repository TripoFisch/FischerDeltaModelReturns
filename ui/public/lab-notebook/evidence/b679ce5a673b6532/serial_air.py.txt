"""Portable, forecast-only air and dew-point driver. NumPy and no private imports.

All times are integer UTC seconds. The caller supplies three distinct forecast
cells from ONE weather cycle and the same prior week of air and dew. Request a
specific end no later than the solver and actual weather support. The function
does not establish that credentials, observations or that weather are available.
"""

from dataclasses import dataclass

import numpy as np

STEP = 900
WEEK = 672


class Unavailable(ValueError):
    """The requested weather trajectory cannot be reconstructed safely."""


@dataclass(frozen=True)
class Inputs:
    issue: int
    cycle: int
    released: int
    valid_through: int
    history_times: np.ndarray
    observed_air: np.ndarray
    observed_dew: np.ndarray
    weather_times: np.ndarray
    cells: tuple[str, str, str]
    air_c: np.ndarray
    # Lower of the two counts and the range of latest sample ages.
    history_count: int
    oldest_age_s: int
    youngest_age_s: int
    history_received: int | None = None
    weather_received: int | None = None


@dataclass(frozen=True)
class WeatherEstimate:
    t: np.ndarray
    air_c: np.ndarray
    dew_c: np.ndarray
    persistence: float
    missing_receipts: tuple[str, ...]
    issued: bool = False


def integer(x):
    return isinstance(x, (int, np.integer)) and not isinstance(x, (bool, np.bool_))


def series(v, shape):
    a = np.asarray(v)
    if a.shape != shape or a.dtype.kind not in "fiu" or not np.isfinite(a).all():
        raise Unavailable("Missing or invalid meteorological field")
    return a.astype(float)


def drive(w, *, allow_unverified_archive=False):
    if not isinstance(w, Inputs) or not isinstance(allow_unverified_archive, bool):
        raise Unavailable("Explicit weather inputs and archive policy required")
    if not all(
        integer(t) and 0 < int(t) < 2**40
        for t in (w.issue, w.cycle, w.released, w.valid_through)
    ):
        raise Unavailable("Require complete UTC timestamps")
    if not w.cycle <= w.released < w.issue < w.valid_through:
        raise Unavailable("Inconsistent or late forecast cycle")
    if not integer(w.history_count) or not 0.9 * WEEK <= w.history_count <= WEEK:
        raise Unavailable("Sparse atmospheric history")
    if (
        not all(integer(x) for x in (w.youngest_age_s, w.oldest_age_s))
        or not 0 <= w.youngest_age_s <= w.oldest_age_s <= 21600
    ):
        raise Unavailable("Unverified or stale atmospheric observations")
    missing = []
    for tag, received, start in (
        ("history", w.history_received, w.issue - w.youngest_age_s),
        ("weather", w.weather_received, w.released),
    ):
        if received is None and allow_unverified_archive:
            missing.append(tag)
        elif not integer(received) or not start <= received <= w.issue:
            raise Unavailable("Missing or late " + tag + " receipt")
    span = int(w.valid_through) - int(w.issue)
    if span % STEP or not 86400 <= span <= 14 * 86400:
        raise Unavailable("Invalid requested support")
    h = np.asarray(w.history_times)
    if h.dtype.kind not in "iu" or not np.array_equal(
        h, int(w.issue) + STEP * np.arange(1 - WEEK, 1)
    ):
        raise Unavailable("Require the exact pre-issue week")
    k = np.asarray(w.weather_times)
    if k.dtype.kind not in "iu" or k.ndim != 1 or len(k) < 2:
        raise Unavailable("Missing weather clock")
    t = k.astype(np.int64) - int(w.issue)
    if (
        not 0 < t[0] <= 10800
        or t[0] % STEP
        or not np.all(np.diff(t) == 10800)
        or t[-1] < span
    ):
        raise Unavailable("Missing forecast support or inconsistent weather knots")
    if (
        not isinstance(w.cells, tuple)
        or len(w.cells) != 3
        or not all(isinstance(c, str) and c.strip() for c in w.cells)
        or len({c.strip() for c in w.cells}) != 3
    ):
        raise Unavailable("Require three unique cells")
    weather = np.asarray(w.air_c)
    if weather.shape != (len(t), 3):
        raise Unavailable("Missing forecast weather field")
    # Ignore every later knot beyond the first one bracketing the requested end.
    end = np.searchsorted(t, span) + 1
    t = t[:end]
    regional = series(weather[:end], (len(t), 3)).mean(axis=1)
    past = series(w.observed_air, (WEEK,)).reshape(7, 96)
    humidity = series(w.observed_dew, (WEEK,)).reshape(7, 96)
    anomaly = past.mean(axis=1)
    anomaly -= anomaly.mean()
    norm = anomaly[:-1] @ anomaly[:-1]
    memory = (
        float(np.clip((anomaly[:-1] @ anomaly[1:]) / norm, 0, 1)) if norm > 0 else 0.0
    )
    delta = np.zeros_like(regional)
    for j in range(8, len(delta)):
        delta[j] = memory * delta[j - 8] + regional[j] - regional[j - 8]
    serial = past.mean(axis=0)[(t // STEP - 1) % 96] + delta
    age = STEP * np.arange(1, span // STEP + 1)
    joined = np.interp(age, t, regional) + (past[-1, -1] - regional[0]) * np.maximum(
        1 - age / 86400, 0
    )
    air = 0.5 * (joined + np.interp(age, t, serial))
    dew = np.minimum(air, np.resize(humidity.mean(axis=0), len(age)))
    if not np.isfinite(air).all() or not np.isfinite(dew).all():
        raise Unavailable("Unsupported thermal trajectory")
    return WeatherEstimate(int(w.issue) + age, air, dew, memory, tuple(missing))
