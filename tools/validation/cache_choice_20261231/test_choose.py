"""Exact-time and no-hindsight checks for historical model selection."""
import unittest

import numpy as np

from choose import OPTIONS, exact, matched, select, trigger


class Tests(unittest.TestCase):
    def test_revision(self):
        old = [100, 2., "Approved", 105]
        revision = [100, 3., "Approved", 108]
        self.assertEqual(exact([[revision, old]], 106, "usgs"), {100:2.})
        self.assertEqual(exact([[old, revision]], 109, "usgs"), {100:3.})
        self.assertEqual(exact([[old, revision], [[100,4.,"Approved",108]]], 109, "usgs"), {})

    def test_previous_only(self):
        def launch(pub, value):
            return dict(issue=pub-1, pub=pub, targets=[1000, 1100, 1200],
                        forecast={k:[value]*3 for k in OPTIONS})
        errors = matched([launch(800, 2.),launch(910, 1.),launch(1150,50.)], 1100,
                         {1000:1., 1100:1., 1200:10.})
        np.testing.assert_array_equal(errors, np.zeros((2,len(OPTIONS))))
        self.assertEqual(select(errors)[0], "issued")
        self.assertEqual(select(np.zeros((6,len(OPTIONS))))[0], "hold")

    def test_signal(self):
        flow = np.zeros(97)
        self.assertEqual(trigger(flow, 1.), (False, False))
        flow[-2] = 10
        self.assertEqual(trigger(flow, 1.), (True, True))
        flow[0] = 10
        self.assertEqual(trigger(flow, 1.), (False, False))


if __name__ == "__main__":
    unittest.main()
