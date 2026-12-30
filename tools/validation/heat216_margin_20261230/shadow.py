"""Read-only point-forecast shadow. This module cannot change a model cycle.

Call per nominal water body with precomputed forecast trajectories and one
temperature per channel. A mixed-region panel or repeated depths at one
station are not interchangeable with the independent point inputs here.
"""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class Clock:
    """Unix seconds. Receipt is the latest delivery of any input to a column."""

    issue: int
    source_cycle: int
    latest_obs: int
    received: int | None

    def eligible(self, *, retrospective):
        for tick in (self.issue, self.source_cycle, self.latest_obs, self.received):
            if tick is not None and (
                not isinstance(tick, (int, np.integer)) or isinstance(tick, bool)
            ):
                raise ValueError("Source times must be integer seconds")
        if None in (self.issue, self.source_cycle, self.latest_obs):
            raise ValueError("Missing issue or initialized time")
        if self.source_cycle > self.issue or self.latest_obs > self.issue:
            raise ValueError("Input measured or initialized after issue")
        if self.received is not None and self.received < max(
            self.latest_obs, self.source_cycle
        ):
            raise ValueError("Receipt precedes source measurement")
        return retrospective or (
            self.received is not None and self.received <= self.issue
        )


def smooth(values, n):
    """Centred means on the shared forecast support. No future samples of observations."""
    windows = np.lib.stride_tricks.sliding_window_view(values, n, axis=0)
    daily = windows.mean(axis=-1)
    return np.column_stack(
        [
            np.interp(np.arange(len(values)), np.arange(len(s)) + (n - 1) * 0.5, s)
            for s in daily.T
        ]
    )


def pool(clocks, times, forecast, available, *, retrospective=False):
    """Blend only slow changes from at least three earlier eligible peers.

    Missing or late columns cannot lend or receive a change. The caller must
    handle the returned eligibility flags before using any unchanged column.
    The entire local forecast must have been computable at issue, including
    any meteorological forecast values for later days. Never pass measurements
    in place of predicted trajectories.
    """
    t = np.asarray(times)
    p = np.asarray(forecast, dtype=float)
    enough = np.asarray(available, dtype=bool)
    if (
        not clocks
        or len({c.issue for c in clocks}) != 1
        or not isinstance(retrospective, bool)
    ):
        raise ValueError("Missing or mixed issue times")
    issue = clocks[0].issue
    if (
        t.ndim != 1
        or len(t) < 2
        or t.dtype.kind not in "iu"
        or not 1 <= len(clocks) <= 128
        or p.shape != (len(t), len(clocks))
        or enough.shape != (len(clocks),)
    ):
        raise ValueError("Missing or excessive forecast panel")
    step = int(t[0]) - issue
    if (
        step not in (900, 3600)
        or len(t) < 90000 // step
        or len(t) > 14 * 86400 // step
        or not np.all(np.diff(t) == step)
    ):
        raise ValueError(
            "Expected common quarter-hour or hourly forecasts through 14 days"
        )
    eligible = np.array([q.eligible(retrospective=retrospective) for q in clocks])
    use = eligible & enough & np.isfinite(p).all(axis=0)
    out = p.copy()
    if use.sum() >= 4:
        trend = smooth(p[:, use], 90000 // step)
        trend -= trend[0].copy()
        peer_mean = (trend.sum(axis=1)[:, None] - trend) / (use.sum() - 1)
        exchange = -0.5 * np.expm1(-np.maximum((t - issue) / 86400.0 - 1.0, 0.0))
        out[:, use] += exchange[:, None] * (peer_mean - trend)
    return out, use
