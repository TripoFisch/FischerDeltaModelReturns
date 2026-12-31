"""This diagnostic is retrospective and uses exact neighbors only."""
import unittest
from trace_review import changes, ranked, STEP
import numpy as np


class Guard(unittest.TestCase):
    def test_return_and_trend(self):
        base={i*STEP:10. for i in range(-100,2)}
        base[0]=40.
        self.assertEqual(changes(base,0,.1)["status"],"review")
        base[STEP]=43.
        self.assertEqual(changes(base,0,.1)["status"],"ordinary")
        base[0]=10.
        self.assertEqual(changes(base,0,.1)["status"],"ordinary")

    def test_gaps(self):
        self.assertEqual(changes({-STEP:1.,0:50.},0,.1)["status"],"missing_neighbor")
        self.assertEqual(changes({-STEP:1.,0:50.,STEP:1.},0,.1)["status"],"short_history")

    def test_reuse(self):
        worst,info=ranked(np.array([0,0,1]),np.array([4.,4.,5.]))
        self.assertEqual(worst,0)
        self.assertEqual(info["reused"],2)
        self.assertAlmostEqual(info["one_fraction"],32/57)


if __name__=="__main__":
    unittest.main()
