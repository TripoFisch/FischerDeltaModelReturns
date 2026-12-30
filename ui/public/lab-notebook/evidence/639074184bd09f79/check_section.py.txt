"""Distinguish a continuous wetted section from isolated low cells."""

import numpy as np
from section import linked, measure


def test_false_connection_corner():
    x = np.broadcast_to(np.arange(15) * 10 + 5, (3, 15))
    y = np.zeros_like(x)
    wet = np.ones_like(x, dtype=bool)
    wet[:, 7] = False
    wet[0, 7] = True
    wet[0, 6] = False
    seed, yes = linked(wet, x, y, 150)
    assert not yes and not seed[:, 8:].any()
    wet[0, 6] = True
    assert linked(wet, x, y, 150)[1]


def test_overlap_and_depth():
    x = 5 + np.arange(22)[None, :] * 10.0
    y = 5 + np.arange(14)[:, None] * 10.0
    z = np.full((14, 22), -10.0)
    wet = np.ones_like(z, dtype=bool)
    counted = np.broadcast_to(y < 70, z.shape)
    s = measure(
        z,
        wet,
        x,
        y,
        np.array([10.0, 70.0]),
        np.array([200.0, 70.0]),
        counted,
        {1: counted},
        60.0,
    )
    r = s["cuts"]["0.0"]["shore"]
    assert r["through"] and r["deep_through"]
    assert r["connected_m3"] == 190 * 120 * 10
    assert r["lower_half_m3"] == 190 * 120 * 5
    assert r["new_lower_half_m3"] == 190 * 60 * 5


def test_no_stage_water():
    x = np.broadcast_to(np.arange(15) * 10 + 5, (6, 15))
    connected, through = linked(x > 70, x, np.zeros_like(x), 150)
    assert not connected.any() and not through
