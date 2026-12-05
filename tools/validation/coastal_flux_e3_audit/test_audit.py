"""Manufactured checks for the independent audit's alternate algorithms."""

import numpy as np

from tools.validation.coastal_flux_e3_audit.audit import (
    Mesh,
    constrained_groups,
    gaussian_flux,
)


def test_linear_solve_gradient_handles_translated_variable_geometry():
    xy = np.array([[1e6, 2e6], [1e6 + 4, 2e6], [1e6 + 4, 2e6 + 3], [1e6, 2e6 + 3]])
    mesh = Mesh(
        {
            "x": xy[:, 0],
            "y": xy[:, 1],
            "triangles": [[0, 1, 2], [0, 2, 3]],
            "depth_m": [2, 3, 3, 2],
        }
    )
    psi = 3 * (xy[:, 0] - 1e6) - 2 * (xy[:, 1] - 2e6) + 1e9
    np.testing.assert_allclose(
        mesh.gradient(psi), [[3, -2], [3, -2]], rtol=0, atol=1e-12
    )
    q = mesh.added_transport(psi)
    np.testing.assert_allclose(q, [[-2, -3], [-2, -3]], rtol=0, atol=1e-12)
    np.testing.assert_allclose(
        np.sum(mesh.cell_normals * q[:, None], axis=(1, 2)), 0, atol=1e-12
    )


def test_two_point_gauss_integrates_quadratic_product_and_orientation():
    xy = np.array([[0.0, 0.0], [4.0, 0.0]])
    h = np.array([2.0, 5.0])
    u = np.array([[0.0, -1.0], [0.0, -5.0]])
    np.testing.assert_allclose(
        gaussian_flux(xy, np.array([[0, 1]]), [1], h, u), [46.0], rtol=0, atol=1e-12
    )
    np.testing.assert_allclose(
        gaussian_flux(xy, np.array([[0, 1]]), [-1], h, u), [-46.0], rtol=0, atol=1e-12
    )
    np.testing.assert_allclose(
        gaussian_flux(xy, np.array([[1, 0]]), [1], h, u), [-46.0], rtol=0, atol=1e-12
    )


def test_constraint_preserving_variations_keep_isolated_nodes_free():
    groups = constrained_groups(6, np.array([[0, 1], [2, 3], [3, 0]]))
    assert len(set(groups[:4])) == 1
    assert groups[4] != groups[0] and groups[5] != groups[0] and groups[4] != groups[5]
