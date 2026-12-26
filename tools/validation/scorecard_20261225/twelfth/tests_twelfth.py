"""Geometry, conservation, wave moments and offline promotion checks."""

import unittest

import numpy as np
import rhine
import wedge
from gates import read
from tests_eleventh import Columns

import oude
import secondrise
import verify12


class Checks(unittest.TestCase):
    def test_loop(self):
        for kind in ("loop", "sea"):
            cells, faces, _ = wedge.lengthen(rhine.network)
            n = oude.mapping(cells, faces, {kind})
            self.assertAlmostEqual(sum(c[-1] for c in cells[60:]), 20482.8, 2)
            self.assertEqual(faces[-1][:2], (len(cells) - 1, 58))
            self.assertEqual(faces[-n - 1][:2], (0 if kind == "loop" else -4, 60))
            self.assertEqual(
                [f[1] for f in faces[-n - 1 : -1]], list(range(60, 60 + n))
            )
            for i, edge in enumerate(faces[-n - 1 :], start=len(faces) - n - 1):
                self.assertGreater(edge[2], 0)
                if edge[-1] >= 0:
                    self.assertEqual(faces[edge[-1]][-2], i)

    def test_budget(self):
        from recovery import layer_grid

        for sign in [1, -1]:
            b = Columns([[3, 6, 1]] * 29, [[1, 8, 20]] * 29)
            b.flows = lambda sign=sign: np.full((30, 3), sign)
            mass = (b.a * b.s).sum(1)
            target = np.tile([7.0, 3.0], (29, 1))
            step = secondrise.grid({"push", "sill"}, layer_grid, {"span"})
            step(b, target, 900, region=slice(18, 29))
            np.testing.assert_allclose(b.a.sum(1), 10)
            np.testing.assert_allclose((b.a * b.s).sum(1), mass)
            self.assertEqual(b.a[18, 2], 1 if sign > 0 else 3)
            self.assertEqual(b.a[20, 2], 3)

    def test_openings(self):
        from datetime import datetime

        def sample(utc):
            return oude.apertures(datetime.fromisoformat(utc).timestamp())

        self.assertEqual(sample("2023-12-21T19:10:00Z"), {5: 1.0, 87: 1.0})
        self.assertEqual(sample("2023-12-21T19:40:00Z"), {5: 1.0, 87: 0.01})
        self.assertEqual(sample("2023-12-21T20:30:00Z"), {5: 0.01, 87: 0.01})
        self.assertEqual(sample("2023-12-22T03:00:00Z"), {5: 1.0, 87: 1.0})
        self.assertEqual(sample("2025-04-21T20:30:00Z"), {5: 1.0, 87: 1.0})

    def test_archive(self):
        self.assertEqual(verify12.evaluate(), read("decisions"))
