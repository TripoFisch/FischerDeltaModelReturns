"""Synthetic clock, intervention strength, accounting and sign tests."""

import unittest
from types import SimpleNamespace

import numpy as np
from measure import observations
from review import effects
from warmup import variant


class Tests(unittest.TestCase):
    def test_matching_has_no_fill(self):
        t = 900 * np.arange(100)
        rows = {0: (0.0, 0), 450: (5.0, 0), 2700: (4.0, 0), 90000: (7.0, 0)}
        ids, y = observations(t, rows)
        np.testing.assert_array_equal(ids, [0, 3])
        np.testing.assert_array_equal(y, [0.0, 4.0])

    def test_interaction_split(self):
        # R and A both contribute. Their 2°C interaction is divided equally.
        data = {"neutral": 2, "R": 3, "RS": 3, "RSD": 3, "A": 5, "AD": 5, "ADS": 5, "all": 8}
        terms = effects(data)
        self.assertEqual(terms["R"], 2.0)
        self.assertEqual(terms["A"], 4.0)
        self.assertEqual(terms["S"], 0.0)
        self.assertEqual(terms["D"], 0.0)
        self.assertEqual(terms["A_order_gap"], 2.0)

    def test_isolated_inflows(self):
        src = SimpleNamespace(
            conc={"main": np.array([20.0]), "drain": np.array([17.0])}, boundary={0: np.array([16.0])}
        )
        sky = SimpleNamespace(flux=lambda i, t: 100.0)

        def inputs():
            return src, 18.0, sky

        a, T, air = variant("R", inputs, {"main": "R", "drain": "D"})()
        self.assertEqual(T, 18.0)
        self.assertEqual(a.conc["main"][0], 20.0)
        self.assertEqual(a.conc["drain"][0], 18.0)
        self.assertEqual(a.boundary[0][0], 18.0)
        np.testing.assert_array_equal(air.flux(1, np.ones(2)), np.zeros(2))

    def test_heat_probe(self):
        def inputs():
            src = SimpleNamespace(conc={"main": np.array([20.0])}, boundary={0: np.array([16.0])})
            return src, 18.0, SimpleNamespace(flux=lambda i, t: -22.0)

        for k, initial, port, net in [
            ("initial", 19.0, 20.0, -22.0),
            ("river", 18.0, 21.0, -22.0),
            ("surface", 18.0, 20.0, -12.0),
        ]:
            src, T, sky = variant(k, inputs, {"main": "R"})()
            self.assertEqual((T, src.conc["main"][0], sky.flux(0, 20.0)), (initial, port, net))
            self.assertEqual(src.boundary[0][0], 16.0)


if __name__ == "__main__":
    unittest.main()
