"""Manufactured phase, observation and causal feature tests."""

import unittest

import numpy as np
from excursion import crossing, forecasts
from horizon import proposals
from instruments import (
    FT,
    basis,
    direction_loss,
    factors,
    interval,
    phase_limit,
    quantum,
    threshold,
    uniform,
)
from peer_heat import forecast, learned, median_except
from river_heat import gain
from tidal_parts import matrix, pairs, split


class Checks(unittest.TestCase):
    def test_phase(self):
        t = np.arange(745) * 60
        x = np.cos(2 * np.pi * t / (745 * 60))
        v = np.roll(x, 60)
        c = basis(t, x)
        self.assertAlmostEqual(abs(sum(c)), 0.0)
        r = phase_limit(c, v, v)
        self.assertAlmostEqual(r["minimum_minutes"], 60)
        self.assertTrue(r["cannot_match"])
        self.assertFalse(phase_limit(c, v - 1.0, v + 1.0)["cannot_match"])

    def test_signs(self):
        q = np.array([1.0, -1.0])
        v = np.array([-0.03, 0.03])
        self.assertEqual(direction_loss(q, v - 0.04, v + 0.04), 0)
        self.assertEqual(uniform(q, v, 0.04), 1)
        self.assertEqual(threshold(q, v), 0.03)
        self.assertAlmostEqual(quantum(np.arange(6) * 0.01 * FT), 0.01 * FT)
        self.assertEqual(interval(q, np.array([1.0, 2.0]), np.array([4.0, 3.0])), (-2.0, 2.0))

    def test_rating(self):
        v = np.array([-1.0, 1.0])
        z = np.array([1.0, 2.0])
        r = factors(z, v, z, {"speed": [0.0, 100.0], "full": [0.0, 100.0, 0.0, 10.0], "ref": 1.0})
        np.testing.assert_equal(r["nominal_one"][0], [-100.0, 110.0])
        np.testing.assert_equal(r["conditional_double"][0], [-100.0, 120.0])

    def test_tide(self):
        t = np.arange(1300) * 900
        x = matrix(t)
        m = x[:, 5]
        v = np.cos(0.5) * x[:, 5] + np.sin(0.5) * x[:, 6]
        self.assertAlmostEqual(pairs(x, m, v)["M2"]["delay"], 0.5 * 12.4206 * 60 / (2 * np.pi))
        self.assertAlmostEqual(split(x, m)["remaining"], 0.0)
        self.assertGreater(split(x, m)["unique_twice"], 0.95 * np.sum(m**2))

    def test_mixing(self):
        self.assertEqual(gain(1.0, 3600.0), 0.0)
        self.assertAlmostEqual(gain(-1.0, 3600.0), 1 - np.exp(-1.0))
        self.assertEqual(crossing([0.0, -10.0, 1.0], [10.0, 12.0, 14.0]), (11.0, 0.375))
        self.assertIsNone(crossing([0.0, np.nan, 1.0], [10.0, 12.0, 14.0]))

    def test_fallback(self):
        y = np.arange(100.0)
        r, _ = forecasts(y, y, np.ones(100), 1.0e5)
        self.assertEqual(r["tide"], 53.0)
        self.assertEqual(r["trend"], 103.0)
        self.assertNotIn("return", r)

    def test_causal(self):
        self.assertEqual(median_except(np.array([1000.0, 1.0, 2.0, 3.0]), 0), 2.0)
        self.assertTrue(np.isnan(learned(np.ones(16), np.ones(15))))
        self.assertEqual(learned(np.ones(25), np.ones(24) * 2.0), 1.0)
        y = np.random.default_rng(4).normal(size=(196, 7))
        for j in range(2, 7):
            a = forecast(y)[j]
            b = proposals(y[-104:], j)[1]
            for k in ("hold", "daily", "fixed"):
                self.assertEqual(a[k], b[k])
            origins = proposals(y[-104:], j)
            self.assertNotIn("daily", origins[24])
            y[:, 0] += 22.0
            self.assertEqual(origins[6]["five"], proposals(y[-104:], j)[6]["five"])


if __name__ == "__main__":
    unittest.main()
