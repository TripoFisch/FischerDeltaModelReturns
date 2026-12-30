"""Small synthetic tests of archived clocks, physical signs, units and formulas."""

import unittest
from types import SimpleNamespace

import numpy as np
from heatdelay import lagged
from jointlag import respond
from moisture_runs import invert, model, vapour_mmhg
from point_shadow import Clock, Source
from replay_sites import moves
from scenes import transport
from sections import fraction
from tideflow import trailing
from weaklaunch import layers
from yearcycle import limits
from yearpulse import pulse


class Timing(unittest.TestCase):
    def test_end_intervals(self):
        q = np.arange(8 * 3 * 2).reshape(8, 3, 2)
        output = moves(q, np.array([4, 7]), np.array([2, 0]))
        np.testing.assert_array_equal(output, q[[3, 6]][:, [2, 0]])
        self.assertEqual(fraction("s", 8, {"s": {"position_m": 6}}), 0.75)
        with self.assertRaises(ValueError):
            fraction("s", 8, {"s": {"position_m": 9}})

    def test_later_data(self):
        clock = Clock(50000, 46400, 20000, 45000, 170000)
        clock.check(50000 + 900 * np.arange(1, 97))
        Source(46400, 48000).check(clock.cutoff, clock.issue)
        for source in (Source(46401), Source(46000, 50001), Source(46000, 45999)):
            with self.assertRaises(ValueError):
                source.check(clock.cutoff, clock.issue)
        with self.assertRaises(ValueError):
            clock.check(50000 + 900 * np.arange(1, 135))

    def test_trailing_window(self):
        v = np.arange(288).astype(float)
        x = trailing(v)
        self.assertTrue(np.isnan(x[:95]).all())
        self.assertEqual(x[95], 47.5)
        later = v.copy()
        later[180:] = 1e3
        np.testing.assert_array_equal(x[:180], trailing(later)[:180])


class Thermal(unittest.TestCase):
    def test_entry(self):
        a = np.zeros(14)
        a[4] = 1
        curve = pulse(a, 0.8, discount=True)
        self.assertEqual(curve[95], 0)
        self.assertAlmostEqual(curve[119], 0.8**5)
        self.assertAlmostEqual(curve[143], 0.8**6)
        np.testing.assert_allclose(
            transport(np.array([0.5] * 4), [2, 0, 0]), [0, 2, 1, 0.5]
        )
        with self.assertRaises(ValueError):
            transport(np.array([1.5]), [])

    def test_cycle(self):
        early = 15 + np.sin(np.arange(168) * np.pi / 12)
        forecast = np.linspace(15, 16, 336)
        for row in limits(early, forecast).values():
            np.testing.assert_allclose(
                row.reshape(14, 24).mean(axis=1),
                forecast.reshape(14, 24).mean(axis=1),
                rtol=0,
                atol=1e-10,
            )
        self.assertIsNone(limits(np.full(168, np.nan), forecast))

    def test_moments(self):
        bias, m, w = layers(np.array([0, 0, 1, 1]), np.array([0, 2, 2, 4]))
        self.assertEqual((bias, m, w), (2.0, 1.0, 1.0))

    def test_pond(self):
        sun = np.zeros(300)
        sun[-1] = 900
        signal = lagged(sun, np.full_like(sun, 2), np.zeros_like(sun))
        deep = lagged(sun, np.full_like(sun, 4), np.zeros_like(sun))
        vent = lagged(sun, np.full_like(sun, 2), np.full_like(sun, 1 / 900))
        self.assertAlmostEqual(signal[-1], 2 * deep[-1])
        self.assertAlmostEqual(vent[-1], signal[-1] * (1 - np.exp(-1)))

    def test_joint_guard(self):
        t = np.arange(-671, 49)
        light = np.sin(t * 2 * np.pi / 96)
        water = np.cos(t * 2 * np.pi / 50)
        zero = np.zeros(48)
        f = SimpleNamespace(
            observed_clock=900 * t[:672],
            issue=0,
            last=0,
            base=zero,
            damping=np.ones(48),
            fast=zero,
            observed=20 + light[:672] + 0.25 * water[:672],
        )
        value, meta = respond(f, (light, water))
        np.testing.assert_allclose(
            value, light[672:] + 0.25 * (water[672:] - 1), rtol=0, atol=1e-10
        )
        self.assertGreater(meta["solar"], 0)
        f.observed = 20 - light[:672]
        self.assertIn("fallback", respond(f, (light, water))[1])
        self.assertIn("fallback", respond(f, (light, water * 0))[1])

    def test_pressure(self):
        t = np.linspace(-15, 40, 56)
        np.testing.assert_allclose(invert(vapour_mmhg(t)), t, atol=1e-10, rtol=0)
        history = np.stack([np.full(672, 25.0), np.full(672, 15.0)])
        saturated = model("issued", history, t, t + 2)
        np.testing.assert_array_equal(saturated, t)
        np.testing.assert_allclose(model("depression", history, t, t), t - 10)
        ratio = vapour_mmhg(model("relative", history, t, t)) / vapour_mmhg(t)
        np.testing.assert_allclose(ratio, vapour_mmhg(15.0) / vapour_mmhg(25.0))
        with self.assertRaises(ValueError):
            invert(np.array([0.0]))


if __name__ == "__main__":
    unittest.main()
