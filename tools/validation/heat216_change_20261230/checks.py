"""Synthetic clocks, hand-calculable water changes, missing inputs and mass checks."""

import sys
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT.parent / "heat216_tidal_20261230")]
from types import SimpleNamespace

from changeaccum import memory
from changecycle import slow
from changefront import shift
from check_pair import cases
from offline import calculate, mix
from terms import carry, prepare, retained, trailing
from thermal_point import DAY, HEAT, STEP, Unsupported


class Diagnostics(unittest.TestCase):
    def test_incoming_step(self):
        d = np.array([0.0, np.log(2), np.log(2), np.log(2)])
        np.testing.assert_allclose(retained(d), [1, 0.5, 0.25, 0.125])
        np.testing.assert_allclose(carry([2.0, 0.0, 1.0], d), [0.0, 2.0, 1.0, 1.5])

    def test_first_day_is_held_at_first_supported_integral(self):
        x = np.r_[np.ones(DAY), [-100.0, 100.0]]
        np.testing.assert_array_equal(
            trailing(x), np.r_[np.full(DAY, DAY), DAY - 101, DAY - 2]
        )

    def test_components(self):
        a, b = cases()
        z = prepare(a, a, b)
        for s in z.all:
            np.testing.assert_allclose(
                s.anchor + s.parts.sum(axis=0), s.forecast, rtol=0, atol=1e-10
            )

    def test_unsupported_clocks(self):
        a, b = cases()
        for bad in (
            None,
            replace(a, clock=replace(a.clock, weather_published=a.clock.issue)),
            replace(a, clock=replace(a.clock, weather_cycle=None)),
            replace(a, reach=replace(a.reach, area_m2=np.zeros_like(a.reach.area_m2))),
            replace(
                a, reach=replace(a.reach, observations_c=a.reach.observations_c + 1)
            ),
            replace(a, sources=()),
        ):
            with self.assertRaises(Unsupported):
                calculate(bad, a, b, allow_unverified_archive=True)

    def test_receipt_limits(self):
        a, b = cases()
        clock = replace(a.clock, thermometer_received=None)
        x = replace(a, clock=clock)
        y = replace(b, clock=clock)
        with self.assertRaises(Unsupported):
            calculate(x, x, y)
        out = calculate(x, x, y, allow_unverified_archive=True)
        self.assertTrue(out.missing_receipts)
        self.assertFalse(out.issued)

    def test_blend(self):
        a, b = cases()
        out = calculate(a, a, b)
        depth = a.reach.volume_m3[-192:] / a.reach.area_m2[-192:]
        expected = np.exp(-np.cumsum(np.r_[0, STEP * 20 / (HEAT * depth[1:])]))
        np.testing.assert_allclose(out.weight_original, expected)
        np.testing.assert_allclose(
            out.matched_water_c, 17.0 * expected + 16.5 * (1 - expected)
        )
        self.assertTrue(np.all(np.diff(out.weight_original) <= 0))
        self.assertEqual(len(out.clock_s), 192)
        self.assertFalse(out.issued or out.missing_receipts)
        z = prepare(a, a, b)
        for w in (np.full(192, -0.5), np.zeros(190), np.full(192, np.nan)):
            with self.assertRaises(Unsupported):
                mix(z, w)

    def test_cascade(self):
        from changetanks import cascade

        d = np.r_[1.0, np.zeros(399)]
        y = cascade(d, np.full_like(d, 0.1))
        np.testing.assert_allclose(y.sum(), 1.0, atol=1e-12)
        self.assertAlmostEqual(y[0], 1 - 1.2 * np.exp(-0.2))
        self.assertTrue(np.all(y >= -1e-14))
        np.testing.assert_array_equal(cascade(d, np.zeros_like(d)), np.zeros_like(d))
        np.testing.assert_allclose(cascade(-d, np.full_like(d, 0.1)), -y)

    def test_constant_weather(self):
        x = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0])
        pattern = np.tile(x, 14)
        np.testing.assert_allclose(slow(pattern), np.full(len(pattern), 4.5))
        np.testing.assert_allclose(memory(pattern, pattern + 3, 0.7), pattern)
        regional = pattern + np.arange(len(pattern)) // 8
        np.testing.assert_allclose(memory(pattern, regional, 1), regional)

    def test_front_limits(self):
        x = np.arange(112, dtype=float)
        w = SimpleNamespace(
            hours=3 * x + 1,
            regional=x,
            cells=np.tile(x[:, None], (1, 3)),
            east=np.ones_like(x),
            join=lambda z: z,
        )
        result = shift(w, 3.0)
        np.testing.assert_allclose(result[1:-1], x[1:-1] + 1 / 3)
        np.testing.assert_allclose(result[[0, -1]], x[[0, -1]])
        w.east[:] = 0
        np.testing.assert_allclose(shift(w, 3.0), x)


if __name__ == "__main__":
    unittest.main()
