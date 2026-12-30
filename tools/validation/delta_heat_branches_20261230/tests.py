"""Heat ledger and directional-transfer tests with manufactured histories."""

import unittest
from types import SimpleNamespace

import numpy as np
from branches import RHO_CP, daily_proxy, deposit
from delivery import summary
from local_exchange import bank_series, heat, reservoir, sky_fraction
from review_branches import compare


class HeatBranches(unittest.TestCase):
    def test_hourly(self):
        water = np.ones(24 * 12)
        water[:12] *= 2
        observed = np.array([22.0] + [20.0] * 23)
        r = daily_proxy(water, observed, 20.0)[0]
        self.assertEqual(r["hours"], 24)
        self.assertAlmostEqual(r["delta"], 4.0 / 25)
        observed[6:] = np.nan
        self.assertIsNone(daily_proxy(water, observed, 20.0)[0]["delta"])

    def test_support_by_volume(self):
        v = np.ones(24 * 12)
        v[:12] *= 100
        obs = np.full(24, 18.0)
        obs[0] = np.nan
        self.assertIsNone(daily_proxy(v, obs, 20.0)[0]["delta"])
        obs[0] = 18.0
        self.assertEqual(daily_proxy(v, obs, 20.0)[0]["delta"], -2.0)
        self.assertIsNone(daily_proxy(v * 0, obs, 20.0)[0]["delta"])

    def test_direction(self):
        z = np.full(7, 18.0)
        x = SimpleNamespace(conc={"a": z, "b": z})
        rate = np.array([1.0, 2.0, 2.0, -8.0, 0.0, 3.0, 1.0])
        r = deposit(x, "a", rate, slice(2, 6), [{"delta": 1.0}])
        np.testing.assert_array_equal(x.conc["a"], [18.0, 18.0, 19.0, 18.0, 18.0, 19.0, 18.0])
        np.testing.assert_array_equal(x.conc["b"], 18.0)
        self.assertEqual(r["volume"], 1500.0)
        self.assertEqual(r["heat_J"], [1500.0 * RHO_CP])

    def test_store(self):
        supply = np.ones(500) * 16.0
        steady, _ = reservoir(supply, lambda i, v: 0.0)
        warmed, ledger = reservoir(supply, lambda i, v: 25.0)
        np.testing.assert_array_equal(steady, 16.0)
        self.assertGreater(warmed[-1], 16.0)
        self.assertLess(ledger["water_J_m2"], 0.0)
        self.assertAlmostEqual(ledger["air_J_m2"] + ledger["water_J_m2"], ledger["store_J_m2"], places=6)

    def test_view(self):
        w = np.array([0.0, 2.0, 4.0, 10.0, 1.0e10])
        sky = sky_fraction(w)
        self.assertEqual(sky[0], 0.0)
        self.assertAlmostEqual(sky[1], np.sqrt(2.0) - 1.0)
        self.assertTrue(np.all(np.diff(sky) > 0.0))
        self.assertAlmostEqual(sky[-1], 1.0)
        np.testing.assert_array_equal(sky_fraction(w, 0), 1.0)

    def test_exchange_sign(self):
        air = SimpleNamespace(
            air=np.full(2, 19.0), dew=np.full(2, 8.0), sun=np.array([0.0, 800.0]), cloud=np.zeros(2)
        )
        contrast = bank_series(air)
        self.assertTrue(contrast[0] > 0 > contrast[1])
        self.assertAlmostEqual(contrast[0] - contrast[1], 800 * (1 - heat.ALBEDO))

    def test_fraction(self):
        self.assertIsNone(summary(np.array([0.0, 0.01]))["first"])
        self.assertEqual(summary(np.array([0.0, 0.02, 0.01]))["first"], 0.5)

    def test_small_differences(self):
        cases = [{"o": 0.25, "b": 0.249999999} for _ in range(7)]
        self.assertEqual(compare(cases, "o", "b")["ties"], 7)
        self.assertFalse(compare(cases, "o", "b")["passed"])


if __name__ == "__main__":
    unittest.main()
