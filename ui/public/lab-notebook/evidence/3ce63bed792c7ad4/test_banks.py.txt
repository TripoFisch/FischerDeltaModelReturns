"""Analytical controls for connected area and the low-rank storage response."""

import numpy as np
from banks import DT, adjustments
from footprints import curve


def test_integrate_linear_surface_at_crossings():
    # Surface 100 + 80*z should integrate to 100*z + 40*z**2.
    info = {"areas": {str(z): {"300": [100 + 80 * z / 100]} for z in range(0, 201, 5)}}
    level = np.array([0.0, 0.45, 0.917, 1.6, 2.0, 0.017, 0.0])
    wet, volume = curve(info, level, 0, "300")
    np.testing.assert_allclose(wet, 100 + 80 * level)
    np.testing.assert_allclose(volume, 100 * level + 40 * level**2)
    np.testing.assert_allclose(np.diff(volume).sum(), 0.0, atol=1e-10)


def test_shared_junction_update_against_direct_solution():
    C = np.array([5.0, 7.0, 3.0, 4.0])
    op = np.diag(C) + np.eye(4) * 4 - np.ones((4, 4))
    ends = np.array([[1, 0], [1, 1], [0, 1], [0, 0]])
    areas = np.array([[3800.0, 3000.0, 2000.0], [800.0, 2200.0, 3400.0]])
    base = np.array([3000.0, 2200.0])
    delta, correct = adjustments(C, lambda a: np.linalg.solve(op, a), ends, areas, base)
    rhs = np.arange(12.0).reshape(4, 3)
    actual = correct(np.linalg.solve(op, rhs))
    for i in range(3):
        expected = np.linalg.solve(
            op + np.diag(ends @ (areas[:, i] - base) / (2 * DT)), rhs[:, i]
        )
        np.testing.assert_allclose(actual[:, i], expected, atol=1e-12)
    np.testing.assert_array_equal(delta[:, 1], np.zeros(4))
