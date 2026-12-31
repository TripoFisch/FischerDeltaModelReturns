"""Conservation, causality and mesh checks for fictitious channels."""
import unittest

import numpy as np

import waves as w


class Tests(unittest.TestCase):
    def setUp(self):
        self.s = dict(medianQ=10., area=dict(robust=dict(a=5., b=.6)), width=dict(robust=dict(b=.2)))

    def test_continuity(self):
        for k in w.METHODS:
            shape = w.section(self.s, k)
            v = np.array([0., 1., 9.9, 10., 10.1, 100.])
            area = np.array([shape.area(q) for q in v])
            self.assertTrue(np.all(np.diff(area) > 0))
            np.testing.assert_allclose(w.flux(area, w.parameters((shape, shape), len(v))), v)
            self.assertLessEqual(np.max(np.diff(v)/np.diff(area)), shape.speed_bound(100.)+1e-12)

    def test_uniform_and_two_pulses(self):
        for k in w.METHODS:
            p = (w.section(self.s, k), w.section(dict(self.s, medianQ=15.), k))
            x = np.full(100, 4.)
            q, r, change = w.solve(x, 900, p, 15000, 32)
            np.testing.assert_allclose(q, x)
            self.assertLess(abs(r)+abs(change), 1e-5)
            x[10:12] += 100
            x[50:65] += 50
            q, r, change = w.solve(x, 900, p, 15000, 32)
            self.assertTrue(0 <= q.min() <= q.max() <= x.max()+1e-9)
            self.assertLess(abs(r), 1e-5)
            x[50:65] += 100
            ahead, _, _ = w.solve(x, 900, p, 15000, 32)
            np.testing.assert_array_equal(ahead[:50], q[:50])

    def test_constant_speed(self):
        unit = w.Shape(5., 5., 1., 1., 1.)
        q = np.zeros(100)
        q[0] = 0
        q[1:4] = 50.
        for n in (16, 32, 64):
            y, r, _ = w.solve(q, 900, (unit, unit), 10800, n)
            self.assertLess(abs(r), 1e-5)
            self.assertAlmostEqual(np.average(np.arange(len(y)), weights=y), 14., places=5)
            self.assertAlmostEqual(q.sum(), y.sum(), places=6)

    def test_dry(self):
        p = (w.section(self.s, "moving"), w.section(self.s, "shelf"))
        y, _, _ = w.solve(np.zeros(72), 3600, p, 50000., 16)
        self.assertTrue(np.all(y == 0))
        with self.assertRaises(ValueError):
            w.solve(np.array([1., np.nan]), 3600, p, 50000., 16)


if __name__ == "__main__":
    unittest.main()
