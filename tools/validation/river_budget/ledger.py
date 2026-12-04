"""Simultaneous measured-flux accounting on explicitly shared coverage.

The residual is not a measured diversion or a calibrated storage term.
Tributary boundaries are their gauges, so the control volume also includes
the tributary reaches between those gauges and the mainstem confluence.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Series:
    times: np.ndarray
    values: np.ndarray
    max_gap_s: float

    def __post_init__(self):
        t, q = np.asarray(self.times, dtype=float), np.asarray(self.values, dtype=float)
        if (t.ndim != 1 or q.ndim != 1 or len(t) != len(q) or not len(t)
                or not np.isfinite(t).all() or np.isinf(q).any()
                or np.any(np.diff(t) <= 0) or not np.isfinite(self.max_gap_s) or self.max_gap_s <= 0):
            raise ValueError('Ordered finite times, aligned values and a positive gap bound are required')
        object.__setattr__(self, 'times', t)
        object.__setattr__(self, 'values', q)


def sample(series: Series, times) -> np.ndarray:
    """Retrospective piecewise-linear sample, never across invalid support.

    This is a simultaneous volume-accounting operation, not a causal forecast
    sampler. Exact readings remain usable adjacent to a missing interval.
    """
    target = np.asarray(times, dtype=float)
    if target.ndim != 1 or not np.isfinite(target).all():
        raise ValueError('Finite one-dimensional target times required')
    t, q = series.times, series.values
    result = np.full(len(target), np.nan)
    hi = np.searchsorted(t, target)
    safe = np.minimum(hi, len(t) - 1)
    exact = (hi < len(t)) & (t[safe] == target)
    result[exact] = q[safe[exact]]
    use = np.flatnonzero((~exact) & (hi > 0) & (hi < len(t)))
    right, left = hi[use], hi[use] - 1
    good = np.isfinite(q[left]) & np.isfinite(q[right]) & (t[right] - t[left] <= series.max_gap_s)
    use, left, right = use[good], left[good], right[good]
    weight = (target[use] - t[left]) / (t[right] - t[left])
    result[use] = (1 - weight) * q[left] + weight * q[right]
    return result


def covered_volume(inputs: dict[str, Series], outputs: dict[str, Series], start: float, end: float) -> dict:
    """Integrate every measured boundary over exactly the same intervals.

    A union of source knots retains subintervals at different cadences and
    avoids inventing coverage at either window edge. No lag is applied.
    Positive residual means measured inflow exceeds measured outflow; it can
    represent storage gain, unmeasured withdrawals or measurement error.
    """
    if not inputs or not outputs or set(inputs) & set(outputs):
        raise ValueError('Distinct named inputs and outputs are required')
    if not np.isfinite([start, end]).all() or end <= start:
        raise ValueError('A finite increasing interval is required')
    all_series = {**inputs, **outputs}
    knots = np.unique(np.concatenate([[start, end], *[
        s.times[(s.times > start) & (s.times < end)] for s in all_series.values()]]))
    sampled = {name: sample(s, knots) for name, s in all_series.items()}
    dt = np.diff(knots)
    covered = dt <= min(s.max_gap_s for s in all_series.values())
    for values in sampled.values():
        covered &= np.isfinite(values[:-1]) & np.isfinite(values[1:])
    seconds = float(dt[covered].sum())
    volumes = {name: (float(np.sum((values[:-1][covered] + values[1:][covered]) * .5 * dt[covered]))
                     if seconds else None) for name, values in sampled.items()}
    total_in = sum(volumes[name] for name in inputs) if seconds else None
    total_out = sum(volumes[name] for name in outputs) if seconds else None
    residual = total_in - total_out if seconds else None
    return {
        'status': 'budget_unresolved' if seconds else 'no_common_covered_interval',
        'start': start, 'end': end, 'window_hours': (end - start) / 3600,
        'covered_hours': seconds / 3600, 'coverage_fraction': seconds / (end - start),
        'covered_intervals': int(covered.sum()), 'total_intervals': len(dt),
        'boundary_volume_covered_m3': volumes,
        'measured_inflow_volume_covered_m3': total_in,
        'measured_outflow_volume_covered_m3': total_out,
        'unresolved_storage_missing_flux_error_m3': residual,
        'unresolved_mean_m3s_on_covered_support': residual / seconds if seconds else None,
        'sign_convention': 'Positive = measured inflow minus measured outflow; not an identified storage or diversion.',
        'clock': 'All boundaries at the same clock time; no transit shift.',
        'covered_intervals_utc_seconds': [[float(a), float(b)] for a, b in zip(knots[:-1][covered], knots[1:][covered])],
    }
