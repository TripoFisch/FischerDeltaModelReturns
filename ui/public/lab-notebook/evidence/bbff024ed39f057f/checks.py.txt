"""Synthetic physical limits and measurement support for the energy experiments."""

import unittest
from itertools import product
from types import SimpleNamespace

import buoyancy
import density
import fetch
import instrument
import localwind
import numpy as np
import redistribution
import reflection
import sedlight
import shadow
import slip
import windbias
import windcells
import windfield


class Light(unittest.TestCase):
    def test_surface_limits(self):
        a = reflection.fresnel(np.array([0.0, 1.0]))
        np.testing.assert_allclose(a, [1.0, 1.0 / 49.0])
        self.assertTrue(0.06 < reflection.sky_reflection() < 0.08)
        with self.assertRaises(ValueError):
            reflection.fresnel(np.array([1.2]))

    def test_daily_albedo(self):
        t = np.array([1.0, 2.0, 86401.0, 86402.0])
        area = np.array([1.0, 2.0, 2.0, 1.0])
        sun = np.array([0.5, 1.0, 0.3, 0.0])
        mu = np.array([0.2, 1.0, 0.4, -0.2])
        cloud = np.array([0.0, 0.5, 1.0, 1.0])
        out = reflection.fractions(mu, cloud, sun, t, area)
        np.testing.assert_allclose(out["daily"][[0, 2]], out["daily"][[1, 3]])
        self.assertAlmostEqual(out["reflection"][0], out["beam"][0])
        self.assertAlmostEqual(out["reflection"][2], out["diffuse"][2])
        self.assertAlmostEqual((out["reflection"] - out["daily"]) @ (sun * area), 0.0)

    def test_shading_along_channel(self):
        line = [[0.0, 0.0], [1.0, 0.0], [2.0, 0.0]]
        axis = shadow.distribution(line)
        np.testing.assert_allclose(axis, shadow.distribution(line[::-1]))
        np.testing.assert_allclose(shadow.distribution([line[0], line[0]]), 0)
        q = np.array([1.0, 0.0, 0.0])
        v = np.array([0.0, 1.0, 1.0])
        up = np.array([1.0, 1.0, -1.0])
        width = np.array([[4.0], [4.0], [4.0]])
        for mode, expected in [("shadow", [0, 0.5, 0]), ("rotate", [0.5, 0, 0])]:
            shaded = shadow.cross(q, v, up, width, axis[None, :], mode)
            np.testing.assert_allclose(shaded[:, 0], expected, atol=1.0e-14)

    def test_conserved_absorption(self):
        t = np.array([1, 2, 3, 86401])
        prior = np.array([3.0, 4.0, 0.0, 0.0])
        raw = np.array([[2.0, 1.0], [1.0, 2.0], [0.0, 0.0], [0.0, 0.0]])
        area = np.array([[1.0, 1.0], [2.0, 1.0], [1.0, 1.0], [0.0, 0.0]])
        for mode in redistribution.MODES:
            val, err, d = redistribution.normalize(t, raw, prior, area, mode)
            self.assertEqual(len(d), 2)
            self.assertLess(err, 1.0e-10)
            np.testing.assert_array_equal(val[2:], 0)
            if mode == "total":
                np.testing.assert_array_equal(val, raw)
            else:
                self.assertAlmostEqual(
                    (area * val).sum(), (area * prior[:, None]).sum()
                )
                if mode == "timing":
                    np.testing.assert_allclose(
                        (area * val).sum(axis=0), (area * prior[:, None]).sum(axis=0)
                    )

    def test_only_after_issue(self):
        air = SimpleNamespace(flux=lambda i, y: y)
        q = np.array([2.0, 3.0])
        updated = reflection.install(
            air, 1, 300, np.array([1, 0]), np.array([[1.0, 2.0]])
        )
        np.testing.assert_array_equal(updated.flux(1, q), q)
        np.testing.assert_array_equal(updated.flux(2, q), [4.0, 4.0])


