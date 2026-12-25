"""Regression tests for conservation, matching and missing-data handling."""

import unittest

import numpy as np
from verify import profile
from vertical import fixed_areas, overlap, transfer


class Vertical(unittest.TestCase):
    def test_wet_and_collapsed_slots(self):
        rng = np.random.default_rng(20261225)
        a = rng.uniform(0, 3000, (800, 3))
        a[::3, 2] = 0
        a[1::7, 0] = 0
        a[2::11, 1] = 0
        s = rng.uniform(0, 33.4, (800, 3))
        b, v = overlap(a, s, np.tile([4200, 1300], (800, 1)))
        np.testing.assert_allclose(b.sum(1), a.sum(1))
        np.testing.assert_allclose((b * v).sum(1), (a * s).sum(1), atol=1e-8)
        self.assertTrue((v >= 0).all() and (v <= 33.4 + 1.0e-7).all())

    def test_new_interface(self):
        b, v = overlap(
            np.array([[2.0, 2.0, 2.0]]),
            np.array([[1.0, 3.0, 6.0]]),
            np.array([[5.0, 1.0]]),
        )
        np.testing.assert_allclose(b, [[1.0, 4.0, 1.0]])
        np.testing.assert_allclose(v, [[1.0, 3.25, 6.0]])
        c = [([-20.0, 0.0, 6.0], [10.0, 10.0, 10.0], [], 2000.0)]
        np.testing.assert_allclose(fixed_areas(c, (5.0, 11.5)), [[150.0, 85.0]])

    def test_mixing_is_local_and_stable(self):
        class Columns:
            area = np.array([[1.0, 2.0, 3.0], [3.0, 2.0, 1.0]])
            salt = np.array([[15.0, 10.0, 7.0], [1.0, 2.0, 3.0]])

            def areas(self):
                return self.area

            def salinities(self):
                return self.salt

            def levels(self):
                return [[1.0, -2.0, -10.0, -15.0]] * 2

            def velocities(self):
                return [[1.0, 0.5, 0.1], [-1.0, -0.5, -0.1], [0.5, 0.2, -0.3]]

            def set_cell(self, i, a, s):
                self.area[i] = a
                self.salt[i] = s

        c = Columns()
        old = (c.area * c.salt).sum(1)
        f = (np.array([0, 0, 1, 1]), np.array([0, 1, 1, 2]), np.array([2, 2]))
        transfer(
            c, None, 900, diffusion=True, convect=True, incident=f, region=slice(0, 1)
        )
        np.testing.assert_allclose(c.salt[0], [old[0] / 6] * 3)
        np.testing.assert_array_equal(c.salt[1], [1.0, 2.0, 3.0])
        np.testing.assert_allclose((c.area * c.salt).sum(1), old)
        transfer(c, None, 900, diffusion=True, incident=f, critical=True, strain=True)
        np.testing.assert_allclose((c.area * c.salt).sum(1), old)


class Gates(unittest.TestCase):
    def test_low_coverage_or_regression_cannot_pass(self):
        def d(n, upper, gradient):
            return {
                k: {"n": n, "observed": 1, "rmse": v}
                for k, v in [("upper", upper), ("gradient", gradient)]
            }

        for n, x, y, expected in [
            (9, 1, 2, True),
            (8, 1, 1, False),
            (10, 2, 1, False),
            (10, 1, 3, False),
        ]:
            a = d(n, 2, 2)
            self.assertEqual(profile(a, d(n, x, y), 10, a)["pass_all"], expected)
        with self.assertRaises(AssertionError):
            profile(d(10, 2, 2), d(9, 1, 1), 10, ["upper", "gradient"])


if __name__ == "__main__":
    unittest.main()
