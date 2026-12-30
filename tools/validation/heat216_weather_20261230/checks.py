"""Synthetic issue-time, source and physics checks. No archived time series."""

import unittest
from dataclasses import replace
from types import SimpleNamespace

import numpy as np
from convective import fraction
from coolorder import timed
from dailyrange import basis, fast_terms, fit, radiance
from gapbridge import admit, fill
from heatimpulse import evolve, recover, response
from metwindow import Instant, Mean, aggregate, instant, list_state, plan
from networklag import clip, latest, transferred
from point_shadow import Clock, Source, attenuation, estimate
from run_advective import add
from run_patterns import separate


class ForecastSupport(unittest.TestCase):
    def test_timebase(self):
        self.assertEqual(plan(0, 8 * 3600)["last_hour"], 345)
        self.assertEqual(plan(0, 8 * 3600)["hourly_values"], 346)
        self.assertEqual(plan(0, 8 * 3600)["overshoot_s"], 3600)
        self.assertEqual(plan(0, 6 * 3600)["last_hour"], 342)
        self.assertEqual(plan(0, 6 * 3600)["hourly_values"], 343)
        self.assertEqual(plan(0, 6 * 3600)["overshoot_s"], 0)
        self.assertRaises(ValueError, plan, 17, 17)

    def test_no_sample_extrapolation(self):
        t0 = 8 * 3600
        a = Instant(342 * 3600, t0 - 1, 2.0)
        b = Instant(345 * 3600, t0 - 1, 5.0)
        endpoint = t0 + 14 * 86400
        self.assertEqual(instant([a, b], t0, endpoint), 4.0)
        self.assertEqual(instant([a, b], t0, b.valid), 5.0)
        self.assertEqual(instant([a, b], t0, a.valid), 2.0)
        for seq in (
            [a],
            [b],
            [a, replace(b, published=t0)],
            [a, replace(b, valid=b.valid + 1)],
            [replace(a, value=float("nan")), b],
        ):
            self.assertIsNone(instant(seq, t0, endpoint))
        for seq in ([a, a], [b, a]):
            self.assertRaises(ValueError, instant, seq, t0, endpoint)
        self.assertRaises(
            TypeError, instant, [Mean(a.valid, b.valid, t0 - 1, 8.0)], t0, endpoint
        )

    def test_duration_weighting(self):
        a = Mean(2, 5, 0, 3.0)
        b = Mean(5, 6, 0, 7.0)
        self.assertEqual(aggregate([a, b], 1, 2, 6), 4.0)
        for seq in (
            [a],
            [b],
            [a, replace(b, published=1)],
            [a, replace(b, start=4)],
            [a, replace(b, value=float("nan"))],
            [b, a],
        ):
            self.assertIsNone(aggregate(seq, 1, 2, 6))
        self.assertIsNone(aggregate([a, b], 1, 3, 6))
        self.assertIsNone(aggregate([a, b], 1, 5, 7))
        self.assertRaises(TypeError, aggregate, [Instant(3, 0, 27)], 1, 2, 6)

    def test_listing(self):
        required = {"raw", "index"}
        self.assertEqual(list_state(required, {"raw": 4}, 10, True), "continue")
        self.assertEqual(list_state(required, {"raw": 4}, 10, False), "absent")
        self.assertEqual(
            list_state(required, {"raw": 4, "index": 10}, 10, True), "late"
        )
        self.assertEqual(
            list_state(required, {"raw": 4, "index": 5}, 10, True), "listed"
        )

    def test_daily_swaps(self):
        a = np.array([1.0, 3.0, 5.0])
        b = np.array([0.0, 0.0, 6.0])
        np.testing.assert_allclose(separate("means", a, b, False), [1.0, 1.0, 7.0])
        np.testing.assert_allclose(separate("patterns", a, b, False), [0.0, 2.0, 4.0])
        np.testing.assert_allclose(separate("means", a, b, True), [0.0, 0.0, 9.0])
        np.testing.assert_allclose(separate("means", a, b * 0, True), [3.0, 3.0, 3.0])
        np.testing.assert_allclose(separate("flat", a, b, True), [3.0, 3.0, 3.0])


