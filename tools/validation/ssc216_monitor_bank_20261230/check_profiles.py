import numpy as np
import shapely as sh
from profiles import X, coordinates, section_slice


def test_connected_only():
    z = np.full_like(X, 1.0)
    z[97:104] = -3.0
    z[90:95] = -45.0
    wet = np.ones_like(z, dtype=bool)
    v = section_slice(z, wet, 0.0, 0)
    assert v["section_m2"] == 210 and v["width_m"] == 70
    assert np.isclose(v["velocity_ratio"], 1)
    assert not section_slice(z, wet, 0.0, -70)["inside"]
    z[:98] = -4.0
    assert section_slice(z, wet, 0.0, 0)["status"] == "unbounded"
    wet[97:104] = False
    assert section_slice(z, wet, 0.0, 0)["status"] == "no_wet_axis"


def test_zero_offset_and_slope():
    line = sh.LineString([(0, 1), (100, 1)])
    point, normal = coordinates(line, 25.0, 50.0)
    np.testing.assert_array_equal(point, [25.0, 1.0])
    np.testing.assert_array_equal(normal, [0.0, 1.0])
    z = np.full_like(X, 2.0)
    z[93:109] = -2.0
    z[100] = -7.0
    wet = z < 0
    assert section_slice(z, wet, 0.0, 0.0)["velocity_ratio"] > 1
    assert section_slice(z, wet, 0.0, 40.0)["velocity_ratio"] < 1
