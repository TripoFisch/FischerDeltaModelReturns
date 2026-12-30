"""Fit the pre-issue background after removing joint local thermal motion."""

import numpy as np
from clockset import run
from dailyrange import TIDE
from heatdelay import lagged
from tideflow import speed, trailing

MODES = ("linear", "median", "resistant")


def components(frame, name):
    n = len(frame.observed_clock)
    sun = lagged(
        frame.sun, frame.stage_volume / frame.area, np.full(len(frame.sun), 1 / 86400.0)
    )
    vel = speed(frame, name)
    signals = np.column_stack(
        (sun, vel - trailing(vel), frame.stage_volume - trailing(frame.stage_volume))
    )
    ok = np.isfinite(signals[:n]).all(axis=1) & np.isfinite(frame.observed)
    clock = (frame.observed_clock - frame.issue) / 3600
    x = signals[:n][ok]
    z = frame.observed[ok]
    _, rev, count = np.unique(
        np.ceil(clock[ok]), return_inverse=True, return_counts=True
    )
    assert len(count) >= 120
    scale = x.std(axis=0)
    physical = (np.clip(signals, x.min(axis=0), x.max(axis=0)) - x.mean(axis=0)) / scale
    design = np.column_stack((np.ones(n), clock / 24, physical[:n]))[ok]
    w = 1 / np.sqrt(count[rev])
    fit, _, rank, v = np.linalg.lstsq(design * w[:, None], z * w, rcond=None)
    assert rank == len(fit) and v[0] < 1000 * v[-1] and fit[2] >= 0
    fast = physical @ fit[2:]
    residual = z - fast[:n][ok]
    return clock[ok], residual, fast[n:]


def combine(clock, values, cut, tide=False):
    span = TIDE if tide else 24
    keep = (clock <= cut) & (clock > cut - span)
    x = clock[keep]
    y = values[keep]
    _, rev, n = np.unique(np.ceil(x), return_counts=True, return_inverse=True)
    return (
        x,
        y,
        np.bincount(rev, weights=x) / n,
        np.bincount(rev, weights=y) / n,
        1 / np.sqrt(n[rev]),
    )


def anchors(clock, residual, cut):
    x, y, m, z, w = combine(clock, residual, cut)
    *_, short, _ = combine(clock, residual, cut, True)
    recent = residual[-1]
    robust = linear = recent
    if len(z) >= 18:
        matrix = np.column_stack((np.ones(len(x)), x))
        a = np.linalg.lstsq(matrix * w[:, None], y * w, rcond=None)[0]
        linear = np.clip(a[0], y.min(), y.max())
        j, k = np.triu_indices(len(z), 1)
        slope = np.median((z[j] - z[k]) / (m[j] - m[k]))
        robust = np.clip(np.median(z - slope * m), y.min(), y.max())
    center = np.median(short) if len(short) >= 9 else recent
    return {"linear": linear, "median": center, "resistant": robust}, {
        "day": len(z),
        "tide": len(short),
    }


def effect(frame, name, issued, control):
    clock, residual, fast = components(frame, name)
    assert frame.issue + clock[-1] * 3600 == frame.last
    sample = frame.thermal + frame.damping * (
        residual[-1] + fast + frame.trend - frame.thermal
    )
    np.testing.assert_allclose(sample, control["joint"], atol=1e-10, rtol=0)
    values, details = anchors(clock, residual, (issued.cutoff - frame.issue) / 3600)
    delta = {k: float(y - residual[-1]) for k, y in values.items()}
    return {k: sample + frame.damping * v for k, v in delta.items()}, details | {
        "shift": delta
    }


if __name__ == "__main__":
    run("timeanchor", MODES, effect)