class Bed(unittest.TestCase):
    def test_absorption(self):
        a = np.array([1.0, 1.0, 0.0, 1.0])
        v = np.array([1.0, 2.0, 1.0, 0.0])
        incoming = sedlight.interception(a, v, 100.0, np.log(2.0), 1.0)
        np.testing.assert_allclose(incoming, [25.0, 12.5, 0.0, 0.0])
        self.assertLess(sedlight.extinction(0.0), sedlight.extinction(25.0))

    def test_impulse_and_exposed_storage(self):
        new, change = sedlight.balance(
            np.array([0.0, 20.0]), np.array([100.0, 0.0]), np.array([True, False]), 300
        )
        np.testing.assert_allclose(new, [change[0], 20.0])
        self.assertTrue(0 < change[0] < 100.0)
        final, net = sedlight.balance(
            new, np.zeros(2), np.array([True, True]), sedlight.TAU
        )
        np.testing.assert_allclose(final, new / np.e)
        np.testing.assert_allclose(final - net, new)


class Wind(unittest.TestCase):
    def test_relative_air_motion(self):
        q = np.array([2.0, -2.0, 2.0, 2.0])
        projection = np.array([1.0, 1.0, 0.0, 1.0])
        keep = np.array([1, 1, 1, 0], dtype=bool)
        for mode, result in [
            ("slip", [0, 4, 8**0.5, 2]),
            ("normal", [8**0.5] * 3 + [2]),
            ("backwards", [4, 0, 8**0.5, 2]),
        ]:
            np.testing.assert_allclose(
                slip.relative(2.0, q, projection, keep, mode), result
            )
        np.testing.assert_allclose(
            slip.relative(2.0, 0.0, projection, keep, "slip"), 2.0
        )

    def test_calm_and_time_bounds(self):
        vec, valid = slip.unit_wind(np.arange(5), [1, 3], [1, -1], [0.0, 0.0])
        np.testing.assert_array_equal(valid, [False, True, False, True, False])
        np.testing.assert_array_equal(vec[:, 0], [0.0, 1.0, 0.0, -1.0, 0.0])
        wind = slip.Speed(np.array([1.0, 2.0, 3.0]), np.array([[6.0, 4.0]]), [1, 0], 1)
        self.assertEqual(wind[1], 2.0)
        np.testing.assert_array_equal(wind[2], [4.0, 6.0])


class Reach(unittest.TestCase):
    def test_shelter_limits(self):
        direction = np.array([[1.0, 0.0], [0.0, 1.0], [0.0, 0.0]])
        width = np.full((3, 2), 20.0)
        weights = np.zeros((2, shadow.BINS))
        weights[0, 0] = 1.0
        result = fetch.exposure(direction, width, weights, "fetch")
        np.testing.assert_allclose(result[:, 0], [1.0, np.exp(-1.0), 1.0])
        np.testing.assert_array_equal(result[:, 1], 1.0)
        np.testing.assert_allclose(
            fetch.exposure(direction, width, weights, "crosswise")[0, 0], np.exp(-1.0)
        )
        broad = fetch.exposure(direction, width * 100.0, weights, "fetch")
        self.assertGreater(broad[1, 0], result[1, 0])

    def test_equal_fraction_of_exchange(self):
        old = np.arange(3.0)
        air = SimpleNamespace(wind=old, other=SimpleNamespace(wind=old.copy()))
        factor = np.array([[0.25, 1.0]])
        result = fetch.install(air, factor, 1, [0, 1])
        np.testing.assert_array_equal(result.wind[2] ** 2, old[2] ** 2 * factor[0])
        np.testing.assert_array_equal(result.other.wind[2], old[2] * factor[0])
        self.assertEqual(result.other.wind[1], 1.0)

    def test_straight_and_hairpin(self):
        east = np.array([1.0, 0.0])
        np.testing.assert_allclose(
            windcells.tangents(np.array([east, east]), 2), [east, east]
        )
        np.testing.assert_allclose(
            windcells.tangents(np.array([east, -east]), 2), [east, -east]
        )
        folded = windcells.tangents(np.array([east, -east]), 3)
        np.testing.assert_allclose(folded, [east, east * 0.0, -east], atol=1e-14)

    def test_opposed_end_flows(self):
        ends = np.array([[2.0, -2.0], [2.0, 2.0]])
        q = windcells.discharge(
            ends, np.array([0, 0, 1, 1]), np.array([0.25, 0.75, 0.25, 0.75])
        )
        np.testing.assert_array_equal(q, [1.0, -1.0, 2.0, 2.0])


