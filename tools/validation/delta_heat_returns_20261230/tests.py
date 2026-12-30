"""Tests on manufactured flows, observations, release clocks and labels."""

import sqlite3
import unittest

import numpy as np
from bounds import measure, shift
from cohorts import data, release
from direction import pairing
from observations import departure, rating


class Returns(unittest.TestCase):
    def test_clock(self):
        with sqlite3.connect(":memory:") as db:
            db.execute("CREATE TABLE series(id,source,site,parameter,unit)")
            db.execute("CREATE TABLE obs(series_id,t,value,qualifier,fetched_at)")
            db.execute("INSERT INTO series VALUES(1,'cdec','OH4','discharge','m3/s')")
            db.executemany(
                "INSERT INTO obs VALUES(1,?,?,?,9000)",
                [(900, 12.0, None), (1800, -5.0, None), (2700, 13.0, "F"), (2699, 8.0, None)],
            )
            x, r = data(db, "OH4", "discharge", np.arange(1, 4) * 900)
            np.testing.assert_allclose(x, [12.0, -5.0, np.nan])
            self.assertEqual(r, {"n": 2, "late": 2, "rejected": 2})

    def test_released_mass(self):
        q = np.array([5.0, 5.0, -3.0, 1.0, 2.0, 3.0, 0.0, 0.0, 0.0])
        obs = np.array([2.0, np.nan, 4.0])
        x, m, s = release(q, obs, "adjusted")
        np.testing.assert_allclose(x, [0.6, 0.6, 0.6, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0])
        self.assertEqual(m, 3600.0)
        self.assertAlmostEqual(s, 10 / 16)

    def test_cohort_end(self):
        signal, m, _ = release(np.ones(900), np.ones(300), "early")
        self.assertEqual(m, 72 * 3600.0)
        self.assertEqual(signal[863], 1.0)
        self.assertEqual(signal[864], 0.0)

    def test_bracket(self):
        y = measure(np.array([-2.0, 1.0, 3.0]), -np.ones(3), np.ones(3))
        self.assertAlmostEqual(y["optimistic"], np.sqrt(5.0 / 3.0))
        self.assertEqual(y["inside"], 1)
        self.assertEqual(y["opposite"], 0)

    def test_direction_and_bounds(self):
        temps, v, e = shift(
            np.array([10.0, 3.0, 4.0, 8.0]), np.array([3.0, 1.0, 0.0, -1.0]), np.arange(4), 0, -5.0
        )
        np.testing.assert_array_equal(temps, [10.0, 0.0, 4.0, 8.0])
        self.assertEqual(v, 300.0)
        self.assertLess(e, 0.0)

    def test_departure(self):
        x = np.ones(200)
        x[99:] = 2
        self.assertEqual(departure(x, 25.0)["difference"], 1.0)
        x[5:56] = np.nan
        self.assertNotIn("difference", departure(x, 25.0))

    def test_holding(self):
        x = np.arange(50.0) - 10
        r = rating(x, x, None)
        self.assertEqual(r["rmse"], 0.0)
        self.assertIsNone(r["hold"])
        self.assertNotIn("rmse", rating(x[:36], x[:36], None))

    def test_passage(self):
        y = np.ones(60) * 6.0
        q = y.copy()
        q[:6] *= -1
        p = pairing(y, q, np.ones(60) * 0.04, np.ones(60, dtype=bool))
        self.assertEqual(p["opposed"], 6)
        self.assertTrue(p["passes"])
        self.assertAlmostEqual(p["wrong_weight"], 0.1)
        y[:18] = np.nan
        self.assertFalse(pairing(y, q, np.ones(60) * 0.04, np.ones(60, dtype=bool))["passes"])


if __name__ == "__main__":
    unittest.main()
