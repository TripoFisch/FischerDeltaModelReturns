"""Synthetic counterexamples and cross-checks for the archived aggregate reports."""

import json
from pathlib import Path
import unittest

import numpy as np

from bands import daily
from change import forecast
from sunlight import distribute

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE / f"{name}.json").read_bytes())


class Checks(unittest.TestCase):
    def setUp(self):
        self.rows = [
            {"from_s": i * 3600, "t": (i + 1) * 3600, "shortwave_wm2": 155.0}
            for i in range(336)
        ]
        self.clock = 300 * np.arange(336 * 12 + 1)
        self.geo = {"lat": 38.0, "long": 121.0, "elev": 0.0}

    def test_energy(self):
        index, shaped, flat, cloud, illuminated, report = distribute(
            self.rows, self.clock, 0, self.geo
        )
        np.testing.assert_array_equal(index, np.arange(1, 336 * 12 + 1))
        np.testing.assert_allclose(shaped.reshape(-1, 12).mean(axis=1), 155.0)
        np.testing.assert_allclose(flat, 155.0)
        self.assertTrue(np.all((0 <= cloud) & (cloud <= 1)))
        self.assertTrue(illuminated.any())
        self.assertGreater(report["night_positive"], 0)
        self.assertLess(report["max_residual_J_m2"], 1.0e-6)

    def test_invalid(self):
        for key, bad in (
            ("shortwave_wm2", -1.0),
            ("shortwave_wm2", float("nan")),
            ("from_s", 0),
            ("t", 3600),
        ):
            rows = self.rows.copy()
            rows[1] = dict(rows[1], **{key: bad})
            with self.assertRaises(AssertionError):
                distribute(rows, self.clock, 0, self.geo)

    def test_day_end(self):
        times = 900 * np.arange(1, 97)
        mask = (times > 6 * 3600) & (times % 3600 != 900)
        y = np.ones((mask.sum(), 2))
        y[-1, 0] = 55.0
        day, hours, quarters, means = daily(times[mask], y)[0]
        self.assertEqual((day, hours, quarters), (1, 18, 54))
        np.testing.assert_allclose(means, [2.0, 1.0])
        self.assertFalse(daily(times[mask][:-1], y[:-1]))

    def test_anchor(self):
        past = {-i * 900: (10.0, 0) for i in range(100)}
        y = 3.0 + np.arange(120) * 0.01
        result = forecast(past, 0, y, np.zeros_like(y))
        self.assertAlmostEqual(result[:100, 3].mean(), 10.0)
        np.testing.assert_allclose(result[:, 4], y)
        self.assertIsNone(forecast({0: (10.0, 0)}, 0, y, y))
        with self.assertRaises(AssertionError):
            forecast({**past, 900: (10.0, 0)}, 0, y, y)

    def test_results(self):
        cloud, solar, native = read("cloud"), read("direct"), read("native")
        for report in (cloud, solar):
            self.assertEqual(len(report["issues"]), 7)
            self.assertLess(report["max_residual"], 1e-7)
            self.assertEqual(report["lead"]["all"]["n"], 50954)
            for n in ("base", "hold"):
                self.assertAlmostEqual(
                    report["common"]["all"]["equal"][n],
                    native["summary"]["all"]["equal"][n],
                )
        self.assertEqual(
            native["summary"]["all"]["n"], read("bands")["paired_quarters"]
        )
        for period in ("all", "week_one", "week_two", "partial_day_14"):
            b, c = read("bands")[period], read("change")[period]
            self.assertEqual(b["days"], c["days"])
            for n in ("hold", "eligible"):
                self.assertAlmostEqual(b["daily_rms_C"][n], c["daily_rms_C"][n])


if __name__ == "__main__":
    unittest.main()
