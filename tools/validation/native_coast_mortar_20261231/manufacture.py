"""Small physical and numerical counterexamples, using no saved weather or observations."""

import copy
import unittest
from types import SimpleNamespace

import numpy as np
from edge_profile import exchange
from graph import Frame, moments
from lifting import LAMBDA, bubble, controls, rotate, swirl
from operators import Stranded, pressure
from scipy import sparse
from temporal import bound, halves, product_time


class Geometry(unittest.TestCase):
    def test_covariance_and_two_way_scalar(self):
        # Depth 2+6s, normal speed 2s-1. Product of means is zero,
        # but the positive current is in deeper water.
        f = Frame(
            np.array([6.0]),
            np.array([1.0]),
            np.array([[2.0, 8.0]]),
            np.array([[-1.0, 1.0]]),
            np.zeros((1, 2)),
            np.array([[3.0, 3.0]]),
            np.array([[8.0, 8.0]]),
        )
        z = moments(f, 10.0)
        self.assertAlmostEqual(z.net[0], 6.0, places=10)
        self.assertTrue(np.all(z.q > 0))
        other = copy.deepcopy(f)
        other.salt[:] = 30.0
        other.temp[:] = 9.0
        shared = exchange(f, other, np.array([[-2.0, 8.0, 0.0]]), z.net)
        self.assertAlmostEqual(shared["gross"], float(z.q.sum()))
        self.assertAlmostEqual(shared["salt"], 3 * z.q[0, 0] - 30 * z.q[0, 1])
        self.assertAlmostEqual(shared["temperature"], 8 * z.q[0, 0] - 9 * z.q[0, 1])
        self.assertEqual(shared["two_way"], 1)

    def test_two_roots(self):
        # (s - 1/4)(s - 3/4) has both endpoints positive.
        q = np.array([[0.1875, 0.1875, -0.0625]])
        a = SimpleNamespace(L=np.ones(1), salt=np.ones((1, 2)), temp=np.ones((1, 2)))
        b = SimpleNamespace(salt=np.full((1, 2), 10.0), temp=np.full((1, 2), 3.0))
        result = exchange(a, b, q, np.array([1 / 48]))
        self.assertAlmostEqual(result["gross"], 3 / 48)
        self.assertAlmostEqual(result["salt"], -8 / 48)
        self.assertEqual(result["two_way"], 1)

    def test_curl_normal(self):
        # A non-orthogonal triangle so an accidental Cartesian shortcut fails.
        x = np.array([[1.0, -1.0], [3.0, 2.0], [0.5, 4.0]])
        grad = np.linalg.inv(np.column_stack((x, np.ones(3))))[:2].T
        normal = rotate(np.roll(x, -1, axis=0) - x)
        unit = normal[0] / np.linalg.norm(normal[0])
        local, d = swirl(grad)
        self.assertLess(np.max(abs(np.trace(d, axis1=-2, axis2=-1))), 1e-12)
        profile, slope = bubble(grad[None], unit[None], np.array([0]), np.array([1]))
        self.assertLess(np.max(abs(np.trace(slope, axis1=-2, axis2=-1))), 1e-12)
        np.testing.assert_allclose(profile[0, [0, 3, 1]] @ unit, [1.0, -0.25, 0.0], atol=1e-12)
        for j in range(3):
            points = [j, (j + 1) % 3, j + 3]
            np.testing.assert_allclose(local[points] @ normal[j], 0.0, atol=1e-12)
            if j:
                np.testing.assert_allclose(profile[0, points] @ normal[j], 0.0, atol=1e-12)

    def test_spatial_bernstein(self):
        x = LAMBDA @ np.array([-2.0, 0.75, 4.0])
        h = LAMBDA @ np.array([3.0, 5.0, 4.0])
        c = controls((x * h)[None])[0]
        s = np.array([0.2, 0.45, 0.35])
        w = np.r_[s**2, 2 * s * np.roll(s, -1)]
        self.assertAlmostEqual(c @ w, (s @ x[:3]) * (s @ h[:3]))


class Numerics(unittest.TestCase):
    def test_projection_outlet(self):
        # Two triangles, a shared edge, and a single open reaction.
        g = SimpleNamespace(
            B=sparse.csr_matrix([[1.0, 0.0], [-1.0, 1.0]]),
            owners=np.array([0, 1]),
            open=slice(1, 2),
            count=2,
        )
        np.testing.assert_allclose(
            pressure(g, np.array([2.0, 1.0]), np.array([3.0, -2.0])), [3.0, 1.0]
        )
        with self.assertRaises(Stranded):
            pressure(g, np.array([2.0, 0.0]), np.array([3.0, -2.0]))
        np.testing.assert_allclose(
            pressure(g, np.array([2.0, 0.0]), np.array([3.0, -3.0])), [3.0, 0.0]
        )

    def test_temporal_bound(self):
        # Quadratic arch. Its Bernstein middle control is larger than its peak.
        x = np.array([0.0, 2.0, 0.0])[:, None, None]
        y = np.ones((3, 1))
        self.assertAlmostEqual(bound(x, y, 1.0), 1.0)
        a, b = halves(x)
        self.assertAlmostEqual(a[-1, 0, 0], b[0, 0, 0])
        with self.assertRaises(ValueError):
            bound(x, -y, 1.0)

    def test_time_product(self):
        q = (0.2, -0.4, 1.0)
        h = (5.0, 2.0)
        v = product_time(q, h)
        for t in (0.03, 0.11, 0.67, 0.99):
            s = 1 - t
            self.assertAlmostEqual(
                np.dot(v, [s**3, 3 * s * s * t, 3 * s * t * t, t**3]),
                np.dot(q, [s * s, 2 * s * t, t * t]) * np.dot(h, [s, t]),
            )


if __name__ == "__main__":
    unittest.main()