class HeatChecks(unittest.TestCase):
    def test_conjugate_response(self):
        q = np.array([2.0, -3.0, 1.0])
        h = np.array([1.0, 2.0, 7.0, 1.0])
        g = np.array([20.0, 0.0, 1e-10, 15.0])
        a, b = response(g, h)
        v = evolve(q, a, b)
        back, err = recover(v, g, h)
        np.testing.assert_allclose(q, back, rtol=1e-10)
        self.assertLess(err, 1.0e-12)
        self.assertRaises(ValueError, response, g, -h)

    def test_source_mass(self):
        state = SimpleNamespace(
            v=np.array([5.0, 10.0]),
            c=np.array([9.0, 12.0]),
            vp=np.array([1.0]),
            cp=np.array([8.0]),
            vb=[np.array([3.0])],
            cb=[np.array([15.0])],
        )
        state.mass = lambda: (
            state.c @ state.v + state.cp @ state.vp + state.cb[0] @ state.vb[0]
        )
        initial = state.mass()
        self.assertEqual(add(state, 1.0), 19.0)
        self.assertEqual(add(state, -1.0), -19.0)
        self.assertEqual(initial, state.mass())

    def test_rates(self):
        heat = np.r_[np.ones(96), -np.ones(96), np.ones(8)]
        q = heat[:, None]
        parts = fraction(q)
        np.testing.assert_array_equal(parts["day"][:, 0], attenuation(heat, False))
        weights, proof = timed(q, np.ones_like(q) * 20, np.ones_like(q) * 2)
        self.assertLess(proof["error"], 1e-11)
        np.testing.assert_allclose(
            weights["half"] ** 2, weights["opposite"] * weights["day"]
        )
        self.assertFalse(attenuation(heat, True)[143])
        self.assertTrue(attenuation(heat, True)[144])

    def test_solar_and_tide(self):
        hours = np.arange(-671, 1) / 4
        coefficients = np.array([14.0, -0.15, 0.25, 1.0, 0.1, -0.4])
        observed = basis(hours) @ coefficients
        observed[::4] = np.nan
        b, count, _ = fit(hours, observed)
        self.assertEqual(count, 168)
        np.testing.assert_allclose(b, coefficients, atol=1e-10, rtol=0)
        a = fast_terms(np.arange(200) * 0.25, 0, b, np.ones(200))
        np.testing.assert_allclose(a["combined"], a["diurnal"] + a["lunar"])
        np.testing.assert_allclose(a["combined"], a["solar"])
        self.assertIsNone(fit(hours[:300], observed[:300]))
        np.testing.assert_allclose(radiance(np.ones(872), 200), 1.0)
        self.assertIsNone(radiance(np.zeros(872), 200))

    def test_hidden_values(self):
        history = np.arange(672) * 900
        temp = 12 + 0.01 * np.arange(672)
        temp[-16:] = 999
        cut = int(history[-17])
        a = clip(history, temp[:, None], cut)[:, 0]
        self.assertTrue(admit(a, 16))
        self.assertEqual(latest(history, a, cut), (int(history[-17]), a[-17]))
        projected, bad = fill(a, 16)
        self.assertEqual(bad, 0)
        self.assertAlmostEqual(projected[-1], 18.71)
        v, bad = fill(a, 16, np.zeros(100))
        self.assertAlmostEqual(v[-1], a[-17])
        self.assertTrue(np.isnan(a[-16:]).all())
        a[-25:] = np.nan
        self.assertFalse(admit(a, 16))
        local, point = transferred(np.arange(96) * 0.01, 17, np.ones(96), [])
        np.testing.assert_array_equal(local, point)


class SourceChecks(unittest.TestCase):
    def setUp(self):
        n = 192
        t = 90000
        self.args = {
            "clock": Clock(t, t, 0, t - 1, t + 900 * n),
            "times": t + 900 * np.arange(1, n + 1),
            "target": 3,
            "anchor": 12.0,
            "source": Source(t),
            "donors": {i: (Source(t - 900), np.zeros(n - 1)) for i in range(4)},
            "base": np.full(n, 14.0),
            "local": np.zeros(n),
            "net_flux": np.ones(n),
            "depth": np.full(n, 2.0),
            "loss": np.full(n, 25.0),
            "capacity": 4.186e6,
        }

    def test_shadow_is_never_issued(self):
        p, rec = estimate(**self.args)
        np.testing.assert_array_equal(p, 12.0)
        self.assertTrue(rec["missing_thermometer_receipt"])
        self.assertFalse(rec["issued"])
        self.assertEqual(rec["donors"], 3)
        self.args["donors"].pop(1)
        _, rec = estimate(**self.args)
        self.assertTrue(rec["fallback"])

    def test_failure_states(self):
        c = self.args["clock"]
        for other in (
            replace(c, support_end=c.support_end - 1),
            replace(c, weather_published=c.issue),
            replace(c, cutoff=c.issue + 1),
            replace(c, cutoff=c.issue - 1),
        ):
            self.assertRaises(ValueError, estimate, **(self.args | {"clock": other}))
        self.assertRaises(
            ValueError,
            estimate,
            **(self.args | {"source": Source(c.issue - 900, c.issue + 1)}),
        )
        self.assertRaises(
            ValueError, estimate, **(self.args | {"source": Source(c.issue + 1)})
        )
        self.assertRaises(
            ValueError, estimate, **(self.args | {"depth": self.args["depth"] * 0})
        )
        self.args["donors"][0] = (Source(c.issue + 1), np.ones(191))
        self.assertRaises(ValueError, estimate, **self.args)


if __name__ == "__main__":
    unittest.main()
