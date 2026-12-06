"""Analytic scalar-slab equivalence and original SOC dual reconstruction."""

import numpy as np
from scipy import sparse

from tools.validation.coastal_join_cubic.method import bound_operators
from tools.validation.coastal_join_cubic.numerical_repair.canonical import (
    map_original,
    tangent_numerator,
    transform,
)
from tools.validation.coastal_join_cubic.numerical_repair.working_set import ConeLayout
from tools.validation.coastal_join_cubic.test_method import setup


def slabs(upper, lower, weights):
    upper, lower, weights = (
        np.asarray(value, float)[:, None] for value in (upper, lower, weights)
    )
    rhs = np.stack(
        [(upper - lower) / (2 * weights), (-lower - upper) / (2 * weights)], axis=-1
    ).ravel()
    matrix = sparse.csc_matrix(
        np.stack([np.zeros_like(weights), -1 / weights], axis=-1).reshape(-1, 1)
    )
    return matrix, rhs, weights


def test_different_times_supply_upper_and_lower_without_changing_feasibility():
    matrix, rhs, weights = slabs([2.0, 3.0, 4.0], [-2.0, 1.0, 0.0], [2.0, 3.0, 4.0])
    common = sparse.csc_matrix([[1.0]])
    new_a, new_b, _, mapping = transform(matrix, rhs, [2, 2, 2], common, weights, 0)
    assert mapping["upper_argmin"].tolist() == [0]
    assert mapping["lower_argmin"].tolist() == [1]
    np.testing.assert_allclose(new_b, [2.0, -1.0])
    for x in np.linspace(-3, 5, 101):
        old = ConeLayout([2, 2, 2]).violations(rhs - matrix @ np.array([x]))
        new = new_b - new_a @ np.array([x])
        assert bool(np.all(old <= 0)) == bool(np.all(new >= 0))


def test_mapped_dual_preserves_stationarity_objective_and_complementarity():
    matrix, rhs, weights = slabs([2.0, 3.0, 4.0], [-2.0, 1.0, 0.0], [2.0, 3.0, 4.0])
    new_a, new_b, _, mapping = transform(
        matrix, rhs, [2, 2, 2], sparse.csc_matrix([[1.0]]), weights, 0
    )
    x, multiplier = np.array([1.5]), np.array([0.7, 0.3])
    slack, dual = map_original(matrix, rhs, x, new_b - new_a @ x, multiplier, mapping)
    np.testing.assert_allclose(matrix.T @ dual, new_a.T @ multiplier, atol=1e-15)
    np.testing.assert_allclose(rhs @ dual, new_b @ multiplier, atol=1e-15)
    np.testing.assert_allclose(
        slack @ dual, (new_b - new_a @ x) @ multiplier, atol=1e-15
    )
    np.testing.assert_allclose(slack, rhs - matrix @ x, atol=1e-15)
    assert np.max(ConeLayout([2, 2, 2]).violations(dual)) <= 0
    np.testing.assert_array_equal(dual[-2:], 0.0)


def test_ties_choose_first_and_both_multipliers_sum_into_same_soc():
    matrix, rhs, weights = slabs([0.0, 0.0, 2.0], [0.0, 0.0, -1.0], [1.0, 2.0, 3.0])
    new_a, new_b, _, mapping = transform(
        matrix, rhs, [2, 2, 2], sparse.csc_matrix([[1.0]]), weights, 0
    )
    assert mapping["upper_argmin"].tolist() == [0]
    assert mapping["lower_argmin"].tolist() == [0]
    x, multiplier = np.zeros(1), np.array([0.7, 0.3])
    _, dual = map_original(matrix, rhs, x, new_b - new_a @ x, multiplier, mapping)
    np.testing.assert_allclose(dual[:2], [1.0, -0.4])
    np.testing.assert_array_equal(dual[2:], 0.0)
    np.testing.assert_allclose(matrix.T @ dual, new_a.T @ multiplier, atol=1e-15)


def test_geometry_numerator_identity_with_sloping_depth_and_reversed_cells():
    m, controller, fields = setup()
    numerator = tangent_numerator(controller.inputs)
    h = fields[0]
    hh = np.c_[
        h[m.edges[m.interior, 0]],
        h[m.edges[m.interior]].mean(axis=1),
        h[m.edges[m.interior, 1]],
    ].ravel()
    old, _ = bound_operators(controller.inputs, fields)[2]
    difference = sparse.diags(hh) @ old - numerator
    assert np.max(np.abs(difference.data), initial=0) < 1e-13


def test_changed_topology_or_nonparallel_operator_is_rejected():
    matrix, rhs, weights = slabs([2.0, 3.0, 4.0], [-2.0, 1.0, 0.0], [2.0, 3.0, 4.0])
    import pytest

    with pytest.raises(ValueError, match="order"):
        transform(matrix, rhs, [3, 3], sparse.csc_matrix([[1.0]]), weights, 0)
    with pytest.raises(ValueError, match="identity"):
        transform(matrix, rhs, [2, 2, 2], sparse.csc_matrix([[1.001]]), weights, 0)
