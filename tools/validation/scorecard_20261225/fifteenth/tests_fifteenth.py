"""Isolated hydraulic and replay regression tests."""

import unittest

import numpy as np
import rhine
import sill
import survey
import transition
import wedge
from gates import read

import verify15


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

    def test_scores(self):
        r = verify15.evaluate()
        self.assertEqual(read("decisions"), r)
        self.assertEqual(r["rotterdam"]["comparisons"], 76)
        self.assertEqual(r["benicia"]["comparisons"], 60)
        self.assertEqual(sum(len(z["nested"]) for z in r["sandy"].values()), 9)
        self.assertTrue(
            all(
                not v["passed"]
                for k, z in r["sandy"].items()
                if "sandy" in k
                for v in z["nested"].values()
            )
        )
