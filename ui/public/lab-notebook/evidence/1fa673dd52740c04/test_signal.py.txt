"""Synthetic tests of a drying reach and transferable flow estimates."""
import unittest

import numpy as np

from issued import FIRST
from prospective import forecast
from signal_test import alternatives, confidence


class Tests(unittest.TestCase):
    def test_direction_and_amplitude(self):
        ramp = np.arange(48.)
        self.assertEqual(confidence(ramp, ramp), (1., 1.))
        self.assertEqual(confidence(ramp, -ramp), (0., 0.))
        self.assertEqual(confidence(ramp, .5*ramp), (0., .5))
        self.assertEqual(confidence(ramp*0., ramp*0.), (0., 0.))

    def test_threshold(self):
        def state(base):
            return dict(last=0, acquired=0, history=[base]*(1-FIRST), publishedHold=base,
                        source="usgs", hours=[0,1,9,18,336], issued=[base]*5)
        spec = dict(upstream="u", downstream="d", metres=61686.)
        row = dict(issue=0, pub=100, points={"u":state(5.), "d":state(0.)})
        row["points"]["d"]["issued"] = [1.]*5
        a = forecast(row, spec, 61686.)
        x, info = alternatives(row, spec, a, 1.)
        self.assertTrue(info["two"]["dry"])
        self.assertEqual(x["two_dry_gate"], [0.]*4)
        self.assertEqual(x["one_dry_bound"], [0.]*4)
        row["points"]["u"]["issued"] = [5.,50.,50.,5.,5.]
        b = forecast(row, spec, 61686.)
        y, _ = alternatives(row, spec, b, 1.)
        self.assertEqual(y["one_dry_gate"][1], 0.)
        self.assertGreater(y["one_dry_gate"][2], 0.)


if __name__ == "__main__":
    unittest.main()
