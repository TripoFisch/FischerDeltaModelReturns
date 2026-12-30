"""Mechanics, limiting cases, profile support and decision checks."""

from unittest import TestCase, main

import numpy as np
from forms import section
from grade import improved
from mud import change, deposits, partitions
from stage import integral, strips


class Tests(TestCase):
    def setUp(self):
        self.f = np.array([[0.6, 0.4], [0.4, 0.6]])
        self.r = np.array([[0.5, 0.25], [1.75, 1.5]])

    def test_profile(self):
        a = section(np.array([1.0, 5.0] * 7), 2.0)
        self.assertTrue(a["active"])
        np.testing.assert_allclose(a["area"], [0.5, 0.5])
        np.testing.assert_allclose(a["relative_depth"], [1 / 3, 5 / 3])
        self.assertFalse(section(np.array([1.0, 5.0] * 4), 2.0)["active"])
        self.assertFalse(section(np.arange(1.0, 12.0), 20.0)["active"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            partitions(self.f, self.r * 1.1)
        with self.assertRaises(ValueError):
            partitions(self.f, -self.r)
        with self.assertRaises(ValueError):
            integral([0, 1, 2], [0, 4, 3], 1.5)

    def test_equal_surfaces(self):
        unit = np.ones_like(self.r)
        v, q, t = partitions(self.f, unit)
        np.testing.assert_allclose(v, self.f)
        np.testing.assert_allclose(q, self.f)
        np.testing.assert_allclose(t, 1.0)
        mass = np.array([100.0, 200.0])
        rate = np.array([0.2, 0.1])
        a = deposits("split", self.f, unit, v, mass, rate)
        b = deposits("settle", self.f, unit, v, mass, rate)
        np.testing.assert_allclose(a, b)

    def test_unequal_flow(self):
        v, q, t = partitions(self.f, self.r)
        cells = np.array([2.0, 8.0])
        self.assertTrue((q[0] < v[0]).all())
        for direction in (-1.0, 0.0, 1.0):
            flow = direction * cells
            np.testing.assert_allclose((q * flow).sum(axis=0), flow)
            np.testing.assert_allclose(
                (q * flow / v) ** 2 * self.r ** (-1 / 3), t * flow**2
            )

    def test_finite_beds(self):
        available = np.array([[9.0, 7.0], [1.0, 3.0]])
        potential = np.array([[0.0, 1.0], [11.0, 6.0]])
        settle = np.ones_like(potential)
        s, stock = change("split", available, potential, settle, self.f)
        np.testing.assert_allclose(s, [[0, 1], [1, 3]])
        np.testing.assert_allclose(stock + s, available + settle)
        s, stock = change("shared", available, potential, settle, self.f)
        np.testing.assert_allclose(s.sum(axis=0), [10.0, 7.0])
        np.testing.assert_allclose((s + stock).sum(axis=0), [12.0, 12.0])
        z, _ = change("split", 0 * available, potential, settle, self.f)
        self.assertEqual(z.sum(), 0.0)

    def test_depth_settling(self):
        mass = np.array([1.0, 4.0])
        v, _, _ = partitions(self.f, self.r)
        settled = deposits("settle", self.f, self.r, v, mass, np.full(2, 1.0e3))
        np.testing.assert_allclose(settled, v * mass)
        small = deposits("settle", self.f, self.r, v, mass, np.full(2, 1.0e-7))
        np.testing.assert_allclose(small, self.f * mass * 1.0e-7, rtol=1.0e-6)

    def test_moving_width(self):
        z = [-3.0, 0.0, 1.0]
        w = [0.0, 6.0, 8.0]
        levels = np.array([0.0, 0.5, 1.0])
        area = integral(z, w, levels)
        np.testing.assert_allclose(area, [9.0, 12.25, 16.0])
        width, part = strips(z, w, levels, -1.0)
        np.testing.assert_allclose(width.sum(axis=0), [6.0, 7.0, 8.0])
        np.testing.assert_allclose(part.sum(axis=0), area)
        np.testing.assert_allclose(part[1], [8.0, 10.0, 12.0])
        with self.assertRaises(ValueError):
            strips(z, w, levels, 0.0)

    def test_marginals(self):
        from grade import contributions

        gains = contributions(
            {"original": 100.0, "only_121": 60.0, "only_264": 80.0, "split": 55.0}
        )
        self.assertEqual(gains["121"], 32.5)
        self.assertEqual(gains["264"], 12.5)
        self.assertEqual(gains["joint_decrease"], 45.0)
        self.assertEqual(gains["overlap"], 15.0)

    def test_decision(self):
        def score(a, b, c):
            return {
                "error": {"all": {"mae": a, "rmse": b}},
                "blocks": {"all": {"fast_sse": c}},
            }

        ref = score(2, 3, 4)
        self.assertTrue(improved(score(1.99, 2.9, 3.99), ref))
        self.assertFalse(improved(score(2, 2, 3.9), ref))
        self.assertFalse(improved(score(1, 2, 4), ref))


if __name__ == "__main__":
    main()
