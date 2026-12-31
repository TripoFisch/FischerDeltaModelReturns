"""Synthetic steady, reversal and closure controls on a Y with four interior nodes."""
import unittest
import numpy as np
from layers import OPTIONS, SPLIT, advance, resistance
from shear import coefficients


def branch():
    return dict(start=np.array([0, 1, 2, 3, 6, 4, 5]), end=np.array([1, 2, 3, 4, 4, 5, 7]),
                codes=np.array(SPLIT+(381,)), boundary=np.array([1, 0, 0, 0, 0, 0, 1, 1], bool),
                length=np.arange(1., 8.)*250., width=np.full(7, 40.), area=np.full(7, 200.),
                perimeter=np.full(7, 50.), n=np.full(7, .025),
                abs_flow=np.array([30., 30., 30., 30., 35., 65., 65.]))


class Tests(unittest.TestCase):
    def test_normalization(self):
        net = branch()
        m, r, _, _ = coefficients(net)
        for mode in OPTIONS:
            d = resistance(net, np.arange(6), mode)
            steady = np.linalg.inv(d) @ np.full(2, .05)
            np.testing.assert_allclose(steady.sum(axis=1) * r[:6], .05, atol=1.e-12)
            force = d @ steady[:, :, None]
            np.testing.assert_allclose(force, .05, atol=1.e-12)
            self.assertGreater(np.min(m), 0.)

    def test_settling(self):
        net = branch()
        q = np.tile(net["abs_flow"], (361, 1))
        for mode in OPTIONS:
            changes, _ = advance(net, q, np.arange(7), mode)
            self.assertLess(abs(changes[-1]).max(), 1.e-8)

    def test_pulse(self):
        net = branch()
        q = np.sin(np.arange(145)[:, None] / 18.)*net["abs_flow"]
        for mode in OPTIONS:
            changes, check = advance(net, q, np.arange(7), mode)
            self.assertLess(max(check["node"], check["internal"]), 1.e-8)
            for name in ("ebb", "flood"):
                self.assertGreater(check["elk"][name]["steps"], 0)
            if mode == "identity":
                self.assertLess(abs(changes).max(), 1.e-9)
            else:
                self.assertGreater(abs(changes).max(), 1.e-6)


if __name__ == "__main__":
    unittest.main()
