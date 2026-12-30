import numpy as np
import pytest
import shapely as sh
from lag_scale import scale
from section_cards import cross


def test_bank():
    line = sh.LineString([(0, 0), (200, 0)])
    water = sh.union_all(
        [sh.box(0, -10, 200, 15), sh.box(0, -4, 200, 13), sh.box(0, 30, 200, 50)]
    )
    r = cross(line, sh.Point(100, 8), water)
    assert r["left_m"] == 8 and r["cross_width_m"] == 25 and r["same_segment"]
    z = cross(sh.reverse(line), sh.Point(100, 32), water)
    assert z["left_m"] == -32 and not z["same_segment"]
    assert np.allclose(z["banks_m"], [-15, 10])


def test_transect_cutoff():
    assert (
        cross(
            sh.LineString([(0, 0), (200, 0)]),
            sh.Point(100, 8),
            sh.box(0, -10, 200, 15),
            10,
        )["cross_width_m"]
        is None
    )


def test_velocity():
    assert scale(3600, -60) == pytest.approx(-1.0)
    assert scale(3600, 0) is None and scale(3600, None) is None
