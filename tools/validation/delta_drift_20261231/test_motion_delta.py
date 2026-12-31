import numpy as np
import pytest
from motion_delta import consensus, persistence, release


def test_movement():
    d = np.array([0.0, 1.0, 2.0, 1.0, 0.0, -1.0])
    np.testing.assert_allclose(persistence(d), [0, 1, 1, 1 / 3, 0, 0.2])
    np.testing.assert_allclose(persistence(-d), persistence(d))
    np.testing.assert_array_equal(persistence(d * 0), d * 0)
    with pytest.raises(ValueError):
        persistence(d + 1)


def test_mixed_and_missing_donors():
    movement = {
        "a": np.array([0.0, 1.0, -1.0]),
        "b": np.array([0.0, 5.0, -5.0]),
        "c": np.array([0.0, -2.0, -2.0]),
    }
    np.testing.assert_allclose(
        consensus("a", movement, {"b": 0.6, "c": 0.4}), [0.0, 0.2, 1.0]
    )
    np.testing.assert_allclose(consensus("a", movement, {"b": 1.0}), 0.0)
    with pytest.raises(ValueError):
        consensus("a", movement, {"a": 0.4, "b": 0.6})


def test_ramp_and_no_donor_fallback():
    h = np.array([0.0, 25.0, 50.0, 75.0])
    values = {
        k: np.full(len(h), x)
        for k, x in zip(
            ("amplitude", "issued", "combined", "envelope", "damped"), [30, 10, 5, 1, 2]
        )
    }
    curves = release(h, values, 0.5, np.ones_like(h), np.zeros_like(h))
    np.testing.assert_allclose(curves["path"], [1, 1.5, 2, 2])
    np.testing.assert_allclose(curves["restore"], [5, 12.5, 20, 20])
    for m in ("coherent", "joint"):
        np.testing.assert_array_equal(curves[m], values["combined"])
