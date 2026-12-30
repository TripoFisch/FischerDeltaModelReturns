"""Compute two admissible sensor forecasts on one physical and observational mask.

The regional and daily-change air forecasts each have their own heat and donor
trajectories. The estimate never reads an archive. It requires both scenarios
and refuses to silently replace missing information with a different estimate.
"""

from dataclasses import dataclass

import numpy as np
from thermal_point import Donor, Result, Section, Timing, Unsupported, estimate


@dataclass(frozen=True)
class Scenario:
    clock: Timing
    reach: Section
    sources: tuple[Donor, ...]


@dataclass(frozen=True)
class Pair:
    regional: Result
    difference: Result
    temperature_c: np.ndarray
    matched_water_c: np.ndarray
    issued: bool = False


def member(s, archive):
    if (
        not isinstance(s, Scenario)
        or not isinstance(s.clock, Timing)
        or not isinstance(s.reach, Section)
        or not isinstance(s.sources, tuple)
        or not all(isinstance(q, Donor) for q in s.sources)
    ):
        raise Unsupported("Missing or malformed air scenario")
    return estimate(s.clock, s.reach, s.sources, allow_unverified_archive=archive)


def supply(s):
    return {
        q.channel: (q.issue, q.latest_observation, q.received)
        for q in s.sources
        if q.channel != s.reach.channel
    }


def pair(regional, difference, *, allow_unverified_archive=False):
    """Compare two air forecasts with identical clocks, hydraulics and reporters."""
    a = member(regional, allow_unverified_archive)
    b = member(difference, allow_unverified_archive)
    r = regional.reach
    d = difference.reach
    if (
        regional.clock != difference.clock
        or (r.channel, r.length_m, r.position_m)
        != (d.channel, d.length_m, d.position_m)
        or supply(regional) != supply(difference)
    ):
        raise Unsupported("Mismatched clocks, receiving position or donors")
    for field in (
        "clock_s",
        "observations_c",
        "solar_w_m2",
        "volume_m3",
        "area_m2",
        "end_flow_m3_s",
    ):
        if not np.array_equal(getattr(r, field), getattr(d, field), equal_nan=True):
            raise Unsupported("Mismatched " + field)
    return Pair(
        a,
        b,
        0.5 * (a.temperature_c + b.temperature_c),
        0.5 * (np.asarray(r.water_c, float) + np.asarray(d.water_c, float)),
    )
