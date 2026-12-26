"""Isolated hydraulic and replay regression tests."""

import unittest

import numpy as np
import rhine
import wedge
from gates import read

import sill
import survey
import transition
import verify14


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

    def test_scores(self):
        r = verify14.evaluate()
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
