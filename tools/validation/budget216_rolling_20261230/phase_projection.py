"""Rolling issue-time projections. No future measurement array is used as a forecast target here."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from context_flow import local
from frontier import STEP
from phase_at_issue import CLOCKS, FREEPORT
from warning_clock import choose, group_of

WIDTHS = (1, 6, 12)
METHODS = ("raw", "tide", "recurring", "selective")
LAGS = np.rint(CLOCKS["full"] * np.arange(1, 5)).astype(int)


@dataclass(frozen=True)
class Forecast:
    d: object
    target: np.ndarray
    swing: np.ndarray
    recurring: np.ndarray
    path: dict


def before(p, a, idx, when):
    """Most recent sample no more than one hour old at requested historical positions."""
    valid = p.stamp(idx) <= when
    q = np.full(idx.shape, np.nan)
    for back in range(5):
        j = np.clip(idx - back, 0, len(a) - 1)
        ok = valid & (idx - back == j) & (a[j] <= when) & ~np.isfinite(q)
        q[ok] = p.x[j[ok]]
        if np.array_equal(valid, np.isfinite(q)):
            break
    return q


def repeated(jump, delta):
    n = np.isfinite(delta).sum(axis=1)
    same = (np.sign(jump[:, None]) * delta >= 0.5 * abs(jump[:, None])) & (
        abs(delta) <= 2.0 * abs(jump[:, None])
    )
    return np.isfinite(jump) & (jump != 0) & (n >= 2) & (2 * same.sum(axis=1) > n)


def medians(y):
    """Median of two, three or four finite analogues. Keep hold if fewer than two."""
    a = np.sort(y, axis=-1)
    n = np.isfinite(a).sum(axis=-1)
    out = np.zeros(n.shape)
    for k in (2, 3, 4):
        ok = n == k
        if ok.any():
            out[ok] = (a[..., k // 2][ok] + a[..., (k - 1) // 2][ok]) / 2
    return out


def predict(p, delay):
    d, _, flag = local(p, choose(p, delay), "three_hours")
    z = d.front
    idx = z.index[:, None] - LAGS[None, :]
    old = before(p, z.available, idx, z.receipt[:, None])
    earlier = before(p, z.available, idx - 12, z.receipt[:, None])
    gate = repeated(d.value - d.previous, old - earlier)
    first = (z.receipt - p.base) // STEP + 1
    target = first[:, None] + np.arange(4 * max(WIDTHS))[None, :]
    hist = target[:, :, None] - LAGS[None, None, :]
    then = before(p, z.available, hist, z.receipt[:, None, None])
    delta = medians(then - old[:, None, :])
    hold = np.broadcast_to(d.value[:, None], delta.shape)
    path = {
        "raw": hold,
        "tide": hold + delta,
        "recurring": hold + np.where(gate[:, None], delta, 0.0),
        "selective": hold + np.where((gate & flag)[:, None], delta, 0.0),
    }
    return Forecast(d, target, flag, gate, path)


def group(p):
    return "freeport" if p.site == FREEPORT else group_of(p)
