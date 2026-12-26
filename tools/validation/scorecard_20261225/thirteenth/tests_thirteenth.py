"""Numerical controls and the fixed observational checks."""

import unittest
from datetime import datetime

import numpy as np
import rhine
import wedge
from gates import read

import verify13


class Checks(unittest.TestCase):
    def test_native_controls(self):
        cells, faces, _ = wedge.lengthen(rhine.network)

        def block():
            b = rhine.NATIVE(cells, faces, 3, layers=3, dispersion=220.0)
            b.set_still(0.0, [-3.5, -6.75], [0.25, 2.0, 14.0])
            return b

        a, b = block(), block()
        for values in ([-1.0] * len(faces), [float("inf")] * len(faces), [1.0]):
            with self.assertRaises(ValueError):
                b.set_reversal_drag(values)
        for value in [-1.0, float("nan"), float("inf")]:
            with self.assertRaises(ValueError):
                b.set_dispersion_length(value)
        b.set_reversal_drag([0.002] * len(faces))
        b.set_reversal_drag([])
        b.set_dispersion_length(55.0)
        b.set_dispersion_length(220.0)
        bc = [("level", v, [-3.5, -6.75], [0.25, 2.0, 14.0]) for v in (0.2, 0.0, 0.0)]
        for obj in (a, b):
            obj.advance(600, bc, bc, (0.0, 0.0), (0.0, 0.0))
        self.assertEqual(a.salinities(), b.salinities())
        self.assertEqual(a.velocities(), b.velocities())

    def test_reversal(self):
        def speed(mode):
            return np.array(read("transect_" + mode + "_flood")["final"])[:, 14, 12]

        self.assertGreater(speed("current")[60:].min(), 0)
        self.assertLess(speed("brak10")[60:].min(), 0)

    def test_clock(self):
        s = read("nl_current_pia")
        self.assertEqual(
            datetime.fromisoformat(s["start"]).timestamp() + 600 * s["tides"][-5][0],
            datetime.fromisoformat("2023-12-22T05:40Z").timestamp(),
        )

    def test_frozen(self):
        decisions = verify13.evaluate()
        self.assertEqual(decisions, read("decisions"))
        self.assertTrue(decisions["rotterdam"]["qualified"])
        self.assertEqual(decisions["benicia"]["comparisons"], 60)
        self.assertEqual(decisions["preferred"]["benicia"], "current")
        self.assertEqual(decisions["preferred"]["sandy"], "unchanged")
