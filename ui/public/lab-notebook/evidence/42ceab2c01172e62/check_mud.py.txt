"""Synthetic checks of the interventions and paired diagnostics."""

import unittest
from types import SimpleNamespace

import numpy as np
from replay import MODES, Intervention, release
from score_mud import blocks, decomposition, increments, tidal


class Tests(unittest.TestCase):
    @staticmethod
    def rates(mode, stress=1, depth=10):
        return release(
            mode,
            np.array([1.0, 2.0]),
            np.full(2, stress),
            np.full(2, 1e4),
            0.13,
            np.full(2, depth, dtype=float),
            300,
            np.array([True, False]),
        )

    def test_finite_controls(self):
        for mode, expected in {
            "both": [1, 2],
            "remote": [0, 2],
            "local": [1, 0],
            "neither": [0, 0],
            "bypass": [0, 2],
            "passive": [0, 0],
        }.items():
            np.testing.assert_allclose(self.rates(mode)[0], expected)

    def test_heterogeneity(self):
        mass, remaining = self.rates("mosaic", 0.12)
        np.testing.assert_allclose(mass, [0.4, 0.8])
        np.testing.assert_allclose(remaining, [[0.6, 1.2], [0, 0]])
        np.testing.assert_allclose(self.rates("shared", 0.12)[0], [1, 2])
        short = self.rates("slow", depth=1)[0]
        deep = self.rates("slow", depth=10)[0]
        self.assertTrue(
            ((0 < deep) & (deep < short) & (short < self.rates("both")[0])).all()
        )

    def test_step(self):
        net = SimpleNamespace(
            channel_of=np.array([0, 1]),
            n=np.array([1, 1]),
            first=np.array([0, 1]),
            dx=np.array([100.0, 100.0]),
            cells=2,
        )
        net.up = [0, 1]
        net.down = [1, 2]
        g = SimpleNamespace(channel_ids=[117, 900], node_ids=[3, 6, 7], net=net)
        geo = SimpleNamespace(
            surface=np.array([[1000.0, 1000.0]]),
            perimeter=np.array([[25.0, 25.0]]),
            manning=np.array([0.03, 0.03]),
        )
        for mode in MODES:
            runs = []
            for sign in (1, -1):
                tr = SimpleNamespace(
                    c=np.array([10.0, 15.0]), v=np.array([10000.0, 10000.0]), net=net
                )
                b = SimpleNamespace(
                    bed=np.array([0.0, 30.0]),
                    ws=0.00025,
                    coefficient=0.0001,
                    tau=0.13,
                    eroded=0.0,
                    deposited=0.0,
                    transferred=0.0,
                )
                exp = Intervention(mode, g, b, np.array([1]), 0)
                exp.step(
                    0, tr, geo, sign * np.array([[100.0, 100.0], [-100.0, -100.0]]), 300
                )
                self.assertAlmostEqual(b.bed.sum() + tr.c @ tr.v / 1000.0, 280.0)
                self.assertGreaterEqual(tr.c.min(), 0.0)
                self.assertEqual(exp.trace[0, 0], 0.0)
                runs.append(tr.c)
            np.testing.assert_allclose(*runs)

    def test_ports(self):
        from replay import approaches

        g = SimpleNamespace(
            channel_ids=[117, (301, 1), 199, 45],
            node_ids=[3, 6, 7, 8, 9],
            net=SimpleNamespace(up=[0, 0, 2, 3], down=[1, 4, 1, 4]),
        )
        ports, m = approaches(g)
        self.assertEqual(ports, {3: [(301, 1)], 6: [199]})
        np.testing.assert_array_equal(m["adjacent"], [False, True, True, False])
        np.testing.assert_array_equal(m["omit_start"], [False, False, True, True])
        np.testing.assert_array_equal(m["omit_end"], [False, True, False, True])
        np.testing.assert_array_equal(m["omit_end_alone"], [True, True, False, True])
        np.testing.assert_array_equal(m["distant"], [False, False, False, True])

    def test_order(self):
        effects = decomposition(
            {"passive": 7, "neither": 9, "local": 11, "remote": 15, "both": 21}
        )
        self.assertEqual(effects["interaction"], 4.0)
        self.assertEqual(effects["local_return"], 4.0)
        self.assertEqual(effects["remote_return"], 8.0)

    def test_observation_support(self):
        y = np.arange(200.0)
        obs = y.copy()
        obs[90:100] = np.nan
        obs[189:] = np.nan
        b = blocks(y + 10.0, obs)["all"]
        self.assertEqual(b["n"], 90)
        self.assertEqual(b["fast_sse"], 0)
        self.assertEqual(b["mean_sse"], 9000)

    def test_harmonic_direction(self):
        signal = np.cos(2 * np.pi * 15 * np.arange(745) / 745)
        self.assertAlmostEqual(
            tidal(np.roll(signal, 5), signal, 745)["delay_minutes"], 75.0
        )
        self.assertIsNone(tidal(np.ones_like(signal), signal, 745)["delay_minutes"])

    def test_increments(self):
        trace = np.zeros((9, 5))
        trace[2::3, 4] = [10, 11, 9]
        trace[3, 0] = 1.0
        trace[-1, 1] = 2.0
        y = np.array([10.0, 11.0, 9.0])
        r = increments(y, y, trace, np.full(9, 1000.0))
        self.assertEqual(r["nonbed"], 0.0)
        self.assertEqual(r["total_error_rmse"], 0.0)


if __name__ == "__main__":
    unittest.main()
