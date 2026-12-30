import numpy as np
import pytest
from inventory import between, coverage, longest, storage
from shapely.geometry import LineString, box


def test_select_longest_earliest():
    q = np.array([1, 1, 0, 1, 1, 0, 1], dtype=bool)
    selected, n = longest(q)
    assert n == 3 and np.array_equal(np.flatnonzero(selected), [0, 1])
    with pytest.raises(ValueError):
        longest(~np.ones(3, dtype=bool))


def test_cropped_path():
    xy = np.array([[0.0, 0.0], [10.0, 0.0], [10.0, 10.0]])
    z = between(xy, np.array([0, 50, 100]), 25, 75)
    assert np.allclose(z, [[5.0, 0.0], [10.0, 0.0], [10.0, 5.0]])
    with pytest.raises(ValueError):
        between(xy, np.array([0, 50, 100]), 25, 110)


def test_shared_water_counted_once():
    x = LineString([(0, 0), (1000, 0)])
    r = coverage(box(0.0, -100, 1000, 100), {"x": x, "y": x}, 100.0)
    assert r["mapped_km2"] == pytest.approx(0.2)
    assert r["corridor_km2"] == pytest.approx(0.2)


def test_units_and_missing():
    q = {k: np.zeros(8) for k in ("11390500", "FSB", "11424000", "CDR", "RCS", "FWB")}
    q["11425500"] = np.full(8, 100.0)
    mask = np.arange(8) < 4
    row = storage(q, mask, 4, "middle", {"x": {"mapped_km2": 0.36}})
    assert row["fall_m"]["x"]["mapped_km2"][0] == pytest.approx(1.0)
    assert row["gap_offset_m3s"][0] == pytest.approx(-100.0)
