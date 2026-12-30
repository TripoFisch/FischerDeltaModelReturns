"""Independent numerical checks with artificial arrays in the replay environment."""

import unittest

import numpy as np
from annual_memory import drive, pulse
from changebalance import bridge
from changenormal import centered
from changeresponse import kernels, weighted


class Numerics(unittest.TestCase):
    def test_dense_equations(self):
        # Dense reference independently constrains the first sample and solves
        # the least-squares problem, rather than reusing the normal equations.
        rng = np.random.default_rng(215)
        for n, lag in ((3, 1), (24, 1), (25, 8), (97, 96), (201, 96)):
            difference = np.eye(n)[lag:] - np.eye(n)[:-lag]
            for weight in (0.0, 1.0, (96 / lag) ** 2):
                y, w = rng.normal(size=(2, n))
                lhs = np.vstack([np.eye(n), np.sqrt(weight) * difference])
                rhs = np.r_[y, np.sqrt(weight) * (difference @ w)]
                free = np.linalg.lstsq(lhs[:, 1:], rhs - lhs[:, 0] * y[0], rcond=None)[
                    0
                ]
                x = bridge(y, w, lag, weight)
                np.testing.assert_allclose(x, np.r_[y[0], free], atol=1e-9, rtol=0)

    def test_interval(self):
        t = 900 * np.arange(128)
        values = 7 + t / 3600
        idx = np.arange(4, 128)
        for key, v in kernels(900).items():
            y = weighted(values, idx, v)
            if key == "lag":
                self.assertTrue(np.all((values[idx] - 0.5 < y) & (y < values[idx])))
                continue
            offset = {"instant": 0.0, "quarter": 0.125, "hour": 0.5}[key]
            np.testing.assert_allclose(y, values[idx] - offset, rtol=0, atol=1e-14)

    def test_forecast_response(self):
        s = np.column_stack([np.arange(15.0), np.arange(15.0) + 3, np.arange(15.0) - 3])
        preceding = np.tile([0.0, 3.0, -3.0], (7, 1))
        fields, memory = drive(preceding, s)
        self.assertEqual(memory, 0)
        np.testing.assert_array_equal(fields["carry"], fields["zero"])
        r = np.arange(14)
        for retention in (0.001, 0.5, 0.95, 0.9999):
            y = centered(r, retention)
            np.testing.assert_allclose(
                np.sum(y["weeks"].reshape(2, 7), axis=1), 0, atol=1e-10
            )
            self.assertAlmostEqual(float(np.sum(y["center"])), 0)
            self.assertAlmostEqual(
                float(pulse(y["endpoint"], retention)[-1]), 0, places=8
            )


if __name__ == "__main__":
    unittest.main()
