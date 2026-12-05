"""Analytic Cartesian cubic and orientation checks, independent of producer."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
SPEC = importlib.util.spec_from_file_location("contest_cubic", HERE/"cubic_sampler.py")
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)


def polynomial(x, y):
    return 100+2*x+3*y+4*x*x+5*x*y+6*y*y+7*x**3+8*x*x*y+9*x*y*y+10*y**3


@pytest.mark.parametrize("order", [(0, 1, 2), (0, 2, 1)])
def test_cubic_controls_give_exact_cartesian_curl_and_derivative(order):
    xy = np.array([[2., 1.], [5., 2.], [3., 6.]])
    tri, edges = np.array([order]), np.array([[0, 1], [0, 2], [1, 2]])
    oracle = C.CubicPolynomial(xy, tri, edges)
    samples = C.EXPONENTS/3
    x, y = (samples @ xy[tri[0]]).T
    local = np.linalg.solve(C.value_matrix(samples), polynomial(x, y))
    psi = np.empty(oracle.dof_n)
    psi[oracle.dof[0]] = local
    weights = np.array([[.2, .3, .5], [.7, .1, .2]])
    x, y = (weights @ xy[tri[0]]).T
    q, dq = oracle.transport(psi, np.zeros(len(weights), int), weights)
    fx = 2+8*x+5*y+21*x*x+16*x*y+9*y*y
    fy = 3+5*x+12*y+8*x*x+18*x*y+30*y*y
    fxx, fxy, fyy = 8+42*x+16*y, 5+16*x+18*y, 12+18*x+60*y
    expected_dq = np.stack([np.column_stack([fxy, fyy]), np.column_stack([-fxx, -fxy])], axis=1)
    np.testing.assert_allclose(q, np.column_stack([fy, -fx]), rtol=0, atol=2e-11)
    np.testing.assert_allclose(dq, expected_dq, rtol=0, atol=2e-11)
    np.testing.assert_allclose(np.trace(dq, axis1=1, axis2=2), 0, atol=1e-12)


def test_shared_edge_bernstein_controls_preserve_normal_transport():
    xy = np.array([[0., 0.], [2., 0.], [0., 3.], [2., 3.]])
    tri = np.array([[0, 1, 2], [1, 3, 2]])
    edges = np.array([[0, 1], [0, 2], [1, 2], [1, 3], [2, 3]])
    oracle = C.CubicPolynomial(xy, tri, edges)
    psi = np.random.default_rng(17).normal(size=oracle.dof_n)
    s = np.linspace(0, 1, 17)
    left = np.column_stack([np.zeros(len(s)), 1-s, s])
    right = np.column_stack([1-s, np.zeros(len(s)), s])
    ql, _ = oracle.transport(psi, np.zeros(len(s), int), left)
    qr, _ = oracle.transport(psi, np.ones(len(s), int), right)
    normal = np.array([3., 2.])
    np.testing.assert_allclose((ql-qr) @ normal, 0, atol=2e-13)


def test_cubic_rational_point_and_hour_mean_use_actual_depth():
    xy = np.array([[0., 0.], [2., 0.], [0., 3.]])
    tri, edges = np.array([[0, 1, 2]]), np.array([[0, 1], [0, 2], [1, 2]])
    oracle = C.CubicPolynomial(xy, tri, edges)
    # psi=y yields exactly q=(1,0), independent of coefficient layout.
    samples = C.EXPONENTS/3
    psi = np.empty(oracle.dof_n)
    psi[oracle.dof[0]] = np.linalg.solve(C.value_matrix(samples), (samples @ xy)[:, 1])
    t = np.arange(3)*3600.
    bed = np.array([2., 3., 4.])
    sampler = C.CubicSampler(t, xy, tri, edges, bed, np.arange(3.)[:, None]*np.ones((1, 3)),
                            np.zeros((3, 3), complex), np.tile(psi, (3, 1)), np.zeros((2, len(psi))))
    weights, cells = np.array([[.2, .3, .5]]), np.array([0])
    depth0 = float(weights[0] @ bed)
    actual, depth = sampler.at(1800., cells, weights)
    np.testing.assert_allclose(actual, 1/(depth0+.5), atol=1e-14)
    np.testing.assert_allclose(depth, depth0+.5, atol=1e-14)
    # Interpolation of nodal velocity is a different, forbidden operator.
    assert abs(actual[0] - weights[0] @ (1/(bed+.5))) > .001
    expected = np.log((depth0+1)/depth0)
    np.testing.assert_allclose(sampler.mean(0., 3600., cells, weights), expected, atol=1e-14)
