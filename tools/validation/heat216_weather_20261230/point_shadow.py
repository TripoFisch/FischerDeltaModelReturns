"""Standalone offline point-temperature hypothesis, not an issued forecast.

Inputs use UTC seconds, 15-minute complete forecast arrays, degrees Celsius,
W/m², water depth in metres, and positive heat loss response W/m²/K.
Donor estimates are increments of their centered slow forecast temperatures.
The caller supplies a local diurnal + lunar variation from pre-cutoff data.
No scored measurements or station identities are inputs to this calculation.
"""

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Source:
    sampled: int
    received: int | None = None

    def check(self, cutoff, issue):
        if (
            self.sampled > cutoff
            or self.received is not None
            and not self.sampled <= self.received <= issue
        ):
            raise ValueError("Measurement time or receipt is inadmissible")


@dataclass(frozen=True)
class Clock:
    issue: int
    cutoff: int
    weather_cycle: int
    weather_published: int
    support_end: int

    def check(self, times):
        if not self.issue - 14400 <= self.cutoff <= self.issue:
            raise ValueError("Temperature delay outside the tested interval")
        if not self.weather_cycle <= self.weather_published < self.issue:
            raise ValueError("Weather was unavailable at issue")
        if len(times) < 96 or not np.array_equal(
            times, self.issue + 900 * np.arange(1, len(times) + 1)
        ):
            raise ValueError(
                "Expected complete forecast quarters beginning after issue"
            )
        if times[-1] > min(self.issue + 14 * 86400, self.support_end):
            raise ValueError("Water or weather support ends too early")


def attenuation(q, rolling):
    if rolling:
        running = np.cumsum(np.r_[0.0, q])
        daily = running[96:] - running[:-96]
        return np.pad(daily, (95, 0), mode="edge") < 0
    result = np.zeros(len(q), bool)
    for i in range(0, len(q), 96):
        result[i : i + 96] = q[i : i + 96].sum() < 0
    return result


def estimate(
    clock: Clock,
    times,
    target,
    anchor,
    source: Source,
    donors: Mapping,
    base,
    local,
    net_flux,
    depth,
    loss,
    capacity,
    *,
    rolling=False,
):
    """Always a retrospective shadow, even if individual clocks were verified."""
    clock.check(times)
    source.check(clock.cutoff, clock.issue)
    if not clock.cutoff - 14400 <= source.sampled or not -2 <= anchor <= 45:
        raise ValueError("Invalid thermal anchor")
    n = len(times)
    for x in (base, local, net_flux, depth, loss):
        if x.shape != (n,) or not np.isfinite(x).all():
            raise ValueError("Missing local forecast component")
    if (
        np.min(depth) <= 0
        or np.min(loss) < 0
        or not np.isfinite(capacity)
        or capacity <= 0
    ):
        raise ValueError("Invalid thermal response")
    increments = []
    missing = source.received is None
    for key, (src, v) in donors.items():
        if key == target:
            continue
        src.check(clock.cutoff, clock.issue)
        if src.sampled < clock.cutoff - 3600:
            raise ValueError("Donor reading too old")
        missing = missing or src.received is None
        if v.shape != (n - 1,) or not np.isfinite(v).all():
            raise ValueError("Invalid donor series")
        increments.append(v)
    if len(increments) < 3:
        result = anchor + (base - base[0])
    else:
        a = 900 * loss / (capacity * depth)
        per_step = np.exp(-a)
        tendency = np.median(increments, axis=0)
        delta = np.zeros(n)
        for i in range(1, n):
            delta[i] = delta[i - 1] * per_step[i] + tendency[i - 1]
        cost = a * attenuation(net_flux, rolling)
        remaining = np.exp(-(np.cumsum(cost) - cost[0]))
        result = base + remaining * (anchor + local + delta - base)
    if not np.isfinite(result).all() or result.min() < -2 or result.max() > 45:
        raise ValueError("Unsupported temperature")
    return result, {
        "issued": False,
        "missing_thermometer_receipt": bool(missing),
        "donors": len(increments),
        "fallback": len(increments) < 3,
    }
