"""Manufactured checks for diagnostic arithmetic, without archived observations."""

import unittest
import numpy as np
from tools.validation.bay_current_diagnosis.decompose import decompose
from tools.validation.bay_current_diagnosis.native_compare import (
    containing,
    surface,
    score,
)


class DiagnosticArithmetic(unittest.TestCase):
    def test_constant_vector_bias(self):
        t = np.arange(336) * 3600
        obs = np.exp(2j * np.pi * t / (12.4206012 * 3600))
        result = decompose(
            t,
            obs,
            obs + 2 - 3j,
            {"M2": 12.4206012, "S2": 12.0, "K1": 23.93447213, "O1": 25.81933871},
        )
        self.assertAlmostEqual(result["mean_mse"], 13.0)
        self.assertLess(result["astronomical_mse"], 1e-24)
        self.assertLess(result["remaining_mse"], 1e-24)

    def test_exact_tidal_error_with_missing_clock(self):
        t = np.arange(336) * 3600
        t = t[np.arange(len(t)) % 7 != 0]
        periods = {"M2": 12.4206012, "S2": 12.0, "K1": 23.93447213, "O1": 25.81933871}
        error = (1 + 2j) * np.cos(2 * np.pi * t / (periods["M2"] * 3600))
        result = decompose(t, np.zeros(len(t), complex), error, periods)
        self.assertEqual(result["rank"], 8)
        self.assertLess(result["remaining_mse"], 1e-24)
        self.assertLess(abs(result["identity_error"]), 1e-12)
        self.assertAlmostEqual(
            result["astronomical_mse"], float(np.mean(abs(error - error.mean()) ** 2))
        )

    def test_native_containment_never_extrapolates(self):
        faces, weights = containing(
            np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]]),
            np.array([[0, 1, 2]]),
            np.array([[0.2, 0.3], [1.0, 1.0], [0.0, 0.0]]),
        )
        self.assertEqual(faces.tolist(), [0, -1, 0])
        np.testing.assert_allclose(weights[0], [0.5, 0.2, 0.3])
        self.assertTrue(np.isnan(weights[1]).all())

    def test_overlap_and_unresolved_first_layer(self):
        values = np.array([[1 + 2j, 1 + 2j], [3 + 4j, 3 + 4j]])
        depth = np.array([2.0, 10.0])
        sigma = np.array([0.0, 0.5, 1.0])
        np.testing.assert_allclose(surface(values, depth, sigma, 2), [2 + 3j, 1 + 2j])
        np.testing.assert_allclose(surface(values, depth, sigma, 1), [1 + 2j, 1 + 2j])
        np.testing.assert_allclose(surface(values, depth, sigma, 100), [2 + 3j, 2 + 3j])

    def test_vector_error_not_speed_error(self):
        result = score(np.array([1 + 0j]), np.array([-1 + 0j]))
        self.assertEqual(result["vector_rmse_mps"], 2)
        self.assertEqual(result["speed_mae_mps"], 0)


if __name__ == "__main__":
    unittest.main()
