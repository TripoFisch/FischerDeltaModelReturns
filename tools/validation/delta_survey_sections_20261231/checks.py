"""Check survey selection and normalized physical windows on synthetic terrain."""
import unittest
import numpy as np
from footprint import weights
from sections import locate, cross_section


class Study(unittest.TestCase):
    def test_channel_fraction_and_sign(self):
        line = np.array([[0., 0.], [2., 0.], [100., 0.]])
        pos, normal, distance, length = locate(line, np.array([5., -4.]))
        np.testing.assert_array_equal(pos, [5., 0])
        np.testing.assert_array_equal(normal, [0., 1.])
        self.assertAlmostEqual(distance / length, .05)

    def test_dry_pixel_and_separate_water(self):
        x = np.arange(-5., 6.)
        bed = np.asarray([2., -2., 2., 2., -2., -1., -2., 2., -2., 2., 2.])
        cells = np.arange(len(x))
        row = cross_section(x, bed, cells, 0., 0.)
        self.assertEqual((row["status"], row["pixels"], row["span_m"]), ("accepted", 3, 3.))
        self.assertEqual(cross_section(x, bed, cells // 2, 0., 0.)["status"], "sparse")
        self.assertEqual(cross_section(x, bed, cells, 15., 0.)["status"], "outside span")
        self.assertEqual(cross_section(x, bed, cells, 0., 3.)["status"], "truncated")
        self.assertEqual(cross_section(x, bed, cells, 0., -1.)["status"], "axis dry or missing")
        bed[7] = np.nan
        self.assertEqual(cross_section(x, bed, cells, 0., 0.)["status"], "missing bed or bank")

    def test_never_cross_a_terminal(self):
        for n in [1, 2, 7, 31]:
            for fraction in [0., .25, .98, 1.]:
                for width in [.03, .25, 1.25]:
                    got = weights(n, fraction, width)
                    self.assertTrue((got >= 0).all() and (got <= 1. + 1e-12).all())
                    extent = min(fraction + width / 2., 1.) - max(fraction - width / 2., 0.)
                    self.assertAlmostEqual(sum(got) / n, extent)
                    np.testing.assert_allclose(got, weights(n, 1. - fraction, width)[::-1], atol=1e-12)
        np.testing.assert_allclose(weights(5, .02, .04), [.2, 0., 0., 0., 0.])


if __name__ == "__main__":
    unittest.main()
