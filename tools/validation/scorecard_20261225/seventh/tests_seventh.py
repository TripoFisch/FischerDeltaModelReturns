"""Analytic fixtures, provenance checks and regression guards for the new replays."""

import unittest
from unittest.mock import patch

import numpy as np
import rhine

import dispersion
import flush
import front
import gates
import inlet
import lekhaven_basin
import verdict


class Pair:
    def __init__(self):
        self.s = [[1.0, 4.0, 8.0], [2.0, 8.0, 12.0]]

    def areas(self):
        return [[4.0, 4.0, 4.0], [8.0, 8.0, 8.0]]

    def salinities(self):
        return self.s

    def set_cell(self, k, a, s):
        self.s[k] = s

    def levels(self):
        return [[1.0, -2.0, -5.0, -9.0]] * 2

    def velocities(self):
        return [[0.0, 0.0, 0.0]]

    def flows(self):
        return [[0.0, 0.0, 0.0]]


class Tests(unittest.TestCase):
    def test_still_water(self):
        for level in (0.5, -0.3):
            cfg = {
                "nx": 3,
                "ny": 3,
                "depth": [4.0, 2.0, 3.0, 4.0, 5.0, 6.0, 2.0, 2.0, 3.0],
                "active": [True] * 9,
                "dx": 400.0,
                "dy": 400.0,
                "sea": [level] * 6,
                "battery": [level] * 6,
                "open": [2, 5],
                "north": [6, 7],
                "river": 0,
                "discharge": [0.0] * 6,
                "tx": [0.0] * 6,
                "ty": [0.0] * 6,
                "dt": 3,
                "dtout": 360,
                "drag": 0.0025,
                "probes": [1, 3, 4],
            }
            y, d = inlet.solve(cfg)
            self.assertTrue(np.all(y == level))
            self.assertEqual(d["storage"], 0.0)
            cfg["battery"] = [level] + [level + 0.05] * 5
            y, d = inlet.solve(cfg)
            self.assertGreater(np.max(y[:, 1]), level)
            self.assertAlmostEqual(sum(d["exchange"]), d["storage"], places=6)

    def test_inlet(self):
        a, loc = inlet.domain(8, "river")
        self.assertTrue(set(a["open"]).isdisjoint(a["north"]))
        self.assertGreater(len(a["north"]), 3)
        self.assertLess(loc[0][3], 1500)
        self.assertGreater(inlet.travel(a), 360.0)
        self.assertLess(inlet.travel(a), 1800.0)
        self.assertFalse(inlet.domain(8, "sealed")[0]["north"])

    def test_wave_gap(self):
        data = verdict.coastal()
        self.assertTrue(data["hook_dec"][verdict.KB]["passed"])
        self.assertFalse(data["hook_jan"][verdict.KB]["passed"])
        for name, event in data.items():
            if "sandy" in name:
                self.assertFalse(event[verdict.KB]["passed"])
                self.assertEqual(event[verdict.KB]["n"], 201)
                self.assertEqual(event[verdict.SA]["n"], 210)

    def test_symmetric_dispersion(self):
        for mode in ("fixed", "wake", "tide", "rms", "buoy", "wave"):
            b = Pair()
            x = np.array(b.s)
            transfer = dispersion.Spread([(400.0,), (900.0,)], [(0, 1, 650.0)], mode)
            diag = {"mixing_error": 0}
            for _ in range(3):
                transfer.apply(b, 600, diag)
            y = np.array(b.s)
            area = np.array(b.areas()) * np.array([400.0, 900.0])[:, None]
            np.testing.assert_allclose((area * x).sum(0), (area * y).sum(0))
            self.assertTrue(
                (y >= x.min(0) - 1e-12).all() and (y <= x.max(0) + 1e-12).all()
            )
            if mode in ("fixed", "wake", "wave", "buoy"):
                self.assertLess(y[1, 0], x[1, 0])
            if mode in ("tide", "rms"):
                np.testing.assert_allclose(x, y)
            b.s = [[5.0, 5.0, 5.0]] * 2
            transfer.apply(b, 600, diag)
            np.testing.assert_allclose(b.s, 5.0)

    def test_tide_clock(self):
        t = np.arange(500)
        wave = np.cos(2 * np.pi * t / 74.0)
        pair = np.array([wave, np.roll(wave, 3)])
        clocks = front.arrivals(wave, pair)
        self.assertGreater(len(clocks), 4)
        self.assertTrue(all(y - x == 3 for _, _, x, y, *_ in clocks))
        pair[0, 70] = np.nan
        self.assertEqual(len(front.arrivals(wave, pair)), len(clocks) - 1)

    def test_profile(self):
        s = ([-18.0, 0.0, 4.0], [400.0, 500.0, 500.0])
        np.testing.assert_allclose(front.profile(s, 1.0, [3.0] * 3, 7.0, True), 3.0)
        a = front.profile(s, 1.0, [1.0, 3.0, 7.0], 8.0, True)
        self.assertTrue(1 <= a[0] < a[1] < a[2] <= 8.0)

    def test_harbour_storage(self):
        for shape in ("long", "dock"):
            net, add = lekhaven_basin.layout(rhine.network, rhine.storage, shape)
            c, f, j = net(True)
            a = add(c, f, j, "local")
            self.assertAlmostEqual(a, 4085452 + 6610907, places=2)
            n = 2 if shape == "long" else 1
            self.assertAlmostEqual(sum(x[1][0] * x[3] for x in c[j : j + n]), 56363.0)
            self.assertIn((33, j), [x[:2] for x in f])

    def test_shear(self):
        b = Pair()
        incident = (np.array([0, 1]), np.array([0, 0]), np.ones(2))
        with patch.object(b, "velocities", return_value=[[1.0, 1.0, 1.0]]):
            np.testing.assert_allclose(
                flush.speed2(b, incident, "straight_counter", 900, {}), 1.0
            )
        with patch.object(b, "velocities", return_value=[[1.0, 0.0, -1.0]]):
            np.testing.assert_allclose(
                flush.speed2(b, incident, "straight_counter", 900, {}), 4.0 / 3.0
            )
            np.testing.assert_allclose(
                flush.speed2(b, incident, "energy", 900, {}), 2.0 / 3.0
            )

    def test_selection(self):
        chosen = gates.salt("bay", verdict.SELECTED)
        self.assertFalse(chosen["misses"])
        self.assertEqual(chosen["better_than_original"], 30)
        fresh = gates.salt("bay", verdict.SELECTED, True)
        self.assertEqual(fresh["misses"], ["feb26 upper original"])
        self.assertFalse(fresh["qualified"])
        self.assertEqual(fresh["pooled"]["lower"]["n"], 14706)
        self.assertEqual(fresh["better_than_original"], 35)

    def test_october_gap_and_checks(self):
        self.assertEqual(gates.read("nl_base_oct24nl")["missing"][-2:], [1441, 1441])
        self.assertFalse(gates.read("nl_wave_local_oct24nl")["scored"])
        a = gates.salt("nl", verdict.DUTCH, True)
        self.assertTrue(a["qualified"])
        self.assertEqual(a["better_than_original"], 44)
        self.assertNotIn("oct24nl", a["rows"])
        for period in ("oct23nl", "sep25"):
            _, old, new = a["rows"][period]["gradient"]["rmse"]
            self.assertLess(new, old)

    def test_failed_depth_prevents_release(self):
        self.assertEqual(
            gates.read("decisions")["preferred"],
            {"benicia": "energy", "rotterdam": "wave_local", "sandy": "unchanged"},
        )
        self.assertIn(
            "feb26 upper original", gates.salt("bay", verdict.SELECTED, True)["misses"]
        )

    def test_archive(self):
        self.assertEqual(verdict.run(), gates.read("decisions"))


if __name__ == "__main__":
    unittest.main()
