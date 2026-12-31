"""Unsteady and steady synthetic flows exercise inverse pressure and bank changes."""
import unittest
import numpy as np
from impedance import advance, OPTIONS, SITES


def sample():
    net = dict(length=np.array([300., 400., 900.]), width=np.array([25., 35., 42.]),
               area=np.array([110., 160., 135.]), perimeter=np.array([32., 51., 46.]),
               n=np.full(3, .025), abs_flow=np.array([65., 35., 30.]), start=np.array([0, 1, 1]),
               end=np.array([1, 2, 3]), boundary=np.array([True, False, True, True]))
    r = dict(coverage=1., width=35., area=[.2, .3, .5], conveyance=[.1, .2, .7])
    reach = dict(transects=[r]*20, k_m_inv=[.004]*10 + [-.004]*10)
    survey = {k: dict(reach=reach) for k in SITES}
    return net, survey


class BranchTests(unittest.TestCase):
    def test_steady(self):
        net, survey = sample()
        pick = np.arange(3)
        q = np.tile(net["abs_flow"], (97, 1))
        for mode in OPTIONS:
            correction, check = advance(net, q, pick, pick, survey, mode)
            self.assertLess(abs(correction).max(), 1.e-9)

    def test_reversal(self):
        net, survey = sample()
        pick = np.arange(3)
        q = np.sin(np.arange(97)[:, None] / 12.) * net["abs_flow"]
        corrected = []
        for mode in OPTIONS:
            result, check = advance(net, q, pick, pick, survey, mode)
            inverse, _ = advance(net, -q, pick, pick, survey, mode)
            np.testing.assert_allclose(result, -inverse, atol=1.e-10)
            self.assertGreater(check["friction_GJ"], 0.)
            corrected.append(result)
        self.assertLess(abs(corrected[0]).max(), 1.e-9)
        self.assertGreater(abs(corrected[1]).max(), 1.e-6)
        self.assertGreater(abs(corrected[2] - corrected[3]).max(), 1.e-6)


if __name__ == "__main__":
    unittest.main()
