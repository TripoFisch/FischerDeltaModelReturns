"""Synthetic tests with no archive or field observations."""

import unittest
from types import SimpleNamespace

import numpy as np
from gridair import FIELDS, LL, Rows, anomalies, halfway, local, weights
from review_map import gate


class Spatial(unittest.TestCase):
    def test_distance_and_direction(self):
        line = [(2, 0), (2, 1), (2, 2), (8, 2)]
        for p in [line, line[::-1]]:
            np.testing.assert_allclose(halfway(p), [4, 2])
        d = np.array([[1.0, 2.0], [5.0, 5.0]])
        for mode, answer in (("I", 0.8), ("D", 2 / 3), ("N", 1.0)):
            w = weights(d, mode)
            np.testing.assert_allclose(w.sum(axis=1), 1)
            np.testing.assert_allclose(w[:, 0], [answer, 0.5])
            np.testing.assert_allclose(w, weights(d / 1000, mode))

    def test_causal_contrast_and_missing_fields(self):
        curves = {s: {} for s in LL}
        x, y, *_ = list(LL)
        curves[x] = {0: 9.0, 1: 10.0, 2: 12.0}
        curves[y] = {0: 3.0, 2: 12.0}
        d = np.array([[1.0, 2.0, 0.2, 0.3]])
        for mode, delta in (("I", 1.8), ("D", 1.0), ("N", 3.0)):
            tab = anomalies(d, curves, mode)
            self.assertAlmostEqual(tab[0, 0], delta)
            np.testing.assert_array_equal(tab[1:], 0.0)
            np.testing.assert_array_equal(tab[:, 1:], 0.0)
        self.assertEqual(anomalies(d, curves, "I").shape, (24, 3))

    def test_cell_map(self):
        a = Rows(np.array([[2.0, 3.0, 5.0], [7.0, 11.0, 13.0]]), np.array([1, 1, 0, 2]), 3)
        np.testing.assert_array_equal(a[4], [11.0, 11.0, 7.0, 13.0])
        with self.assertRaises(AssertionError):
            _ = a[2]

    def test_adjustment_and_budget_inputs(self):
        clock = np.arange(-300, 7201, 300)

        def filled(x):
            return np.full(len(clock), x, dtype=float)

        air = SimpleNamespace(
            air=filled(20),
            dew=filled(19),
            cloud=filled(0.5),
            sun=filled(100 * (1 - 0.65 * 0.25)),
            wind=filled(4),
            pressure=filled(100000),
            other=SimpleNamespace(),
        )
        d = np.array([[1.0, 2.0, 3.0, 4.0]])
        x, y, *_ = list(LL)
        curves = {k: {s: {} for s in LL} for k in FIELDS}
        for k, a, b in (("air_temperature", 8.0, 12.0), ("dew_point", 12.0, 8.0), ("cloud_cover", 1.0, 0.0)):
            curves[k][x] = dict.fromkeys(range(24), a)
            curves[k][y] = dict.fromkeys(range(24), b)
        out = local(air, "N", d, curves, clock, 1, np.array([0, 0, 1, 2]))
        np.testing.assert_array_equal(out.air[1], 20.0)
        np.testing.assert_array_equal(out.air[7], [19.0, 19.0, 20.0, 20.0])
        np.testing.assert_array_equal(out.dew[7], [19.0, 19.0, 19.0, 19.0])
        np.testing.assert_array_equal(out.other.air[13], [18.0, 18.0, 20.0, 20.0])
        np.testing.assert_array_equal(out.other.dew[13], [18.0, 18.0, 19.0, 19.0])
        np.testing.assert_allclose(out.other.sun[13], [35.0, 35.0, 83.75, 83.75])
        np.testing.assert_array_equal(out.wind, 4)
        np.testing.assert_array_equal(out.pressure, 100000)

    def test_held_out_control(self):
        row = {"base": 1.0, "TL": 0.5, "without": 1.1, "P": 1.0}
        summaries = {"site": {"RVB": row}, "lead": {"all": row}, "start": {"first": row}}
        self.assertTrue(gate(summaries, summaries, "P")["passed"])
        row["P"] = 1.06
        self.assertFalse(gate(summaries, summaries, "P")["checks"]["rio_safe"])


if __name__ == "__main__":
    unittest.main()
