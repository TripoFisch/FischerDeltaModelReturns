"""Resolve a previously validated, forecast-only thermal estimate into additive terms."""

from dataclasses import dataclass

import numpy as np
from paired_point import Scenario, member, pair, supply
from thermal_point import DAY, HEAT, STEP, Unsupported, fit, physical, validate


def trailing(x, n=DAY):
    total = np.cumsum(np.r_[0.0, x])
    return np.pad(total[n:] - total[:-n], (n - 1, 0), mode="edge")


def retained(exposure):
    # The reference calculation starts at the first already issued model sample.
    return np.exp(-(np.cumsum(exposure) - exposure[0]))


def carry(deltas, cost):
    result = np.zeros(len(cost))
    for i, d in enumerate(deltas, 1):
        result[i] = np.exp(-cost[i]) * result[i - 1] + d
    return result


@dataclass(frozen=True)
class Field:
    state: Scenario
    forecast: np.ndarray
    anchor: float
    geometry: np.ndarray
    cost: np.ndarray
    retention: np.ndarray
    phase: np.ndarray
    increments: np.ndarray
    trend: np.ndarray

    @property
    def water(self):
        return self.state.reach.water_c

    @property
    def parts(self):
        """Bulk relaxation, light and tide, transferred trend. Sum plus anchor recovers forecast."""
        k = self.retention
        return np.array(
            [(1 - k) * (self.water - self.anchor), k * self.phase, k * self.trend]
        )


def resolve(state, out):
    if out.fallback:
        raise Unsupported(
            "A complete decomposition needs at least three independent donors"
        )
    reach = state.reach
    t, history, last = validate(state.clock, reach)
    depth, z = physical(reach, t)
    phase = 0.5 * (fit(z, t, history, last) + fit(z[:, :2], t, history, last))
    increments = np.array(
        [q.change_c for q in state.sources if q.channel != reach.channel]
    )
    cost = STEP * np.asarray(reach.loss_w_m2_k, float) / (HEAT * depth)
    cooling = trailing(np.asarray(reach.net_w_m2, float)) < 0
    retention = retained(cost * cooling)
    trend = carry(np.median(increments, axis=0), cost)
    f = Field(
        state,
        out.temperature_c,
        float(history[last]),
        z,
        cost,
        retention,
        phase,
        increments,
        trend,
    )
    if not np.allclose(f.anchor + f.parts.sum(axis=0), f.forecast, rtol=0, atol=1e-10):
        raise Unsupported("Heat and starting-temperature terms do not close")
    return f


@dataclass(frozen=True)
class Conditions:
    original: Field
    regional: Field
    difference: Field

    @property
    def paired(self):
        return 0.5 * (self.regional.forecast + self.difference.forecast)

    @property
    def matched(self):
        return 0.5 * (
            np.asarray(self.regional.water, float)
            + np.asarray(self.difference.water, float)
        )

    @property
    def extra(self):
        return self.regional, self.difference

    @property
    def all(self):
        return self.original, *self.extra

    @property
    def days(self):
        return np.arange(len(self.paired)) / DAY


def prepare(original, regional, difference, *, allow_unverified_archive=False):
    """Accept only complete scenarios at the exact same location, support and cutoff."""
    basic = member(original, allow_unverified_archive)
    paired = pair(
        regional, difference, allow_unverified_archive=allow_unverified_archive
    )
    a, b = original.reach, regional.reach
    if (
        original.clock != regional.clock
        or supply(original) != supply(regional)
        or (a.channel, a.length_m, a.position_m)
        != (b.channel, b.length_m, b.position_m)
    ):
        raise Unsupported("Unmatched original scenario")
    for key in (
        "observations_c",
        "volume_m3",
        "area_m2",
        "solar_w_m2",
        "end_flow_m3_s",
        "clock_s",
    ):
        if not np.array_equal(getattr(a, key), getattr(b, key), equal_nan=True):
            raise Unsupported("Inconsistent original " + key)
    return Conditions(
        resolve(original, basic),
        resolve(regional, paired.regional),
        resolve(difference, paired.difference),
    )
