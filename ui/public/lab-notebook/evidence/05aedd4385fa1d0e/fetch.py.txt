"""Reach-scale wind shelter. Reduce exchange only, keeping the no-wind term."""

import os
from pathlib import Path

import numpy as np
from shadow import BINS, HEIGHT, geometry
from slip import Speed, native, unit_wind

MODES = ("fetch", "crosswise", "isotropic")
LENGTH = 10.0 * HEIGHT


def exposure(direction, width, weights, mode):
    if mode == "isotropic":
        weights = np.repeat(weights.sum(axis=1)[:, None] / BINS, BINS, axis=1)
    elif mode == "crosswise":
        weights = np.roll(weights, BINS // 2, axis=1)
    else:
        assert mode == "fetch"
    east, north = direction.T
    # Integrate exp(-x/L) across width, where x is distance along the wind.
    lost = np.zeros_like(width, dtype=float)
    for j, theta in enumerate(np.arange(BINS) * (np.pi / BINS)):
        valid = weights[:, j] > 0.0
        if not valid.any():
            continue
        bank = LENGTH * np.abs(north * np.cos(theta) - east * np.sin(theta))
        open_width = width[:, valid]
        scaled = np.divide(
            open_width,
            bank[:, None],
            out=np.zeros_like(open_width, dtype=float),
            where=bank[:, None] > 1e-10,
        )
        loss = np.divide(
            -np.expm1(-scaled), scaled, out=np.zeros_like(scaled), where=scaled > 0
        )
        lost[:, valid] += loss * weights[None, valid, j]
    assert np.min(lost) >= 0.0 and np.max(lost) < 1.0 + 1e-10
    return np.maximum(0.0, 1.0 - lost)


def install(air, factor, at, cell):
    # One exchange formula scales with wind squared. The other is linear.
    # Give each its equivalent speed to scale the wind terms by the same factor.
    np.testing.assert_array_equal(air.wind, air.other.wind)
    old = air.wind[at + 1 :, None]
    air.wind = Speed(air.wind, np.sqrt(factor) * old, cell, at)
    air.other.wind = Speed(air.other.wind, factor * old, cell, at)
    return air


def prepare(air, cfg, g, w, sections, clock, at, mode):
    t = clock[at + 1 :]
    ticks, x, y, sha = native(Path(os.environ["X"]), int(clock[at]))
    direction, usable = unit_wind(t, ticks, x, y)
    area = sections.surface[at + 1 :].astype(float)
    length = 0.3048 * np.asarray(g.lengths_ft)
    assert min(length) > 0 and np.min(area) >= 0
    hist, note = geometry(g.channel_ids, Path(os.environ["OPTICS_MAP"]))
    eligible = usable[:, None] & (hist.sum(axis=1) > 0.0)[None, :] & (area > 0)
    native_time = (t >= ticks[0]) & (t <= ticks[-1])
    wet = area[eligible].sum()
    share = wet / area[native_time].sum()
    assert 0.95 <= share <= 1.0 + 1e-10
    factor = exposure(direction, area / length, hist, mode)
    assert np.all(factor[~eligible] == 1.0)
    old = air.wind[at + 1 :, None]
    assert np.isfinite(old).all() and np.min(old) >= 0.0
    diff = (factor - 1.0) * old
    quadratic = (np.sqrt(factor) - 1.0) * old
    assert np.max(diff) <= 0.0 and np.max(quadratic) <= 0.0
    assert np.all(diff <= quadratic + 1e-10)
    info = {
        **note,
        "raw_sha256": sha,
        "first": int(ticks[0]),
        "last": int(ticks[-1]),
        "steps": len(t),
        "native_steps": int(native_time.sum()),
        "outside": int((~native_time).sum()),
        "coverage": float(share),
        "wake_m": LENGTH,
        "attenuation": float((area * (1 - factor)).sum() / wet),
        "mean_change_ms": float((area * diff).sum() / wet),
        "rms_change_ms": float(np.sqrt((area * diff**2).sum() / wet)),
        "mean_quadratic_ms": float((area * quadratic).sum() / wet),
        "rms_quadratic_ms": float(np.sqrt((area * quadratic**2).sum() / wet)),
    }
    return install(air, factor, at, g.net.channel_of), lambda: info
