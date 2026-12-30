"""Synthetic sections with exact vertical geometry and two ends."""

import numpy as np
import pytest
import section_load as t


def test_vertical_endpoints_constant_and_flow_order():
    heights = np.array([5.0, 7.0, 12.0, 24.0])
    predictions = np.array([[1.0, 1.0], [20.0, 40.0], [40.0, 20.0]], float)
    for mode in ("surface", "bed", "uniform"):
        for profile in ("linear", "rouse"):
            for flow in ("log", "wall"):
                weights = t.weights(24.0, heights, mode, profile, flow, 32)
                np.testing.assert_allclose(weights.sum(), 1.0)
                assert weights.min() >= 0
                x = t.project(predictions, weights, profile == "linear")
                np.testing.assert_allclose(x[0], 1.0)
                assert 20 < x[1] < 40 and 20 < x[2] < 40


def test_aligned_terrain_matches_vertical_profile():
    shapes = []
    for mode in ("uniform", "bed", "surface"):
        weights = t.weights(24.0, np.array([24.0, 24.0]), mode, "rouse", "log", 32)
        shapes.append(weights)
    np.testing.assert_allclose(shapes[0], shapes[1], atol=1e-12)
    np.testing.assert_allclose(shapes[0], shapes[2], atol=1e-12)
    with pytest.raises(ValueError):
        t.weights(20.0, np.array([18.0]), "bed", "rouse", "log", 32)


def test_shallow_projection_and_no_endpoint_extrapolation():
    for law, want in (("surface", 8.0), ("bed", 10.0)):
        w = t.weights(24.0, np.array([0.2, 0.8, 1.0]), law, "rouse", "log", 32)
        np.testing.assert_allclose(t.project(np.array([[8.0, 10.0]]), w, False), [want])
        with pytest.raises(ValueError):
            t.project(np.array([[0.0, 10.0]]), w, False)
