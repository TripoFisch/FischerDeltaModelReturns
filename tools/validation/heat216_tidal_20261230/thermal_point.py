"""Portable retrospective sensor-temperature estimate. NumPy is the only dependency.

One independent reach per call. UTC seconds, 15-minute samples, 168 hours of
history. Arrays for solar flux, discharge, wet surface and volume span history
and forecast. The observations array contains history only. Model temperature,
net surface energy and heat-loss slope span forecast quarters only. The caller
must derive these from the same pre-issue run. A donor supplies differences of
its already-forecast, slowly varying water temperature, never later readings.

Missing forcing, inconsistent clocks or unknown source times raise Unsupported.
Only an explicitly requested historical reconstruction accepts unavailable
receipt evidence, recording the missing evidence. Nothing here issues a forecast.
"""

from dataclasses import dataclass

import numpy as np

STEP = 900
PAST = 672
DAY = 96
HEAT = 4_186_000.0


class Unsupported(ValueError):
    """No admissible forecast is available under the requested conditions."""


@dataclass(frozen=True)
class Timing:
    issue: int
    cutoff: int
    weather_cycle: int
    weather_published: int
    valid_through: int
    # Maximum pre-issue input sample time across source models and weather.
    input_cutoff: int
    # Upper bounds on actual receipt times, covering every contributing input.
    input_received: int | None = None
    thermometer_received: int | None = None


@dataclass(frozen=True)
class Section:
    channel: int | str
    length_m: float
    position_m: float
    clock_s: np.ndarray
    observations_c: np.ndarray
    solar_w_m2: np.ndarray
    volume_m3: np.ndarray
    area_m2: np.ndarray
    end_flow_m3_s: np.ndarray
    water_c: np.ndarray
    net_w_m2: np.ndarray
    loss_w_m2_k: np.ndarray


@dataclass(frozen=True)
class Donor:
    channel: int | str
    issue: int
    latest_observation: int
    received: int | None
    forecast_times: np.ndarray
    change_c: np.ndarray


@dataclass(frozen=True)
class Result:
    temperature_c: np.ndarray
    channels_used: int
    missing_receipts: tuple[str, ...]
    fallback: str | None
    issued: bool = False


def tick(y):
    return (
        isinstance(y, (int, np.integer))
        and not isinstance(y, (bool, np.bool_))
        and 0 < int(y) < 2**40
    )


def array(values, n, shape=()):
    a = np.asarray(values)
    if a.shape != (n, *shape) or a.dtype.kind not in "fiu" or not np.isfinite(a).all():
        raise Unsupported("Missing or incompatible field")
    return a.astype(float)


def validate(c, r):
    if not all(
        tick(v)
        for v in (
            c.issue,
            c.cutoff,
            c.weather_cycle,
            c.weather_published,
            c.valid_through,
            c.input_cutoff,
        )
    ):
        raise Unsupported("Uncertain clock or weather publication")
    if (
        not c.weather_cycle <= c.weather_published < c.issue
        or not c.issue - 14400 <= c.cutoff <= c.issue
        or c.input_cutoff > c.issue
    ):
        raise Unsupported("Late source or invalid observation cutoff")
    if (
        not isinstance(r.channel, (int, str))
        or isinstance(r.channel, bool)
        or r.channel == ""
    ):
        raise Unsupported("Unidentified receiving channel")
    t = np.asarray(r.clock_s)
    n = t.size - PAST
    if t.ndim != 1 or t.dtype.kind not in "iu" or not DAY <= n <= 14 * DAY:
        raise Unsupported("Expected 7 days of history, then 1 to 14 days")
    if (
        not np.array_equal(t, int(c.issue) + np.arange(1 - PAST, n + 1) * STEP)
        or t[-1] > c.valid_through
    ):
        raise Unsupported("Support ends early or time grid is inconsistent")
    obs = np.asarray(r.observations_c)
    if obs.shape != (PAST,) or obs.dtype.kind not in "fiu" or np.any(np.isinf(obs)):
        raise Unsupported("Expected the 672 historical thermometer slots only")
    live = np.isfinite(obs)
    if np.any((t[:PAST] > c.cutoff) & live) or not live.any():
        raise Unsupported("Late or absent observation")
    last = np.flatnonzero(live)[-1]
    if t[last] < c.cutoff - 14400 or np.min(obs[live]) < -2 or np.max(obs[live]) > 45:
        raise Unsupported("Stale or invalid local temperature")
    return t.astype(np.int64), obs.astype(float), last


def moving(v):
    return np.pad(
        np.convolve(v, np.ones(DAY) / DAY, mode="valid"),
        (DAY - 1, 0),
        constant_values=np.nan,
    )