class ErrorSigns(unittest.TestCase):
    def test_distinct_time_groups(self):
        d = np.array([1.0, -1.0, 2.0, 1.0])
        q = np.array([0, 99, 100, 101])
        w = windbias.leverage(d, q)
        self.assertEqual(w["mean"], 1.5)
        self.assertEqual(w["tide"], 1.5)
        self.assertEqual(w["independent"], 2.5)

    def test_exact_pair_bound_by_exhaustion(self):
        q = np.array([0, 9, 101, 104, 294])
        y = np.array([12.0, 14.0, 18.0, 20.0, 25.0])
        first = y + np.array([0.0, 1.0, 2.0, -1.0, 1.0])
        second = y + np.array([-1.0, 1.0, -0.4, 1.0, 2.0])
        slope = windbias.leverage(second - first, q)

        def gain(z):
            return np.mean((second - z) ** 2 - (first - z) ** 2)

        for size in (0.05, 0.1):
            stress = [
                gain(y + size * np.array(d)[q // 100])
                for d in product([-1, 1], repeat=3)
            ]
            self.assertAlmostEqual(min(stress), gain(y) - size * slope["tide"])
            wide = [gain(y + size * np.array(d)) for d in product([-1, 1], repeat=5)]
            self.assertAlmostEqual(min(wide), gain(y) - size * slope["independent"])


class AirVectors(unittest.TestCase):
    def test_wind_from_and_angle(self):
        north = windfield.velocity(1.0, 0.0)
        west = windfield.velocity(1.0, 270.0)
        np.testing.assert_allclose(north, [0.0, -1.0])
        np.testing.assert_allclose(west, [1.0, 0.0], atol=1.0e-12)
        np.testing.assert_allclose(
            windfield.error(north, west), [1.0, 90.0, 0.0], atol=1.0e-12
        )
        np.testing.assert_allclose(windfield.error(west, -west), [2.0, 180.0, 1.0])

    def test_support_and_ties(self):
        ticks = np.array([9000, 19800])
        wind = {
            8700: (2.0, 0.0, "valid"),
            9300: (8.0, 180.0, "later"),
            20000: (0.2, 360.0, "calm"),
        }
        model = np.array([[0.0, -3.0], [1.0, 0.0]])
        x = windfield.score(wind, ticks, 0, model, model, 900, 2.0)
        self.assertEqual(x["reports"], {"valid": 1})
        self.assertEqual(x["max_offset_s"], 300)
        self.assertEqual(x["windows"]["day_1"]["sum"][0], [0.0, 0.0, 0.0])
        missing = windfield.score(wind, ticks, 0, model, model, 100, 2.0)
        self.assertEqual(missing["reports"], {})

    def test_spatial_weights(self):
        xy = np.array([[0.0, 0.0], [4.0, 0.0]])
        targets = np.array([[0.0, 0.0], [2.0, 0.0], [1.0, 0.0]])
        m = localwind.mixture(targets, xy, "localwind")
        np.testing.assert_allclose(m, [[1.0, 0.0], [0.5, 0.5], [0.9, 0.1]])
        np.testing.assert_allclose(localwind.mixture(targets, xy, "uniform"), 0.5)
        np.testing.assert_allclose(
            localwind.mixture(targets, xy, "nearest")[-1], [1.0, 0.0]
        )


class Measurements(unittest.TestCase):
    def test_density_pairs(self):
        s = np.repeat([3.0, 4.0], 4)
        t = np.repeat([16.0, 18.0], 4)
        r = density.match(s, t, {"direct": t}, 17.0, 4)
        self.assertTrue(r["actual"])
        self.assertLess(r["thermal"], 0.0)
        self.assertAlmostEqual(r["predicted"]["direct"], r["reference"])
        self.assertIsNone(density.match(s * 0.1, t, {}, 17.0, 4))

    def test_temperature_density_range(self):
        t = np.linspace(15, 16, 100)
        r = buoyancy.thermal(t, {"hold": t * 0 + 15.0, "direct": t}, 0.0, 0.1)
        self.assertLess(r["contracted"], r["density_range"])
        self.assertAlmostEqual(r["estimates"]["direct"], r["density_range"])
        self.assertEqual(r["estimates"]["hold"], 0.0)

    def test_observation_registers(self):
        d = {"distances_ft": {"temperature": 2, "ec": 5}}
        self.assertEqual(instrument.place("instrument", d), 2)
        self.assertEqual(instrument.place("sedpoint", d), 2)
        d["anchor"] = {"projected_ft": 3}
        self.assertEqual(instrument.place("instrument", d), 3)
        self.assertEqual(instrument.place("saltpoint", d), 5)
        with self.assertRaises(ValueError):
            instrument.place("bad", d)


if __name__ == "__main__":
    unittest.main()
