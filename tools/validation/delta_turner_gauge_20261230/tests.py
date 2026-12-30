"""Manufactured time, support, stage and sensor tests."""

import unittest

import numpy as np
from levels import centered, change
from offset import W, middle, sample, shift, wrap
from rating import compare, fit
from stage_sensitivity import trial
from thermal import matched, parts
from timing import clockcheck, comparison, masks, pattern, velocity


class Turner(unittest.TestCase):
    def test_clock(self):
        t = np.array([8 * 3600, 8 * 3600 + 900])
        rows = [
            {
                "stationId": "TRN",
                "SENSOR_NUM": 20,
                "date": "1970-01-1 0:00",
                "obsDate": "1970-01-1 0:00",
                "units": "CFS",
                "value": 1.0,
            }
        ]
        obs = {("TRN", s): np.full(len(t), np.nan) for s in (1, 20, 21)}
        obs["TRN", 20][0] = 0.028316846592
        self.assertEqual(clockcheck(rows, t, obs)["20"]["missing"], 1)
        with self.assertRaises(AssertionError):
            clockcheck(rows * 2, t, obs)

    def test_exposure(self):
        m = masks(np.array([0.0, 0.01, 0.02, 0.02, 0.015, 0.0]))
        np.testing.assert_array_equal(m["rising"], [0, 0, 1, 0, 0, 0])
        np.testing.assert_array_equal(m["retreat"], [0, 0, 0, 1, 1, 0])
        self.assertEqual(pattern(m["retreat"]), {"total": 2, "runs": 1, "isolated": 0, "max": 2})

    def test_velocity(self):
        flow = np.array([-6.0, 0.0, 8.0, np.nan])
        sim = np.array([7.0, -1.0, -9.0, 10.0])
        k = np.ones(4, dtype=bool)
        self.assertEqual(comparison(sim, flow, k)["opposed"], 2)
        r = velocity(flow, np.array([-0.2, 0.02, 0.4, 1.0]), sim, k)
        self.assertEqual((r["consistent"], r["conflict"], r["corroborates"]), (2, 3, 2))

    def test_datum(self):
        z = np.arange(25, dtype=float)
        z[4] = np.nan
        a, b = centered(z, z + 1000)
        np.testing.assert_allclose(a, b, atol=1.0e-9)
        self.assertTrue(np.isnan(change(z)[8]))
        self.assertEqual(change(z)[9], 4.0)

    def test_means(self):
        e = np.r_[np.full(100, 1.0), np.full(75, 3.0), np.full(25, np.nan), np.full(70, 1.0)]
        y, r = parts(e)
        self.assertEqual(r["n"], 175)
        self.assertEqual(r["all"], 775.0)
        self.assertEqual(r["removed"], 70)
        self.assertEqual(len(matched(y, np.ones_like(y, dtype=bool), np.arange(len(y)) % 2 == 1)), 2)

    def test_wrap(self):
        self.assertAlmostEqual(wrap(745.0 + 17.0), 17.0)
        self.assertAlmostEqual(abs(middle([372.0, -372.0])), 372.5)
        t = np.arange(745) * 60.0
        self.assertAlmostEqual(sample(t, np.cos(W * (t / 60.0 - 45)))["minutes"], 45.0)

    def test_no_rollover(self):
        a = shift(np.arange(10.0), -4)
        self.assertTrue(np.isnan(a[:4]).all())
        np.testing.assert_equal(a[4:], np.arange(6.0))
        self.assertTrue(np.isnan(shift(np.arange(10.0), 4)[-4:]).all())

    def test_rating(self):
        z = np.sin(np.arange(400) / 8.0)
        v = np.cos(np.arange(400) / 4.0)
        q = 2 + v * (100 + 20 * z)
        f = fit([np.array([z, v, q])])
        self.assertAlmostEqual(f["full"][3], 20.0)
        r = compare(np.array([shift(z, 4), v, q]), f)["all"]
        self.assertLess(r["early60"], 1.0e-9)
        self.assertGreater(r["same"], 1.0)

    def test_conditional(self):
        t = np.arange(400)
        a = np.sin(t / 8.0)
        b = np.sin(t / 8.0 - 0.2)
        u = shift(a, 4)
        r = trial(a, b, a, b, u, b, t > 0, -4)
        self.assertAlmostEqual(r["conditional"]["contrast"]["rmse"], 0.0)
        self.assertGreater(r["nominal"]["contrast"]["rmse"], 0.0)
        self.assertEqual(r["nominal"]["contrast"]["n"], r["conditional"]["contrast"]["n"])


if __name__ == "__main__":
    unittest.main()
