"""Synthetic regression tests for clock, exposure, support and heat accounting."""

import unittest

import numpy as np
from dropout import removed
from margin import bank
from shadow import Clock, pool


class ResearchChecks(unittest.TestCase):
    def setUp(self):
        self.t = 3600 * np.arange(1, 337)
        self.p = 18.0 + np.outer(self.t / 86400, np.arange(6) / 10.0)
        self.avail = [True] * 6
        self.now = Clock(0, -10, -8, 0)
        self.clocks = [self.now] * 6

    def test_missing_and_late_receipts(self):
        for receipt in (1, None):
            c = [Clock(0, -10, -8, receipt)] * 6
            original, flags = pool(c, self.t, self.p, self.avail)
            np.testing.assert_array_equal(self.p, original)
            self.assertFalse(flags.any())
            projected, flags = pool(c, self.t, self.p, self.avail, retrospective=True)
            self.assertTrue(flags.all())
            self.assertTrue(np.any(projected[-1] != self.p[-1]))

    def test_invalid_clocks(self):
        for bad in (
            Clock(0, -10, 1, 1),
            Clock(0, 1, -8, None),
            Clock(0, -10, -8, -9),
            Clock(0, -10, float("nan"), -9),
            Clock(0, -10, -8, float("inf")),
        ):
            with self.assertRaises(ValueError):
                pool([bad] * 6, self.t, self.p, self.avail, retrospective=True)
        for t in (
            self.t + 3600,
            self.t[:-320],
            self.t[::-1],
            self.t.astype(float),
            np.arange(1, 338) * 3600,
        ):
            with self.assertRaises(ValueError):
                pool(self.clocks, t, np.ones((len(t), 6)), self.avail)

    def test_forecast_only(self):
        out, flags = pool(self.clocks, self.t, self.p, self.avail)
        self.assertTrue(flags.all())
        np.testing.assert_array_equal(self.p[:24], out[:24])
        np.testing.assert_allclose(self.p.mean(axis=1), out.mean(axis=1))
        self.assertLess(np.ptp(out[-1]), np.ptp(self.p[-1]))
        # A single invalid forecast disqualifies that channel for the entire panel.
        broken = self.p.copy()
        broken[-1, 0] = np.nan
        broken[:, 1:3] = np.nan
        out, flags = pool(self.clocks, self.t, broken, self.avail)
        np.testing.assert_array_equal(broken, out)
        self.assertEqual(int(flags.sum()), 3)

    def test_hidden_station(self):
        peers = np.arange(1, 6)

        def omit(values):
            return removed(
                self.p[:, 0],
                peers,
                (3,),
                values,
                np.ones((len(self.t), 5)),
                np.ones(len(self.t)) * 0.5,
                0,
            )

        def unavailable(values):
            flags = self.avail.copy()
            flags[3] = False
            return pool(self.clocks, self.t, values, flags)[0][:, [0, 1, 2, 4, 5]]

        fake = self.p.copy()
        fake[:, 3] += 10000.0
        np.testing.assert_array_equal(omit(self.p), omit(fake))
        np.testing.assert_array_equal(unavailable(self.p), unavailable(fake))

    def test_flood_and_ebb_heat(self):
        source = np.array([18.0, 19.0, 18.0, 17.0])
        weather = np.array([[15.0, 12.0, 2.0, 100.0, 0.3]] * 4)
        depth = np.array([4.0, 5.0, 4.0, 3.0, 4.0])
        _, temp, ledger = bank(source, 18.0, depth, weather)
        self.assertTrue(np.isfinite(temp).all())
        self.assertEqual(ledger["fill_m"], 1.0)
        self.assertEqual(ledger["drain_m"], 1.0)
        self.assertLess(ledger["heat_error"], 1.0e-12)
        self.assertLess(ledger["worst_step_C_m"], 1.0e-12)
        depth[-1] = 0.0
        with self.assertRaises(ValueError):
            bank(source, 18.0, depth, weather)


if __name__ == "__main__":
    unittest.main()
