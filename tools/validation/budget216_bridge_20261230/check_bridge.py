import numpy as np
import pytest
from bridge_check import compare, lag_change, positions, project


def test_multiple_vertices_and_tail():
    xy = np.array([[0, 0], [0, 0], [10, 0], [10, 10]], dtype=float)
    arc = np.array([0, 0, 100, 200])
    assert project(xy, arc, np.array([4, 1]))["arc_m"] == 40
    assert project(xy, arc, np.array([10, 11]))["clipped"]
    with pytest.raises(ValueError):
        project(xy, arc[::-1], np.array([1, 1]))


def test_hole_breaks_change():
    y = np.array([0.0, 1.0, 2.0, 4.0, 6.0])
    mask = np.array([True, False, True, True, True])
    assert lag_change(y, y * 0, mask, 1) == {"hours": 2, "ss": 8, "rmse": 2}


def test_pure_loss_constant():
    r = compare(np.full(504, 10.0), np.full(504, 6.0), {"a": 1800.0})
    assert r["hours"] == 336
    for case in r["cases"]["a"].values():
        assert case["hour"]["rmse"] == 0
        assert case["day"]["rmse"] == 0
        assert case["short_5pct"] and abs(case["gap"] + 4) < 1.0e-10


def test_locations():
    assert set(positions()) == {"OBB", "OBBC1", "RIP", "RIPC1", "VNSC1"}
