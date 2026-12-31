"""Check causality, constant flow and strict vintage selection on made-up data."""
import copy
import unittest

import numpy as np

from issued import FIRST, HOUR, strict
from prospective import HOURS, STEPS, forecast, route


class Tests(unittest.TestCase):
    def test_vintage_and_gaps(self):
        zero = 1000000
        rows = [[zero+t*HOUR, 2., "Approved", zero] for t in range(FIRST-2, 1)]
        rows.append([zero, 200., "Approved", zero+1])
        rows.append([zero+1, 500., "Approved", zero])
        data, why = strict(zero, "usgs", [rows])
        self.assertIsNone(why)
        self.assertEqual(data["history"][-1], 2.)
        # A same-time conflict has to fall back to the preceding admissible value.
        rows.append([zero, 50., "Approved", zero])
        data, why = strict(zero, "usgs", [rows])
        self.assertEqual(data["last"], zero-HOUR)
        self.assertEqual(strict(zero, "usgs", [rows[:4]+rows[9:]])[1], "historyGap")

    def test_step_and_closure(self):
        for k in STEPS:
            wave = np.arange(len(HOURS))*1.
            a, r = route(wave, 1., k)
            self.assertLess(abs(r), 1e-5)
            wave[HOURS > 0] *= 100
            ahead, _ = route(wave, 1., k)
            np.testing.assert_array_equal(ahead[HOURS <= 9], a[HOURS <= 9])
            steady, _ = route(np.full_like(wave, 5.), 3., k)
            np.testing.assert_allclose(steady, 5.)

    def test_handover_after_wave(self):
        record = dict(last=0, acquired=0, history=[10.]*(1-FIRST), publishedHold=55.,
                      source="usgs", hours=[0,1,9,18,336], issued=[40.]*5)
        spec = dict(upstream="u", downstream="d", metres=61686.)
        row = dict(issue=0, pub=100, points={"u":copy.deepcopy(record), "d":copy.deepcopy(record)})
        initial = forecast(row, spec, 61686.)["forecast"]
        self.assertEqual(initial["hold"][0], 10.)
        self.assertEqual(initial["publishedHold"][0], 55.)
        self.assertAlmostEqual(initial["two_handover"][1], 10.)
        self.assertAlmostEqual(initial["two_handover"][-1], 40.)
        row["points"]["u"]["issued"][-1] = 2000.
        later = forecast(row, spec, 61686.)["forecast"]
        np.testing.assert_array_equal(initial["two_still"], later["two_still"])
        np.testing.assert_array_equal(initial["two_handover"], later["two_handover"])
        row["points"]["u"]["acquired"] = 1
        with self.assertRaises(ValueError):
            forecast(row, spec, 61686.)


if __name__ == "__main__":
    unittest.main()
