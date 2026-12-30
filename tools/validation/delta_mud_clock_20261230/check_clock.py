"""Focused tests for clock alignment, missing readings and the SSE identity."""

from datetime import UTC, datetime
from unittest import TestCase, main

import analyze as a
import numpy as np


class Clock(TestCase):
    def test_histories(self):
        idx = a.repeat_indices(1344)
        self.assertEqual(idx[0], 1)
        self.assertEqual(idx[98], 99)
        self.assertEqual(idx[99], 0)
        self.assertTrue(((idx >= 0) & (idx < 100)).all())
        self.assertEqual(idx[297], 99)
        x = np.arange(100, dtype=float)
        replay = a.optical(np.r_[x, x[idx]])
        self.assertTrue(replay["all"]["win"])
        self.assertEqual(replay["all"]["clock"]["rmse"], 0)

    def test_sparse(self):
        x = np.ones(1444)
        x[95:100] = np.nan
        self.assertFalse(a.optical(x)["eligible"])
        x[95] = 1
        self.assertTrue(a.optical(x)["eligible"])
        x[5:12] = np.nan
        self.assertFalse(a.optical(x)["eligible"])
        x[:100] = 1
        x[100:437] = np.nan
        self.assertFalse(a.optical(x)["eligible"])

    def test_gaps_and_polarity(self):
        q = np.ones(100)
        q[50:] = -1
        sim = -np.roll(q, 4)
        s = a.reversal(sim, q)
        self.assertEqual(s["signed_lag_minutes"], 60)
        q[50] = np.nan
        self.assertEqual(a.turns(q).size, 0)
        q[50] = -1
        q[44] = np.nan
        self.assertEqual(a.reversal(sim, q)["eligible"], 0)
        q[44] = 1
        self.assertEqual(a.investigate(np.roll(q, 8), q)["delayed_or_early"], 1)
        self.assertEqual(a.investigate(np.ones_like(q), q)["absent"], 1)

    def test_unpaired_quarter_and_decomposition(self):
        x = np.tile([1.0, 7.0], 100)
        proxy = x.copy()
        proxy[100:111] = np.nan
        result = a.blocks(x + 2, proxy, np.ones(len(x)))
        self.assertEqual(result["supported"], 1)
        self.assertAlmostEqual(result["all"]["average_fraction"], 1)
        self.assertAlmostEqual(result["all"]["gain_over_flat"], 1 - 4 / 13)
        self.assertEqual(result["all"]["rmse"], 2)
        self.assertIsNone(result["all"]["near_rmse"])

    def test_known_phase(self):
        t = 15 * np.arange(745)
        q = 4 + np.cos(2 * np.pi * t / 745)
        modeled = 31 + 1.5 * np.cos(2 * np.pi * (t - 60) / 745)
        score = a.phase(modeled, q)
        self.assertAlmostEqual(score["delay_minutes"], 60)
        self.assertAlmostEqual(score["model_amplitude"], 1.5)
        q[:200] = np.nan
        self.assertIsNone(a.phase(modeled, q))

    def test_fixed_pst_units_and_missing(self):
        row = {
            "stationId": "TRN",
            "durCode": "E",
            "SENSOR_NUM": 20,
            "date": "2026-9-18 00:00",
            "value": -100,
            "dataFlag": " ",
            "units": " CFS",
        }
        rows = [
            row,
            dict(row, date="2026-9-18 00:15", value=-9999),
            dict(row, date="2026-9-18 00:30", dataFlag="A"),
        ]
        base = int(datetime(2026, 9, 18, 8, tzinfo=UTC).timestamp())
        q, counts = a.screen(
            a.unpack(rows, "TRN", 20), base + 900 * np.arange(3), "m3/s"
        )
        self.assertAlmostEqual(q[0], -2.8316846592)
        self.assertTrue(np.isnan(q[1:]).all())
        self.assertEqual(counts["flag"], 1)
        self.assertEqual(counts["invalid"], 1)


if __name__ == "__main__":
    main()
