"""Checks of clock boundaries, thermal balance and restrictions on comparisons."""

import unittest

import numpy as np
from changing import departure, memory, parts
from mixture import day_mean, heat_path, hours, shift
from neighbors import project
from review_upstream import comparison, contrast_test


class Tributaries(unittest.TestCase):
    def test_hour_bins(self):
        times = [0, -900, -3600, -4500]
        x = hours(times, [1.0, 3.0, 5.0, 7.0], 0)
        np.testing.assert_array_equal(x[:2], [2.0, 6.0])
        self.assertTrue(np.isnan(x[2:]).all())
        for t in (1, -604800):
            with self.assertRaises(AssertionError):
                hours([t], [1.0], 0)

    def test_missing(self):
        v = np.zeros(168)
        v[:6] = np.nan
        self.assertEqual(day_mean(v, 0), 0.0)
        v[6] = np.nan
        self.assertIsNone(day_mean(v, 0))
        self.assertEqual(shift(v, 24, 2), [None, None])
        self.assertIsNone(departure(v, np.ones(168), 0))

    def test_arrival(self):
        v = np.arange(168, dtype=float)
        self.assertEqual(shift(v, 36, 4), [-24.0, -36.0, -36.0, -36.0])
        self.assertEqual(memory(12, 24), 1.0)
        self.assertEqual(memory(24, 24), 1.0)
        self.assertAlmostEqual(memory(48, 24), np.exp(-1.0))

    def test_heat(self):
        p = np.ones(1344)
        self.assertEqual(heat_path(p, 3.0, 24.0, 30, [96, 192]), [0.0, 0.0])
        p[672:] = 2.0
        x = heat_path(p, 3.0, 24.0, 30, [96, 192])
        self.assertTrue(0 < x[0] < x[1])
        self.assertGreater(x[0], heat_path(p, 6.0, 24.0, 30, [96])[0])

    def test_volume(self):
        v = np.array([0.0] * 12 + [4.0] * 12)
        q = np.array([1.0] * 12 + [3.0] * 12)
        self.assertEqual(departure(v, q, 0), (2.0, 3.0))
        ids = ("a", "b")
        path = {k: {"lag_h": 24, "decay": 0.5} for k in ids}
        r = parts(dict.fromkeys(ids, v), {"a": q, "b": q * 3}, path, 1.0, 24)
        self.assertEqual(r["a"]["contrast"], 1.0)
        self.assertEqual(r["b"]["weight"], 0.75)

    def test_projection(self):
        chart = {"coords": [[0.0, 0.0], [1.0, 0.0]], "chainage_m": [0.0, 100.0]}
        location = {"lon": 0.25, "lat": 0.0}
        self.assertEqual(project(chart, location), (25.0, 0.0))

    def test_screen(self):
        self.assertTrue(contrast_test([-2.0, -1.0, -2.0]))
        self.assertFalse(contrast_test([-2.0, None, -2.0]))
        self.assertFalse(contrast_test([-2.0, 1.0, -2.0]))
        self.assertFalse(contrast_test([0.8, 0.7, 0.6]))
        x = {i: {"a": 1.0, "b": 1.1} for i in range(7)}
        self.assertTrue(comparison(x, "a", "b")["passed"])
        x[6]["b"] = 0.4
        self.assertFalse(comparison(x, "a", "b")["passed"])


if __name__ == "__main__":
    unittest.main()
