import unittest
import numpy as np
from score import levels, wave_cycle


class ScorerTests(unittest.TestCase):
    def test_rectangular_levels_preserve_total_and_layer_identity(self):
        volume = np.array([[[500. * 125. * 12, 500. * 125. * 28],
                            [500. * 250. * 17, 500. * 250. * 23]]])
        np.testing.assert_array_equal(levels(volume, [125, 250]), [[[0, -12, -40], [0, -17, -40]]])

    def test_constant_step_wave_map_does_not_create_growth(self):
        result = wave_cycle(np.full(14, 2.))
        for mode in result["all_modes"]:
            self.assertLess(abs(mode["spectral_radius"] - 1.), 2e-13)

    def test_wave_cycle_uses_each_actual_step_in_order(self):
        sequence = [2.2] * 13 + [1.4]
        result = wave_cycle(sequence, nc=1, dx=125., depth=40.)
        w2 = 9.81 * 40 * 4 / 125**2
        expected = np.eye(2)
        for h in sequence:
            kick = np.array([[1., 0.], [-h * w2, 1.]])
            drift = np.array([[1., h], [0., 1.]])
            expected = drift @ kick @ expected
        radius = max(abs(np.linalg.eigvals(expected)))
        self.assertAlmostEqual(result["maximum"]["spectral_radius"], radius, places=13)


if __name__ == "__main__":
    unittest.main()
