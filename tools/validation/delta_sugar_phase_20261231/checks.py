"""Identity, time-sign, support and near-zero signal safeguards."""
from __future__ import annotations

import unittest

import numpy as np

from tidefit import FREQUENCY, PERIOD_MINUTES, fit, lag, level_score, signed_timing, wrap


class TestTiming(unittest.TestCase):
    def test_earlier_is_negative(self):
        t = np.arange(1, 1345) / 4.
        observed = np.cos(FREQUENCY*t)
        series = dict(observed=observed, sturgeon=2*np.cos(FREQUENCY*(t+1)) + 7 + t/1000,
                      dsm2=observed + 3)
        for mode in ("full", "single", "hourly"):
            result = lag(series, mode=mode)
            self.assertEqual(result["status"], "ok")
            self.assertAlmostEqual(result["estimates"]["sturgeon"]["error_min"], -60.)
            self.assertAlmostEqual(result["estimates"]["sturgeon"]["amplitude"], 2.)
            self.assertAlmostEqual(result["estimates"]["dsm2"]["error_min"], 0.)

    def test_guards(self):
        y = np.ones(1344)
        zero = dict(observed=y, sturgeon=y, dsm2=y)
        self.assertEqual(lag(zero)["status"], "weak amplitude")
        self.assertEqual(lag(zero, common=(np.arange(len(y)) > 530))["status"], "insufficient shared hours")
        with self.assertRaises(ValueError):
            lag(dict(sturgeon=y, observed=y, dsm2=y))
        self.assertEqual(fit(np.arange(25), zero, .1)["status"], "too short")
        self.assertAlmostEqual(wrap(2 * PERIOD_MINUTES + 12), 12)

    def test_common_mask(self):
        t = np.arange(1,1345) / 4.
        def signal(shift, scale):
            y = scale * np.cos(FREQUENCY*t)
            return dict(observed=y, sturgeon=scale*np.cos(FREQUENCY*(t+shift)), dsm2=y)
        data = dict(OLD=signal(.1, 2), ORX=signal(.1, 2), SGA=signal(.05, 2), flow=signal(1., 100))
        data["OLD"]["observed"][0] = np.nan
        data["ORX"]["observed"][50] = np.nan
        point = signed_timing(data, "full")
        self.assertEqual(point["fits"]["flow"]["n"], 1342)
        self.assertTrue(point["comparison"]["sturgeon"]["controls_within_15"])
        self.assertTrue(point["comparison"]["sturgeon"]["flow_leads_local_30"])
        self.assertAlmostEqual(point["comparison"]["sturgeon"]["flow_minus_local_min"], -57)
        self.assertAlmostEqual(point["comparison"]["sturgeon"]["local_minus_main_min"], 3)

    def test_height_reference(self):
        z = level_score(np.arange(100.), np.arange(100.) + .5)
        self.assertEqual(z["rms_ft"], .5)
        self.assertEqual(z["demeaned_ft"], 0.)
        self.assertEqual(z["bias_ft"], .5)
        self.assertTrue(z["qualified"])


if __name__ == "__main__":
    unittest.main()
