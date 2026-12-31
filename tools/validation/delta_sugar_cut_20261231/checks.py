"""Tests for clocks, incomplete coverage, negative flow and direct comparisons."""
from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

import numpy as np

from entrance import FOOT, digest, interpolate
from library import confirm_clock
from quality import drop_plateaus, parse
from versus import collect, summarize


class TestSugarCut(unittest.TestCase):
    def test_signed_discharge(self):
        ends = np.array([[-5, -7], [2, 6], [-4, 4]])
        np.testing.assert_allclose(interpolate(ends, .25), [-5.5, 3, -2])
        with self.assertRaises(ValueError):
            interpolate(ends, 1.1)

    def test_hourly_support(self):
        q = np.arange(120.) - 60
        x = np.r_[np.tile([True, False, False, False], 24), np.zeros(24, bool)]
        data = {20: (np.where(x, q, np.nan), 5, {})}
        forecasts = {"sturgeon": {"flow": (q + 1) * FOOT**3}, "dsm2": {"flow": q + 2}}
        output = summarize(collect("case", "test", data, forecasts, True))
        result = output["test"]["flow"]
        self.assertEqual(result["pairs"], 24)
        self.assertAlmostEqual(result["rms"], 1.)
        self.assertAlmostEqual(result["dsm2"]["reference"], 2.)
        self.assertEqual(result["dsm2"]["wins5"], 1)
        self.assertEqual(summarize(collect("case", "test", data, forecasts, False)), {})
        x[0] = False
        data[20] = np.where(x, q, np.nan), None, {}
        self.assertEqual(collect("case", "test", data, forecasts, True), [])

    def test_csv_clock(self):
        text = ("STATION_ID,DURATION,SENSOR_NUMBER,DATE TIME,OBS DATE,VALUE,DATA_FLAG,UNITS\n"
                "SGA,E,20,20260819 0100,20260819 0100,-42, ,CFS\n"
                "SGA,E,20,20260819 0115,20260819 0115,---, ,CFS\n"
                "SGA,E,20,20260819 0130,20260819 0130,2,Q,CFS\n"
                "SGA,E,20,20260819 0145,20260819 0130,2, ,CFS\n"
                "SGA,E,20,20260819 0200,20260819 0200,3, ,CFS\n"
                "SGA,E,20,20260819 0200,20260819 0200,4, ,CFS\n"
                "SGA,E,20,20261101 0100,20261101 0100,-9, ,CFS\n")
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "sg.csv"
            f.write_text(text)
            values, report = parse(f, dict(sensor=20, format="CSV", sha256=digest(f), records=7))
        self.assertEqual(values, {1787126400: -42.})
        self.assertEqual(report["excluded"], dict(ambiguous=1, flag=1, invalid=1, observation_time=1, duplicate=2))

    def test_quality(self):
        values = np.r_[np.full(48, -4.), np.nan, np.arange(5.)]
        excluded = drop_plateaus(values, np.arange(len(values)))
        self.assertEqual(excluded[0]["samples"], 48)
        self.assertTrue(np.isnan(values[:48]).all())
        x = np.sin(np.arange(200.) / 5)
        self.assertTrue(confirm_clock(x, x + .03)["verified"])
        self.assertFalse(confirm_clock(x, np.roll(x, 4))["verified"])
        self.assertFalse(confirm_clock(x[:80], x[:80])["verified"])


if __name__ == "__main__":
    unittest.main()
