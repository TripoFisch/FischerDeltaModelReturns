"""One-sided, location-independent alternatives for point warning evidence."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from phase_projection import LAGS, before, medians
from wave_gate import prior_gates

OPTIONS = ("relative", "clock", "trend", "both")


@dataclass(frozen=True)
class Context:
    previous: np.ndarray
    support: np.ndarray
    coherent: np.ndarray
    tide: np.ndarray
    trend: np.ndarray
    regular: np.ndarray
    phase: np.ndarray


def context(p, d):
    z = d.front
    eligible = d.eligible["motion"]
    old = z.before
    coherent = prior_gates(p, z)["clock_choice"]
    earlier = old[:, None] - LAGS
    near = z.index[:, None] - LAGS
    delta = before(p, z.available, near, z.receipt[:, None]) - before(
        p, z.available, earlier, z.receipt[:, None]
    )
    use = eligible & coherent & (np.isfinite(delta).sum(axis=1) >= 2)
    adjustment = medians(delta)
    predicted = d.previous + adjustment
    prior = old - (z.index - old)
    ok = eligible & (prior >= 0) & (z.available[np.maximum(prior, 0)] <= z.receipt)
    move = d.previous - p.x[np.maximum(prior, 0)]
    bounded = np.clip(move, -0.2 * d.scale, 0.2 * d.scale)
    trend = d.previous + np.where(ok, bounded, 0.0)
    regular = np.maximum(0.25, np.maximum(0.2 * d.scale, 8 * d.motion))
    phase = np.maximum(
        0.25,
        np.maximum(0.2 * np.maximum(abs(d.previous), abs(predicted)), 2 * d.motion),
    )
    return Context(d.previous, eligible, use, predicted, trend, regular, phase)


def options(ctx, observation):
    raw = ctx.support & (abs(observation - ctx.previous) > ctx.regular)
    trend = ctx.support & (abs(observation - ctx.trend) > ctx.regular)
    tide = ctx.support & (abs(observation - ctx.tide) > ctx.phase)
    return {
        "relative": raw,
        "clock": np.where(ctx.coherent, tide, raw),
        "trend": np.where(ctx.coherent, tide, trend),
        "both": np.where(ctx.coherent, tide, raw & trend),
    }
