"""Independent lag-routing diagnostics with explicit finite source support.

Each input is an independent release, tributary or withdrawal. Translation
preserves the complete input hydrograph's volume; it does not simulate
attenuation, backwater, lateral exchange or geometric channel storage.
This is an experimental benchmark, not the default river flow model.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Component:
    name: str
    times: Sequence[float]
    values: Sequence[float]
    lag_s: float


def delayed(times, values, targets, lag_s: float, max_gap_s: float) -> np.ndarray:
    """Sample the piecewise-linear forcing at target minus nonnegative lag.

    Missing values, long gaps and samples outside the provided time interval
    remain NaN. Interpolation requires both source endpoints to be no later
    than the target time. Exact finite source samples remain usable beside a gap.
    """
    t, v, target = (np.asarray(x, dtype=float) for x in (times, values, targets))
    if (t.ndim != 1 or v.ndim != 1 or target.ndim != 1 or len(t) != len(v)
            or not np.isfinite(t).all() or not np.isfinite(target).all()
            or np.isinf(v).any() or np.any(np.diff(t) <= 0)
            or not np.isfinite(lag_s) or lag_s < 0
            or not np.isfinite(max_gap_s) or max_gap_s <= 0):
        raise ValueError('finite ordered times, aligned values and nonnegative delay required')
    result = np.full(len(target), np.nan)
    if not len(t):
        return result
    query = target - lag_s
    right = np.searchsorted(t, query)
    clipped = np.minimum(right, len(t) - 1)
    exact = (right < len(t)) & (t[clipped] == query)
    result[exact] = v[clipped[exact]]
    inside = (~exact) & (right > 0) & (right < len(t))
    positions = np.flatnonzero(inside)
    hi = right[positions]
    lo = hi - 1
    valid = (np.isfinite(v[lo]) & np.isfinite(v[hi])
             & (t[hi] - t[lo] <= max_gap_s) & (t[hi] <= target[positions]))
    positions, lo, hi = positions[valid], lo[valid], hi[valid]
    weight = (query[positions] - t[lo]) / (t[hi] - t[lo])
    result[positions] = (1 - weight) * v[lo] + weight * v[hi]
    return result


def route(components: Sequence[Component], targets, max_gap_s: float) -> np.ndarray:
    """Sum independently delayed inputs; any missing contribution stays missing."""
    if not components or len({c.name for c in components}) != len(components):
        raise ValueError('at least one component with a unique name is required')
    return np.sum([delayed(c.times, c.values, targets, c.lag_s, max_gap_s)
                   for c in components], axis=0)
