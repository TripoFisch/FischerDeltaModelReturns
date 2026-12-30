"""Synthetic flux clocks and event timing with known results."""

import unittest

import numpy as np
from daylight import rate
from daylight_scores import factors
from events import events, strongest


class TestDose(unittest.TestCase):
    def test_rate(self):
        a = np.array([2.0, 4.0, 7.0])
        v = np.array([4.0, 8.0, 0.0])
        for key, q in (("sun", 210.0), ("unit", 1.0), ("day", 65.0)):
            y = rate(key, 210.0, 65.0, a, v)
            self.assertEqual(y[-1], 0.0)
            self.assertAlmostEqual(y @ v, 6.0 * q)
        np.testing.assert_array_equal(rate("clock", 210.0, 65.0, a, v), [1.0, 1.0, 0.0])

    def test_constant_exposure(self):
        x = np.arange(1.0, 8.0)
        rec = {
            "depth_m": 2.0,
            "daily_demand_W_m2": [-5.0] * 7,
            "residual_W_m2": 1.0,
            "weights": {"residual": 1.0},
        }
        signals = {"sun": 100.0 * x, "day": 100.0 * x, "unit": x, "clock": 2.0 * x}
        a, report = factors(rec, signals, np.ones(7) * 100.0)
        self.assertEqual(set(a.values()), {1.0})
        self.assertEqual(report["effective_hours"], report["channel_hours"])
        for change in report["changes"].values():
            np.testing.assert_array_equal(change, np.zeros(7))
        signals["unit"] = x * 0.0
        with self.assertRaises(ValueError):
            factors(rec, signals, np.ones(7) * 100.0)

    def test_event_tie(self):
        self.assertEqual(strongest({7: -1.0, 2: 1.0, 8: 0.0}), 2)
        self.assertIsNone(strongest({7: 0.0, 2: 0.0}))

    def test_shift(self):
        t = np.arange(96 * 13)
        y = np.sin(2.0 * np.pi * t / 96) + 3.0 * (t >= 4 * 96)
        delayed = np.roll(y, 2 * 4)
        e = events(y, {"correct": y, "delay": delayed, "hold": np.ones_like(t)})
        self.assertEqual(e["observed_day"], 5)
        self.assertEqual(e["methods"]["correct"]["best"], 0)
        self.assertEqual(e["methods"]["delay"]["best"], 2)
        self.assertIsNone(e["methods"]["hold"]["best"])
        self.assertEqual(e["methods"]["correct"]["change"], 0.0)

    def test_partial_final_day(self):
        t = np.arange(96 * 12 - 8)
        y = np.where(t >= 11 * 96, 12.0, np.where(t >= 7 * 96, 3.0, 0.0))
        predicted = y.copy()
        y[40] = np.nan
        e = events(y, {"correct": predicted, "hold": np.zeros_like(t)})
        self.assertEqual(e["observed_day"], 8)
        self.assertEqual(e["daily_pairs"], len(t) - 97)

    def test_flat_and_symmetric_filters(self):
        from spread import blur

        a = np.ones(1341)
        np.testing.assert_allclose(blur(a, 130.0), a)
        a[:] = 0.0
        a[670] = 1.0
        y = blur(a, 30.0)
        np.testing.assert_allclose(y, y[::-1])
        self.assertEqual(np.argmax(y), 670)
        with self.assertRaises(ValueError):
            blur(a, 0.0)

    def test_dose_separation(self):
        x = np.arange(1.0, 8.0)
        rec = {
            "depth_m": 2.0,
            "daily_demand_W_m2": [0.0] * 7,
            "residual_W_m2": 0.0,
            "weights": {"residual": 0.5},
        }
        signals = {"sun": 130.0 * x, "day": 100.0 * x, "unit": x, "clock": 4.0 * x}
        _, report = factors(rec, signals, np.ones(7) * 80.0)
        for key, y in (("phase", 30.0), ("cumulative", 50.0), ("section", 15.0)):
            np.testing.assert_allclose(report["changes"][key], y)


if __name__ == "__main__":
    unittest.main()
