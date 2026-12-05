"""Analytic quadratics prove the independent point operator before any scores."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

SPEC = importlib.util.spec_from_file_location("contest_sampler", Path(__file__).with_name("sampler.py"))
S = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(S)


def example():
    xy = np.array([[2., 1.], [5., 2.], [3., 6.]])
    tri = np.array([[0, 1, 2]])
    edges = np.array([[0, 1], [0, 2], [1, 2]])
    points = np.vstack([xy, xy[edges].mean(axis=1)])
    x, y = points.T
    psi = 2*x*x+3*x*y-4*y*y+7*x+9*y+1000
    return xy, tri, edges, psi


@pytest.mark.parametrize("order", [(0, 1, 2), (0, 2, 1)])
def test_quadratic_curl_over_sloping_depth_at_actual_points(order):
    xy, tri, edges, psi = example()
    tri = np.array([order])
    bed = 10+xy[:, 0]+.5*xy[:, 1]
    sampler = S.Sampler([0, 3600], xy, tri, edges, bed, np.zeros((2, 3)), np.zeros((2, 3)), np.stack([psi, psi]), np.zeros((1, 6)))
    weights = np.array([[.2, .3, .5], [.7, .1, .2]])
    x, y = (weights @ xy[tri[0]]).T
    value, depth = sampler.at(1800, [0, 0], weights)
    expected = ((3*x-8*y+9)-1j*(4*x+3*y+7))/(10+x+.5*y)
    np.testing.assert_allclose(value, expected, rtol=0, atol=2e-13)
    np.testing.assert_allclose(depth, 10+x+.5*y, rtol=0, atol=1e-13)


def test_midpoint_bubble_and_quadrature_use_actual_rational_field():
    xy, tri, edges, psi = example()
    bed = np.full(3, 20.)
    sampler = S.Sampler([0, 3600], xy, tri, edges, bed, np.zeros((2, 3)), np.zeros((2, 3)), np.zeros((2, 6)), psi[None])
    weights = np.array([[.2, .3, .5]])
    middle = sampler.at(1800, [0], weights)[0]
    np.testing.assert_allclose(sampler.mean(0, 3600, [0], weights), (2/3)*middle, rtol=0, atol=2e-13)
    with pytest.raises(ValueError, match="endpoint"):
        sampler.at(-1, [0], weights)


def test_wrong_edge_layout_is_rejected_before_sampling():
    xy, tri, edges, psi = example()
    with pytest.raises(ValueError, match="layout"):
        S.Sampler([0, 3600], xy, tri, edges[::-1], np.full(3, 20.), np.zeros((2, 3)), np.zeros((2, 3)), np.stack([psi, psi]), np.zeros((1, 6)))


def test_time_average_divides_by_interpolated_depth_before_integration():
    xy, tri, edges, psi = example()
    level = np.array([[0., 0., 0.], [10., 10., 10.]])
    sampler = S.Sampler([0, 3600], xy, tri, edges, np.full(3, 20.), level, np.zeros((2, 3)), np.stack([psi, psi]), np.zeros((1, 6)))
    weights = np.array([[.2, .3, .5]])
    transport = sampler.at(0, [0], weights)[0]*20
    exact = transport*np.log(30/20)/10
    np.testing.assert_allclose(sampler.mean(0, 3600, [0], weights), exact, rtol=0, atol=2e-13)