def physical(r, t):
    n = len(t)
    sun = array(r.solar_w_m2, n)
    surface = array(r.area_m2, n)
    volume = array(r.volume_m3, n)
    flows = array(r.end_flow_m3_s, n, (2,))
    length, distance = array([r.length_m, r.position_m], 2)
    if (
        length <= 0
        or not 0 <= distance <= length
        or min(surface.min(), volume.min()) <= 0
        or sun.min() < 0
    ):
        raise Unsupported("Invalid reach, sunlight or wet geometry")
    if not sun[:PAST].any() or not sun[PAST:].any():
        raise Unsupported("No solar forcing in the historical or forecast interval")
    depth = volume / surface
    speed = (
        length * (flows @ np.array([1 - distance / length, distance / length])) / volume
    )
    anomaly = STEP * (sun - moving(sun)) / (HEAT * depth)
    rate = 1.0 / DAY
    memory = np.exp(-rate)
    fraction = -np.expm1(-rate) / rate
    light = np.full(n, np.nan)
    heat_storage = 0.0
    for i in range(DAY - 1, n):
        heat_storage = memory * heat_storage + fraction * anomaly[i]
        light[i] = heat_storage
    features = np.column_stack((light, volume - moving(volume), speed - moving(speed)))
    return depth[PAST:], features


def fit(features, t, history, last):
    good = np.isfinite(features[:PAST]).all(axis=1) & np.isfinite(history)
    hr = (t[:PAST] - t[PAST - 1]) / 3600
    _, inv, bins = np.unique(np.ceil(hr[good]), return_counts=True, return_inverse=True)
    if len(bins) < 120 or not good[last]:
        raise Unsupported("Sparse thermometer history")
    data = features[:PAST][good]
    scales = data.std(axis=0)
    if min(scales) < 1e-9:
        raise Unsupported("Unresolved physical fluctuations")
    z = (
        np.clip(features, data.min(axis=0), data.max(axis=0)) - data.mean(axis=0)
    ) / scales
    design = np.column_stack((np.ones(PAST), hr / 24, z[:PAST]))[good]
    w = 1 / np.sqrt(bins[inv])
    b, _, rank, s = np.linalg.lstsq(design * w[:, None], history[good] * w, rcond=None)
    if rank != len(b) or s[0] >= 1000 * s[-1] or b[2] < 0 or not np.isfinite(b).all():
        raise Unsupported("Ill-conditioned or negative solar response")
    # Carry only the observed fluctuations. The fitted trend never extrapolates.
    return (z[PAST:] - z[last]) @ b[2:]


def estimate(clock, reach, donors, *, allow_unverified_archive=False):
    if not isinstance(allow_unverified_archive, bool):
        raise Unsupported("Explicit archive flag required")
    t, observed, last = validate(clock, reach)
    n = len(t) - PAST
    missing = []

    def receipt(label, stamp, earliest):
        if stamp is None:
            if not allow_unverified_archive:
                raise Unsupported("Unverified " + label + " receipt")
            missing.append(label)
        elif not tick(stamp) or not earliest <= stamp <= clock.issue:
            raise Unsupported("Invalid or late " + label + " receipt")

    receipt(
        "model and atmosphere",
        clock.input_received,
        max(clock.input_cutoff, clock.weather_published),
    )
    receipt("local temperature", clock.thermometer_received, t[last])
    depth, z = physical(reach, t)
    water = array(reach.water_c, n)
    power = array(reach.net_w_m2, n)
    loss = array(reach.loss_w_m2_k, n)
    if min(loss) < 0 or np.min(water) < -2 or np.max(water) > 45:
        raise Unsupported("Invalid forecast water or heat response")
    used = set()
    changes = []
    for donor in donors:
        if (
            type(donor.channel) is not type(reach.channel)
            or donor.channel == ""
            or donor.channel in used
        ):
            raise Unsupported("Inconsistent or duplicate donor identity")
        used.add(donor.channel)
        if donor.channel == reach.channel:
            continue
        if (
            not tick(donor.issue)
            or donor.issue != clock.issue
            or not tick(donor.latest_observation)
        ):
            raise Unsupported("Inconsistent donor clock")
        if not clock.cutoff - 3600 <= donor.latest_observation <= clock.cutoff:
            raise Unsupported("Late or stale donor observation")
        receipt("donor " + str(donor.channel), donor.received, donor.latest_observation)
        stamps = np.asarray(donor.forecast_times)
        if stamps.dtype.kind not in "iu" or not np.array_equal(stamps, t[PAST:]):
            raise Unsupported("Inconsistent donor trajectory")
        changes.append(array(donor.change_c, n - 1))
    fallback = None
    if len(changes) < 3:
        value = observed[last] + (water - water[0])
        fallback = (
            "fewer than three independent donors, retain the simulated local change"
        )
    else:
        phase = 0.5 * (fit(z, t, observed, last) + fit(z[:, :2], t, observed, last))
        energy = np.cumsum(np.r_[0.0, power])
        cooling = np.pad(energy[DAY:] - energy[:-DAY], (DAY - 1, 0), mode="edge") < 0
        cost = STEP * loss / (HEAT * depth)
        exposure = cost * cooling
        decay = np.exp(-(np.cumsum(exposure) - exposure[0]))
        trend = np.zeros(n)
        retention = np.exp(-cost)
        for i, dose in enumerate(np.median(changes, axis=0), 1):
            trend[i] = retention[i] * trend[i - 1] + dose
        value = water + decay * (observed[last] + phase + trend - water)
    if not np.isfinite(value).all() or value.min() < -2 or value.max() > 45:
        raise Unsupported("Unphysical point estimate")
    return Result(value, len(changes), tuple(missing), fallback)
