"""Small deterministic checks of the wind and heat decomposition."""

import unittest

import numpy as np
from exchange import partition
from replay_wind import ChannelWind, fields, interpolate


class CheckWind(unittest.TestCase):
    def test_opposing_air(self):
        speeds = np.array([[3.0, 3.0], [1.0, 5.0]])
        direction = np.array([[90.0, 270.0], [270.0, 270.0]])
        options = fields(speeds, direction, np.array([[0.5, 0.5]]))
        np.testing.assert_allclose(options["V"][:, 0], [0, 3], atol=1e-12)
        np.testing.assert_allclose(options["S"][:, 0], [3, 3])
        np.testing.assert_allclose(options["Q"][:, 0], [3, np.sqrt(13.0)])
        with self.assertRaises(AssertionError):
            fields(speeds, direction, np.array([[0.75, 0.5]]))

    def test_identity_and_taper(self):
        t = np.arange(0, 18001, 300)
        marks = np.array([3600, 14400])
        common = np.full(t.size, 2.0)
        obs = interpolate(t, marks, np.array([[-3.0, 0.0], [2.0, 0.0]]), common)
        np.testing.assert_array_equal(obs[:, 1], common)
        self.assertEqual(obs[0, 0], 2.0)
        self.assertAlmostEqual(obs[6, 0], 0.5)
        self.assertEqual(obs[12, 0], 0.0)
        self.assertEqual(obs[48, 0], 4.0)
        self.assertEqual(obs[-1, 0], 4.0)
        with self.assertRaises(AssertionError):
            interpolate(t, np.array([0, 10800]), np.zeros((2, 2)), common)

    def test_preserve_warmup(self):
        base = np.array([2.0, 4.0, 6.0, 8.0])
        changed = np.array([[4.0, 4.0], [2.0, 1.0], [3.0, 2.0]])
        w = ChannelWind(base, changed, np.array([0, 1, 0]), 1)
        self.assertEqual(w[0], 2.0)
        self.assertEqual(w[1], 4.0)
        np.testing.assert_array_equal(w[2], [2.0, 1.0, 2.0])
        np.testing.assert_array_equal(w[3], [3.0, 2.0, 3.0])

    def test_flux_sign_and_closure(self):
        common = {
            "air": np.array([16.0, 22.0]),
            "cloud": np.array([0.0, 1.0]),
            "pressure": np.array([101000.0, 99990.0]),
            "dew": np.array([12.0, 17.0]),
            "sun": np.array([420.0, 0.0]),
        }
        water = np.array([[22.0, 16.0], [20.0, 13.0]])
        before = np.full_like(water, 2.0)
        after = np.full_like(water, 5.0)
        latent, sensible, gap = partition(common, water, before, after)
        self.assertLess(gap, 1e-10)
        self.assertLess(latent[0, 0], 0.0)
        self.assertLess(sensible[0, 0], 0.0)
        self.assertEqual(sensible[0, 1], 0.0)
        self.assertGreater(sensible[1, 0], 0.0)
        self.assertGreater(latent[1, 1], 0.0)
        latent, sensible, gap = partition(common, water, before, before)
        np.testing.assert_array_equal(latent + sensible, 0.0)


if __name__ == "__main__":
    unittest.main()
