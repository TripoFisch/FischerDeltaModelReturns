import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ladder_ops import barycentric, cell_means, measured_views, view_bounds


def test_order_of_physical_depth_and_sigma_averaging_is_observable():
    edges = np.array([[0, 2, 4], [0, 4, 8]])
    velocity = np.array([[[1, 0], [3, 0]], [[2, 0], [6, 0]]])
    physical, supported = cell_means(edges, velocity, [[1.5, 2.5]])
    sigma, _ = cell_means([[0, 3, 6]], velocity.mean(axis=0)[None, :, :], [[1.5, 2.5]])
    assert supported.all()
    assert physical.mean(axis=1)[0, 0] == 2.
    assert sigma[0, 0, 0] == 1.5


def test_partial_donor_cell_cannot_be_renormalized_to_full_cell():
    values, supported = cell_means([[0, 2, 4], [0, 4, 8]], np.ones((2, 2, 2)), [[3.5, 4.5]])
    assert supported.tolist() == [[False, True]]
    assert np.isnan(values[0, 0]).all()


@pytest.mark.parametrize('bad', (np.nan, np.inf))
def test_nonfinite_depth_interfaces_are_unsupported(bad):
    values, supported = cell_means([[0, bad, 4]], np.ones((1, 2, 2)), [[1, 2]])
    assert not supported.any() and np.isnan(values).all()


def test_measured_part_kernel_is_not_the_full_published_view():
    edges = np.array([[0, 2, 4], [0, 4, 8]])
    velocity = np.array([[[1, 0], [3, 0]], [[2, 0], [6, 0]]])
    result = measured_views(edges, velocity, np.array([[1, 2], [2, 3]]), np.array([[0, 0], [4, 0]]),
                            view_bounds(edges), [.5, .5], np.array([0, 2, 4]), np.array([[9, 0], [9, 0]]))
    np.testing.assert_allclose(result['coverage'], [.375, .5, .25])
    assert result['model'][0, 0] == result['obs'][0, 0] == 2.
    assert result['model'][0, 0] != 3.  # Full donor-column mean is 3 m/s.
    np.testing.assert_allclose(result['native'][:, 0], 9)


def test_blind_surface_and_bed_make_full_view_unsupported():
    edges = np.array([[0, 2, 4]])
    result = measured_views(edges, np.ones((1, 2, 2)), np.array([[1, 2], [2, 3]]), np.ones((2, 2)), view_bounds(edges), [1.])
    assert np.all(result['coverage'] < 1)
    np.testing.assert_allclose(result['model'], 1.)


def test_duplicate_observed_depth_support_is_refused():
    with pytest.raises(AssertionError, match='overlapping'):
        measured_views(np.array([[0, 2, 4]]), np.ones((1, 2, 2)), np.array([[0, 4], [0, 4]]), np.ones((2, 2)),
                       view_bounds([[0, 2, 4]]), [1.])


def test_geographic_containment_does_not_move_failed_points():
    assert barycentric([2, 2], [[0, 0], [1, 0], [0, 1]]) is None
    np.testing.assert_allclose(barycentric([.25, .25], [[0, 0], [1, 0], [0, 1]]), [.5, .25, .25])


def test_common_increment_changes_bulk_not_vertical_structure():
    observed = np.array([[0., 2.], [1., 4.], [3., 1.]])
    model = np.array([[1., 1.], [3., 5.], [6., 2.]])
    increment = np.array([-.3, .7])
    error = model - observed
    changed = model + increment - observed
    np.testing.assert_allclose(changed.mean(axis=0), error.mean(axis=0) + increment)
    np.testing.assert_allclose(changed - changed.mean(axis=0), error - error.mean(axis=0), atol=1e-14)
    np.testing.assert_allclose((model + increment)[-1] - (model + increment)[0], model[-1] - model[0], atol=1e-14)


def test_baseline_production_signed_forcing_and_common_view_increment():
    from invariants import evaluate
    result = evaluate()
    assert result['passed'] and len(result['cases']) == 4
