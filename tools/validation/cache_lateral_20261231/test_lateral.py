"""Check the source calculations against known water accounts."""
import unittest

import numpy as np

from floods import controls
from lateral import adjustments, cascade


class Tests(unittest.TestCase):
    def test_paired_source(self):
        up = np.arange(1., 97.)
        q = up*.8
        prior = q[:24]+5.
        sources = dict(adjustments(up, q, prior, .1))
        self.assertTrue(np.allclose(sources["aligned"], 5))
        self.assertTrue(np.allclose(sources["balance"], 5))
        for k in ("distributed", "local"):
            self.assertAlmostEqual((q+sources[k])[:24].sum(), prior.sum())
        np.testing.assert_allclose(sources["ratio"], .1*q)
        up[70:] *= 50
        q[70:] *= 100
        changed = dict(adjustments(up, q, prior, .1))
        for k in sources:
            np.testing.assert_array_equal(sources[k][:70], changed[k][:70])

    def test_dry(self):
        both = np.zeros(96)
        readings = np.zeros(24)
        readings[1] = 99
        src = dict(adjustments(both, both, readings, .2))
        np.testing.assert_array_equal(src["aligned"], both)
        np.testing.assert_array_equal(src["ratio"], both)
        with self.assertRaises(ValueError):
            list(adjustments(both, both, readings[:-1], .2))

    def test_host_unchanged(self):
        for m in (1, 4):
            up = np.arange(120*m, dtype=float)
            flow, residual = cascade(up, 18., m)
            earlier = [x[1] for x in controls(up, 18., 18., m) if x[0] == "cascade"][0]
            np.testing.assert_allclose(flow[-72*m:], earlier)
            self.assertLess(abs(residual), 1e-5)


if __name__ == "__main__":
    unittest.main()
