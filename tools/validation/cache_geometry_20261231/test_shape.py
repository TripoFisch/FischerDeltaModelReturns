"""Synthetic checks for the channel shape analysis."""
import unittest

import numpy as np

from shape import fit, relation, visit


class Tests(unittest.TestCase):
    def test_area_relation(self):
        q = np.geomspace(1., 500., 31)
        y = 4*q**.55
        y[3] *= 100
        r = fit(q, y)
        self.assertAlmostEqual(r["a"], 4.)
        self.assertAlmostEqual(r["b"], .55)
        site = dict(area=dict(robust=r), medianQ=q[15])
        for model in ("fit", "manning", "mean"):
            a, b = relation(site, model)
            self.assertAlmostEqual(a*q[15]**b, y[15])

    def test_units(self):
        p = dict(channel_flow=6., channel_area=3., channel_width=2., channel_velocity=2.,
                 channel_flow_unit="ft^3/s", channel_area_unit="ft^2", channel_width_unit="ft",
                 channel_velocity_unit="ft/s")
        self.assertAlmostEqual(visit(p)["area"], .3048**2*3)
        self.assertEqual(visit(dict(p, channel_flow=5)), "inconsistent")
        self.assertEqual(visit(dict(p, channel_width=None)), "missing")
        self.assertEqual(visit(dict(p, channel_velocity=0)), "nonpositive")
        with self.assertRaises(ValueError):
            visit(dict(p, channel_flow_unit="m^3/s"))


if __name__ == "__main__":
    unittest.main()
