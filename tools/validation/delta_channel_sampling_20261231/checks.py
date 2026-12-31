"""Synthetic invariants of the diagnostic sampler, independent of field records."""
import unittest
from types import SimpleNamespace

import numpy as np

from profile_ec import Locations, limited, shape


class Profiles(unittest.TestCase):
    def test_finite_volume_integral(self):
        z, weights = np.polynomial.legendre.leggauss(128)
        x = .5 * (1 + z)
        for p in (0, 1e-8, .01, -1., 5., -40., 800.):
            self.assertAlmostEqual(float(shape(x, p) @ weights / 2), 0., places=10)
            np.testing.assert_allclose(shape(x, p), -shape(1 - x, -p), atol=2e-12)
            for left, c, right in [(1., 2., 3.), (4., 2., 1.7), (20., 1., 1.)]:
                for y in limited(left, c, right, x, p, 5):
                    self.assertAlmostEqual(float(y @ weights / 2), c, places=10)
                    self.assertTrue(y.min() >= min(left, c, right))
                    self.assertTrue(y.max() <= max(left, c, right))

    def test_flat_extremum_and_reversal(self):
        x = np.linspace(0, 1, 9)
        for p in [0., -0.5, 70.]:
            linear, curved = limited(1., 2., 1., x, p, 5.)
            np.testing.assert_array_equal(curved, 2.)
            np.testing.assert_array_equal(linear, 2.)
            linear, curved = limited(1., 2., 3., x, p, 0.)
            np.testing.assert_array_equal(curved, linear)
        np.testing.assert_array_equal(shape(x, 0.), x - .5)

    def test_junction_sign_and_no_inventory_change(self):
        net = SimpleNamespace(first=np.array([0]), last=np.array([2]), length=np.array([300.]),
                              n=np.array([3]), up=np.array([0]), down=np.array([1]),
                              dx=np.array([100.] * 3), dispersion=np.array([50.]))
        block = SimpleNamespace(c=np.array([2., 3., 4.]), cn=np.array([1., 5.]), v=np.array([200.] * 3))
        original = [v.copy() for v in (block.c, block.cn, block.v)]
        locations = Locations(net, [0, 0], [0., 300.])
        for signs in ([1., 1., 1.], [-1., -1., -1.], [-1., 1., 1.]):
            ends = np.repeat(np.array(signs)[:, None, None], 2, axis=2)
            c, _, d, _ = locations.read(block, ends, 900)
            self.assertEqual(d[0] == c[0], min(signs) <= 0)
            self.assertEqual(d[1] == c[1], max(signs) >= 0)
        for new, prior in zip((block.c, block.cn, block.v), original):
            np.testing.assert_array_equal(new, prior)


if __name__ == "__main__":
    unittest.main()
