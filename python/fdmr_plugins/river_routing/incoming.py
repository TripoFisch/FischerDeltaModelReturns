"""Experimental short-range discharge guidance from one upstream gauge."""
from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from fdmr_plugins.river_routing.causal import delayed


def incoming_wave(
    upstream_times: Sequence[float],
    upstream_flow: Sequence[float],
    downstream_times: Sequence[float],
    downstream_flow: Sequence[float],
    targets: Sequence[float],
    *,
    cutoff_s: float,
    lag_s: float,
    max_gap_s: float,
) -> np.ndarray:
    """Translate only discharge changes already on their way at cutoff_s.

    All times are seconds on the same clock. Supply data known by cutoff_s.
    Both stations need an exact reading at that time. For targets beyond one
    transit, keep the last translated value. Unknown changes and physically
    impossible estimates return NaN so callers can choose another forecast.
    Use only for downstream-flow reaches without a significant lateral input.
    This estimates gauge flow, with no new term in the river water budget.
    """
    t = np.asarray(targets, dtype=float)
    if (not np.isfinite(cutoff_s) or not np.isfinite(lag_s) or lag_s < 0
            or not np.isfinite(max_gap_s) or max_gap_s <= 0
            or t.ndim != 1 or not np.isfinite(t).all() or (t < cutoff_s).any()):
        raise ValueError("use finite targets at or after the cutoff and a nonnegative transit")

    def history(times, flows):
        x = np.asarray(times, dtype=float)
        q = np.asarray(flows, dtype=float)
        if (x.ndim != 1 or q.shape != x.shape or not np.isfinite(x).all()
                or (np.diff(x) <= 0).any()):
            raise ValueError("each flow record needs aligned values and strictly increasing times")
        n = np.searchsorted(x, cutoff_s, side="right")
        v = q[:n]
        if np.isinf(v).any() or (v < 0).any():
            raise ValueError("this method requires nonnegative downstream flow")
        return x[:n], v

    x, q = history(upstream_times, upstream_flow)
    y, local = history(downstream_times, downstream_flow)
    if (not len(x) or not len(y) or x[-1] != cutoff_s or y[-1] != cutoff_s
            or not np.isfinite(q[-1]) or not np.isfinite(local[-1])):
        return np.full_like(t, np.nan)

    sources = np.minimum(np.r_[cutoff_s, t] - lag_s, cutoff_s)
    # Sample only the truncated history. Passing the arrival time to delayed
    # also keeps interpolation causal when the transit is shorter than a gap.
    arrivals = np.r_[cutoff_s, t]
    values = delayed(x, q, arrivals, lag_s, max_gap_s)
    values[sources == cutoff_s] = q[-1]
    result = local[-1] + (values[1:] - values[0])
    return np.where(result >= 0, result, np.nan)
