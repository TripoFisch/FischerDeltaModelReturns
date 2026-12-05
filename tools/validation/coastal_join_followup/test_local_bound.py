import numpy as np
import pytest

from tools.validation.coastal_join_followup.local_bound import constraint_family, gradients, local_minimum, minimax_quadratics, velocity_gradients

XY = np.array([[0., 0.], [1., 0.], [0., 1.]])


def constraints(q):
    entries = []
    for a, b in ((0, 1), (0, 2)):
        difference = XY[b]-XY[a]
        normal = np.array([difference[1], -difference[0]])
        values = q[[a, b]]@normal
        entries.append((a, b, normal, values.mean(), (values[1]-values[0])/6))
    return entries


def test_affine_reconstruction_and_divergence():
    q = np.array([[1., 2.], [4., 7.], [8., -1.]])
    particular, null, info = constraint_family(XY, constraints(q))
    assert info['nullity'] == 1
    assert np.trace(q.T@gradients(XY)) == 0
    projection = np.sum((q-particular)*null[0])
    np.testing.assert_allclose(particular+projection*null[0], q, atol=1e-12)


def test_minimax_intersection_and_stationary_point():
    t, record = minimax_quadratics(np.array([[-2.], [2.]]), np.ones((2, 1)))
    assert t == pytest.approx(0)
    assert record['maximum_gradient'] == pytest.approx(2)
    t, record = minimax_quadratics(np.array([[-3.]]), np.ones((1, 1)))
    assert t == pytest.approx(3)
    assert record['maximum_gradient'] == pytest.approx(0)


def test_constant_depth_rotation_has_exact_positive_lower_bound():
    q = np.array([[0., 0.], [0., 2.], [-2., 0.]])
    optimal, info = local_minimum(XY, np.ones(3), np.zeros((3, 2)), constraints(q))
    assert info['maximum_gradient'] == pytest.approx(np.sqrt(8))
    np.testing.assert_allclose(optimal, q, atol=1e-12)


def test_depth_tangent_constant_velocity_needs_no_gradient():
    depth = np.array([2., 3., 2.])
    q = depth[:, None]*np.array([0., 1.])
    optimal, info = local_minimum(XY, depth, np.zeros((3, 2)), constraints(q))
    assert info['maximum_gradient'] < 1e-12
    np.testing.assert_allclose(velocity_gradients(XY, depth, np.zeros((3, 2)), optimal), 0, atol=1e-12)


def test_incompatible_boundary_forcing_is_rejected():
    q = np.array([[0., 0.], [1., 0.], [0., 1.]])
    all_edges = constraints(q)
    a, b = 1, 2
    normal = np.array([1., 1.])
    values = q[[a, b]]@normal
    all_edges.append((a, b, normal, values.mean(), (values[1]-values[0])/6))
    with pytest.raises(ValueError, match='Incompatible'):
        constraint_family(XY, all_edges)


def test_retained_quadratic_streamfunction_recovers_affine_transport():
    from types import SimpleNamespace
    from tools.validation.coastal_join_followup.probe import recover_transport
    model = SimpleNamespace(n=3, xy=XY, tri=np.array([[0, 1, 2]]), edges=np.array([[0, 1], [0, 2], [1, 2]]))
    psi = np.array([0., -1., -1., -.25, -.25, -.5])
    q = recover_transport(model, psi)
    np.testing.assert_allclose(q[0], [[0., 0.], [0., 2.], [-2., 0.]], atol=1e-12)
