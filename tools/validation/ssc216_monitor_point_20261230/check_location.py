import numpy as np
import pytest
from read_points import interpolate, positions


def test_linear_motion_and_boundaries():
    f = np.tile([1.0, 3.0, 5.0, 7.0], (5, 1))
    at = np.array([0.0, 0.5, 1.0, 1.25, 4.0])
    np.testing.assert_allclose(interpolate(f, at, 4.0), [1, 1, 2, 2.5, 7])
    np.testing.assert_allclose(interpolate(f * 0 + 8, at, 4.0), 8.0)
    with pytest.raises(ValueError):
        interpolate(f, 4.01, 4.0)


def test_unknown_location_fallback():
    pos, missing = positions("A", {"distance": 10}, 4.0, 4, {})
    assert pos["nominal"] == pos["sample"] == pos["overlay"]
    assert "overlay_arc" in missing
    assert pos["plus_cell"] == 4.0
