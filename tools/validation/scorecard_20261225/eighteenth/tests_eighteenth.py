"""Isolated hydraulic and replay regression tests."""

import unittest

import numpy as np
import rhine
import sill
import survey
import transition
import wedge
from gates import read

import verify18


class Checks(unittest.TestCase):
    def test_transition(self):
        h = np.full((6, 1441), 18.0 * 554)
        for scheme in ("cycle", "column", "skin", "lower"):
            for value, expected in [(16.0, 55.0), (18.5, 247.5), (21.0, 440.0)]:
                h[:] = value * 554
                _, x = transition.response(h, scheme + "-4-17-20")
                np.testing.assert_allclose(x, expected)
            h[:] = 14 * 554
            h[:, 620:] = 24 * 554
            _, x = transition.response(h, scheme + "-4-17-20")
            np.testing.assert_allclose(x[:620], 55.0)
            self.assertTrue(np.all(np.diff(x) >= 0))
            self.assertLess(max(np.diff(x)), 7)
            self.assertEqual(x[-1], 440.0)

    def test_sill_datum(self):
        a = survey.profiles()
        self.assertEqual(a.shape, (7, 20, 480))
        z = sill.crests("survey-1")
        self.assertAlmostEqual(z[24], -12.65, places=2)
        self.assertTrue(-16.4 < z[22] < -16.3)
        for v in a:
            levels, width, perimeter, dx = sill.section(v, "mean")
            self.assertTrue(np.all(np.diff(width) >= 0))
            self.assertEqual(width[0], 0)
            self.assertTrue(np.all(np.diff(levels) > 0))
            self.assertEqual(dx, 2000)
            self.assertTrue(np.all(np.diff(perimeter) > 0))

    def test_validation(self):
        cells, faces, _ = wedge.lengthen(rhine.network)
        b = rhine.NATIVE(cells, faces, 3, layers=3)
        for z in [[None], [float("inf")] * len(faces), [float("nan")] * len(faces)]:
            with self.assertRaises(ValueError):
                b.set_face_crests(z)
        b.set_face_crests([None] * len(faces))
        b.set_face_crests([])

    def test_returning(self):
        from returning import ramps

        h = np.full((6, 1441), 15.0 * 554)
        h[4, 660:] = 24.0 * 554
        _, a = ramps(h, "spinmix200-2200")
        self.assertEqual(a[659], 55.0)
        self.assertEqual(a[-1], 2640.0)
        h[4, 920:] = 12.0 * 554
        _, b = ramps(h, "spinmix200-2200")
        np.testing.assert_array_equal(a[:920], b[:920])
        self.assertEqual(b[-1], 55.0)
        h[4, :300] = 24.0 * 554
        _, c = ramps(h, "spinmix200-2200")
        np.testing.assert_array_equal(c, np.full(1441, 440.0))

    def test_apertures(self):
        from openings import tables

        cells, faces, _ = wedge.lengthen(rhine.network)
        b = rhine.NATIVE(cells, faces, 3, layers=3)
        for mode in ("pair-all", "throat-all", "series-all", "bottleneck-all"):
            c = tables(mode)
            self.assertEqual(list(c), list(range(20, 26)))
            for i, (z, w) in c.items():
                self.assertTrue(np.all(np.diff(z) > 0))
                self.assertTrue(np.all(np.diff(w) >= 0))
                b.set_face_opening(i, z, w)
                b.set_face_opening(i, [], [])
        for z, w in (
            ([0.0, 0.0], [1.0, 2.0]),
            ([0.0, 2.0], [-1.0, 0.0]),
            ([0.0, 1.0], [1.0]),
        ):
            with self.assertRaises(ValueError):
                b.set_face_opening(0, z, w)

    def test_ebb(self):
        import residual

        x = np.zeros((6, 1441))
        x[0, 300:600] = 1.0
        x[0, 600:900] = 0.825
        f = residual.weight(x, "ebb")
        np.testing.assert_allclose(f[300:306], 1.0)
        np.testing.assert_allclose(f[600:606], 0.5)
        np.testing.assert_allclose(f[900:906], 0.0)
        _, length = residual.adjusted(
            x, "ebb-50", lambda h, m: (None, np.full(1441, 2640.0))
        )
        self.assertEqual(length[900], 1540.0)
        x[0, 1000:] = 2.0
        np.testing.assert_array_equal(f[:1000], residual.weight(x, "ebb")[:1000])
        for v in (55.0, 440.0):
            _, l = residual.adjusted(
                x, "ebb-50", lambda h, m, v=v: (None, np.full(1441, v))
            )
            np.testing.assert_array_equal(l, np.full(1441, v))

    def test_exchange(self):
        from exchange16 import rotate

        for v in (0.0, 1.0, 1e5):
            a, s = [150.0, 100.0, 50.0], [1.0, 2.0, 4.0]
            old = np.dot(a, s)
            rotate(a, s, 0, 2, v)
            self.assertAlmostEqual(old, np.dot(a, s))
            self.assertEqual(s[1], 2.0)
            self.assertLessEqual(s[0], s[2] + 1e-12)
            self.assertGreaterEqual(s[0], 1.0)
            self.assertLessEqual(s[2], 4.0)
        self.assertAlmostEqual(s[0], 1.75)
        self.assertAlmostEqual(s[2], 1.75)

    def test_shelf(self):
        from shelf16 import offshore

        cfg = {
            "nx": 2,
            "open": [0, 1, 3],
            "dx": 10.0,
            "dy": 10.0,
            "depth": [2.0] * 4,
            "sea": [0.0] * 3,
            "tx": [0.0, 0.1, 0.1],
            "ty": [0.0, 0.2, 0.2],
            "dtout": 1.0,
        }
        a, d = offshore(cfg, {"field": None}, "steady")
        np.testing.assert_allclose(a[1], [0.0, 0.5 / 9.81, 1.5 / 9.81])
        self.assertEqual(d["corner"][1], a[1][1])
        b, _ = offshore(cfg, {"field": None}, "shelf")
        self.assertTrue(0.0 < b[1][-1] < b[2][-1] < a[2][-1])
        c, _ = offshore(cfg, {"field": None}, "air")
        np.testing.assert_allclose(c, 0.0)

    def test_collapsing_column(self):
        from thin16 import experiment, solve

        for p in ("feb22nl", "dec24nl"):
            with self.assertRaises(ValueError):
                experiment(p)
        h = np.array([[8.0, x, 8.0] for x in (1e-2, 1e-4, 1e-6, 1e-8)])
        a = h * 200.0
        s = np.tile([1.0, 3.0, 5.0], (len(h), 1))
        y = solve(a, s, h, np.ones(len(h)), 600.0)
        np.testing.assert_allclose((a * s).sum(1), (a * y).sum(1), rtol=1e-13)
        np.testing.assert_allclose(y[-1], y[-2], rtol=1e-6)
        self.assertTrue(np.all((y[:, 0] > 1.0) & (y[:, 2] < 5.0)))
        np.testing.assert_allclose(solve(a, s, h, np.zeros(len(h)), 600.0), s)

    def test_middle(self):
        from layer17 import restore

        a = np.array(
            [[10.0, 0.01, 9.99], [1.0, 0.01, 18.99], [10.0, 5.0, 5.0], [0.0, 0.0, 0.0]]
        )
        s = np.tile([1.0, 6.0, 8.0], (4, 1))
        b, v = restore(a, s, 0.2 * a.sum(1), np.full(len(a), 0.5))
        np.testing.assert_allclose(a.sum(1), b.sum(1))
        np.testing.assert_allclose((a * s).sum(1), (b * v).sum(1))
        self.assertAlmostEqual(b[0, 1], 4.0)
        self.assertAlmostEqual(b[1, 0], 0.55)
        self.assertTrue(((v >= 1.0) & (v <= 8.0)).all())
        np.testing.assert_array_equal(b[2:], a[2:])
        np.testing.assert_array_equal(restore(a, s, np.zeros(4), np.full(4, 0.5))[0], a)

    def test_separate_throats(self):
        from exchange17 import build

        east = build("free")
        self.assertEqual(set(east), {23, 24, 25})
        for name in ("only2", "flank.5", "flank.11"):
            tested = build(name)
            self.assertEqual(set(tested) - set(east), {22})
            for k in east:
                self.assertEqual(tested[k], east[k])
            x, y = tested[22]
            self.assertTrue(np.all(np.diff(x) > 0) and np.all(np.diff(y) >= 0))

    def test_wetted_area(self):
        from layer18 import integral

        z = [-3.0, -1.0, 0.0]
        w = [0.0, 4.0, 6.0]
        np.testing.assert_allclose(
            integral(np.array([-3.0, -2.0, -1.0, 0.0, 1.0]), z, w),
            [0.0, 1.0, 4.0, 9.0, 15.0],
        )

    def test_continuity_and_inventory(self):
        from layer18 import ramp

        for shape in ("linear", "quad", "cos"):
            for u, b in ((1.0, 1.0), (7.0, 2.0), (2.0, 7.0)):

                def f(d, u=u, b=b, shape=shape):
                    return ramp(d, u, b, shape)

                self.assertAlmostEqual(
                    200.0 + 500.0 * f(0.0), 700.0 + 500.0 * f(-1e-12)
                )
                x = (np.arange(4096) + 0.5) / 4096
                self.assertAlmostEqual(u * f(u * x).mean() + b * f(-b * x).mean(), 0.0)
                self.assertEqual(f(-b), 0.0)
                self.assertEqual(f(u), 0.0)
                self.assertEqual(ramp(0.0, u, 0.0, shape), 0.0)

    def test_sensor_bounds(self):
        from layer18 import column, reconstruct
        from period18 import NEW, OLD

        for p in OLD["nl"] + NEW["nl"]:
            _, m, _ = reconstruct(p, "plumeasym-800")
            _, _, _, salt, _, _, _, _, _, old, _ = column(p)
            self.assertTrue(
                np.all(m >= np.minimum(old, salt.min(1)[:, None] * 554) - 1e-8), p
            )
            self.assertTrue(
                np.all(m <= np.maximum(old, salt.max(1)[:, None] * 554) + 1e-8), p
            )
            np.testing.assert_array_equal(reconstruct(p, "all-0")[1], old)

    def test_scores(self):
        r = verify18.evaluate()
        self.assertEqual(read("decisions"), r)
        self.assertEqual(r["rotterdam"]["comparisons"], 76)
        self.assertEqual(r["benicia"]["comparisons"], 60)
        for k in ("bias", "rmse"):
            for j, m in enumerate(("control", "trial")):
                self.assertAlmostEqual(
                    r["benicia_final_day"][m][k],
                    r["benicia"]["evacuation"]["day"][k][j],
                )
        self.assertEqual(sum(len(z["nested"]) for z in r["sandy"].values()), 9)
        self.assertTrue(
            all(
                not v["passed"]
                for k, z in r["sandy"].items()
                if "sandy" in k
                for v in z["nested"].values()
            )
        )
