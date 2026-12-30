"""Small deterministic checks for timing, cancellation and source isolation."""

import unittest
from types import SimpleNamespace

import numpy as np
from attribution import daily
from freeport import forecast_delta
from pulse import inject, pulse
from report import kernel, response


class Pulses(unittest.TestCase):
    def test_issue(self):
        clock = np.arange(-300, 86401 + 300, 300)
        z = pulse(clock, 0)
        self.assertEqual(z.sum(), 288)
        self.assertEqual(np.flatnonzero(z)[[0, -1]].tolist(), [2, 289])
        shared = np.full_like(clock, 18.0)
        src = SimpleNamespace(conc={"sac": shared, "other": shared})
        inject(src, z, 0, clock)
        np.testing.assert_array_equal(src.conc["other"], 18.0)
        np.testing.assert_array_equal(src.conc["sac"], 18.0 + z)
        with self.assertRaises(AssertionError):
            inject(src, np.ones(len(z)), 0, clock)

    def test_timing(self):
        self.assertIsNone(response(np.array([0.0, 0.01]))["first"])
        times = response(np.array([0.0, 0.02, 0.04, 0.04, 0.0]))
        self.assertEqual(times["first"], 0.5)
        self.assertEqual(times["peak_hour"], 0.75)
        self.assertEqual(times["mid"], 0.75)

    def test_move(self):
        wave = np.zeros((200, 6))
        wave[:100] = 0.5
        np.testing.assert_array_equal(kernel(wave, [1.0, 0.0, 0.0]), wave)
        y = kernel(wave, [1.0, -1.0, 0.0])
        np.testing.assert_array_equal(y[:96], 0.5)
        np.testing.assert_array_equal(y[96:100], 0.0)
        np.testing.assert_array_equal(y[100:196], -0.5)
        np.testing.assert_array_equal(y[196:], 0.0)

    def test_positive_volume_and_missing(self):
        # 48 measured quarters, exactly 80% of volume on the first day.
        # Increasing volume in missing quarters invalidates the second day.
        v = np.array([4.0] * 48 + [1.0] * 48 + [4.0] * 48 + [1.1] * 48 + [4.0] * 47)
        y = np.array(([19.0] * 48 + [np.nan] * 48) * 2 + [19.0] * 47)
        rows = daily(v, y, np.full_like(v, 18.0))
        self.assertEqual(rows[0]["share"], 0.8)
        self.assertEqual(rows[0]["delta"], 1.0)
        self.assertIsNone(rows[1]["delta"])
        self.assertIsNone(rows[2]["delta"])

    def test_no_inflow(self):
        v = np.zeros(96)
        self.assertEqual(daily(v, v, v), [{"receiving": 0, "share": 0.0, "delta": None}])

    def test_guard(self):
        power = np.array([1.0, 3.0, 5.0])
        for d in forecast_delta({}, power, 1.0, False).values():
            np.testing.assert_array_equal(d, 0.0)
        args = {"slope_C_day": 0.2, "mean_W_m2": 3.0}
        d = forecast_delta(args, power, 1.0, True)
        np.testing.assert_array_equal(d["river"], d["trend"] + d["weather"])
        self.assertEqual(d["river"][1], 0.2)
        self.assertGreater(d["weather"][2], 0.0)
        np.testing.assert_allclose(d["weather"], 2 * forecast_delta(args, power, 2.0, True)["weather"])


if __name__ == "__main__":
    unittest.main()
