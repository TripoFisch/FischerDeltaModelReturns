"""A reduced momentum balance with no current calibration. SI units throughout."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
from scipy.interpolate import CubicSpline

from barometer import GRAVITY
from corridor import BANK


@lru_cache
def channel():
    record = json.loads(Path("sections.json").read_bytes())["profiles"]["4"]
    sections = [s["connected"] for s in record["sections"]]
    depth = sum(z["area"] for z in sections) / sum(z["width"] for z in sections)
    return record["length"], depth, BANK[4][-1]


def response(hourly, step=60):
    # Input heights at the two gauges are already on the same NAVD88 reference.
    length, depth, n = channel()
    assert hourly.shape == (385, 2)
    elevation = CubicSpline(np.arange(-48, 337) * 3600, hourly, axis=0)
    t = np.arange(-48 * 3600, 336 * 3600 + 1, step)
    levels = elevation(t)
    accel = (levels[:, 0] - levels[:, 1]) * GRAVITY / length
    half = elevation(t[:-1] + step / 2)
    mid = (half[:, 0] - half[:, 1]) * GRAVITY / length
    drag = GRAVITY * n**2 / depth ** (4 / 3)
    u = np.zeros(len(t))

    def rate(v, g):
        return g - drag * v * abs(v)

    for i, v in enumerate(u[:-1]):
        a = rate(v, accel[i])
        b = rate(v + 0.5 * step * a, mid[i])
        c = rate(v + 0.5 * step * b, mid[i])
        d = rate(v + step * c, accel[i + 1])
        u[i + 1] = v + (a + 2 * b + 2 * c + d) * step / 6
    steady = np.sign(accel) * np.sqrt(abs(accel) / drag)
    rise = elevation(t, 1).mean(1) * length / (2 * depth)
    assert np.isfinite(u).all()
    return t, {"inertia": u, "steady": steady, "storage": u + rise}


def currents(hourly, seconds):
    times, predict = response(hourly)
    fine, finer = response(hourly, 30)
    assert np.array_equal(fine[::2], times)
    # Subsample solver output at actual observed native minutes. No target interpolation.
    i = np.searchsorted(times, seconds)
    np.testing.assert_array_equal(times[i], seconds)
    error = (
        np.max(abs(predict["inertia"][i] - finer["inertia"][2 * i])) if len(i) else None
    )
    return {name: values[i] for name, values in predict.items()}, error


def test_uniform_motion():
    k = np.arange(385) * 3600.0
    level = np.tile((1e-6 * k)[:, None], (1, 2))
    q, err = currents(level, np.arange(60, 86401, 60))
    length, depth, _ = channel()
    assert err < 1e-12
    np.testing.assert_allclose(q["inertia"], 0.0, atol=1e-12)
    np.testing.assert_allclose(q["storage"], length / (2 * depth) * 1e-6, atol=1e-10)


def test_head_sign():
    level = np.zeros((385, 2))
    level[:, 0] = 0.1
    q, err = currents(level, np.arange(60, 86401, 60))
    assert err < 1e-7
    assert np.all(q["inertia"] > 0)
    np.testing.assert_allclose(q["inertia"], q["steady"], rtol=1e-6)
