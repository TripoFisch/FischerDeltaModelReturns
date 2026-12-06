"""Manufactured checks independent of observed/model outcomes."""
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from acquire import descriptor
from native_operator import (
    NativeFields,
    barycentric,
    decompose,
    layer_average,
    offset_point,
    temporal_pair,
)


def test_depth_overlap_preserves_integral_and_constant_control():
    velocity = [[2, -1], [0, 3]]
    values, status = layer_average([0, 2, 5], velocity, [[1, 4], [0, 5], [2, 3]])
    np.testing.assert_allclose(values, [[2 / 3, 5 / 3], [0.8, 1.4], [0, 3]])
    assert status.tolist() == [0, 0, 0]


@pytest.mark.parametrize('edges', ([0, np.nan, 5], [0, np.inf, 5], [0, 3, 2]))
def test_invalid_vertical_geometry_refuses(edges):
    values, status = layer_average(edges, [[1, 2], [3, 4]], [[1, 2]])
    assert np.isnan(values).all() and status.tolist() == [4]


def test_partial_cells_and_invalid_bounds_are_not_extrapolated():
    values, status = layer_average([0, 5], [[1, 2]], [[-0.5, 0.5], [4.75, 5.25], [2, 2], [np.nan, 3]])
    assert np.isnan(values).all() and status.tolist() == [4] * 4


def test_unused_missing_layer_does_not_poison_shallow_cells():
    values, status = layer_average([0, 2, 4], [[1, 2], [np.nan, 3]], [[0.5, 1.5], [1.5, 2.5]])
    np.testing.assert_array_equal(values[0], [1, 2])
    assert np.isnan(values[1]).all() and status.tolist() == [0, 5]


def test_temporal_interpolation_and_both_brackets_required():
    low, high = [[2, 1], [5, 4]], [[6, -3], [np.nan, 1]]
    result = temporal_pair(low, high, 0.25)
    np.testing.assert_array_equal(result[0], [3, 0])
    assert np.isnan(result[1]).all()
    assert np.isnan(temporal_pair(low, high, 0)[1]).all()
    with pytest.raises(ValueError):
        temporal_pair(low, high, 1.01)


def test_geographic_containment_no_nearest_face_relocation():
    tri = [[-123, 37], [-122, 37], [-123, 38]]
    np.testing.assert_allclose(barycentric([-122.75, 37.25], tri), [0.5, 0.25, 0.25])
    assert barycentric([-121, 37], tri) is None
    assert barycentric([0, 0], [[0, 0], [1, 1], [2, 2]]) is None


def test_error_shape_identity_is_not_a_correction():
    obs = [[0, 1], [2, 3], [4, 0]]
    pred = [[3, 0], [1, 4], [8, 2]]
    total, bulk, shape = decompose(obs, pred)
    assert total == pytest.approx(bulk + shape, abs=1e-14)
    assert total > bulk > 0 and shape > 0
    with pytest.raises(ValueError):
        decompose([], [])


def test_fixed_positions_have_opposite_symmetric_offsets():
    p = [-122.48, 37.82]
    np.testing.assert_allclose((offset_point(p, 25, 0) + offset_point(p, -25, 0)) / 2, p)
    assert offset_point(p, 0, 25)[1] > p[1]
    assert offset_point(p, 25, 0)[0] > p[0]


@pytest.mark.parametrize(('hour', 'name'), [
    (datetime(2017, 2, 27, 18, tzinfo=UTC), 'nos.sfbofs.fields.n003.20170227.t21z.nc'),
    (datetime(2017, 2, 27, 23, tzinfo=UTC), 'nos.sfbofs.fields.n002.20170228.t03z.nc'),
    (datetime(2017, 2, 28, 3, tzinfo=UTC), 'nos.sfbofs.fields.n006.20170228.t03z.nc'),
])
def test_archive_cycle_formula_and_day_crossing(hour, name):
    assert descriptor(hour)['file'] == name


def test_physical_cell_integrated_at_each_time_before_temporal_interpolation():
    class ManufacturedFields(NativeFields):
        def __init__(self):
            self.vertices = np.array([[0, 1, 2]])
            self.triangles = np.array([[[0, 0], [1, 0], [0, 1]]])
            self.receipts = {0: {'file': 'low'}, 3600: {'file': 'high'}}
            self.dry = False

        def get(self, timestamp):
            assert timestamp in (0, 3600)
            depth = 4 if timestamp == 0 else 6
            return {'h': np.array([depth] * 3), 'zeta': np.zeros((1, 3)),
                    'siglev': np.array([[0.] * 3, [-.5] * 3, [-1.] * 3]),
                    'u': np.array([[[0], [2 if timestamp == 0 else 6]]]), 'v': np.zeros((1, 2, 1)),
                    'wet_cells': np.array([[0 if self.dry and timestamp == 3600 else 1]]), 'wet_nodes': np.ones((1, 3))}

        def locate(self, point):
            return 0, np.array([.5, .25, .25])

    fields = ManufacturedFields()
    value, uniform, _, status, witness = fields.predict(1800, [.25, .25], [[1.5, 2.5], [3.5, 4.5]], True)
    np.testing.assert_allclose(value[0], [.5, 0])
    np.testing.assert_allclose(uniform[0], [2, 0])
    assert np.isnan(value[1]).all() and status.tolist() == [0, 4]
    assert witness['low']['timestamp'] == 0 and witness['high']['timestamp'] == 3600
    fields.dry = True
    value, _, _, status, _ = fields.predict(1800, [.25, .25], [[1.5, 2.5]])
    assert np.isnan(value).all() and status.tolist() == [3]
