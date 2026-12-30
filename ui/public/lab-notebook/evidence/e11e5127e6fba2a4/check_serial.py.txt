"""Artificial weather fields exercise the issue gate without station archives."""

import sys
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from serial_air import Inputs, Unavailable, drive


def forecast():
    start = 1700000100
    history = start + 900 * np.arange(-671, 1)
    knots = start + 10800 * np.arange(1, 114)
    return Inputs(
        issue=start,
        cycle=start - 12 * 3600,
        released=start - 3600,
        valid_through=start + 332 * 3600,
        history_times=history,
        observed_air=np.full(672, 18.0),
        observed_dew=np.full(672, 12.0),
        weather_times=knots,
        cells=("a", "b", "c"),
        air_c=np.tile([16.0, 18.0, 20.0], (len(knots), 1)),
        history_count=672,
        oldest_age_s=0,
        youngest_age_s=0,
        history_received=start,
        weather_received=start - 1,
    )


class Weather(unittest.TestCase):
    def test_flat(self):
        w = forecast()
        for h in (24, 332, 336):
            x = drive(replace(w, valid_through=w.issue + h * 3600))
            self.assertEqual(x.missing_receipts, ())
            self.assertFalse(x.issued)
            self.assertEqual(x.persistence, 0)
            np.testing.assert_array_equal(x.t, w.issue + 900 * np.arange(1, 4 * h + 1))
            np.testing.assert_array_equal(x.air_c, 18.0)
            np.testing.assert_array_equal(x.dew_c, 12.0)

    def test_terminal_brackets(self):
        w = forecast()
        missing = w.air_c.copy()
        # Verification ends before the +333 h forecast knot. It is still
        # needed for the quarter-hour forcing at +332 h.
        missing[110] = np.nan
        with self.assertRaises(Unavailable):
            drive(replace(w, air_c=missing))
        missing[110] = 20.0
        missing[111:] = np.nan
        x = drive(replace(w, air_c=missing))
        self.assertAlmostEqual(x.air_c[-1], 18 + 2 * 2 / 3)
        self.assertEqual(len(x.t), 1328)
        self.assertEqual(x.t[-1], w.valid_through)

    def test_receipts(self):
        w = forecast()
        unknown = replace(w, history_received=None, weather_received=None)
        with self.assertRaises(Unavailable):
            drive(unknown)
        x = drive(unknown, allow_unverified_archive=True)
        self.assertEqual(x.missing_receipts, ("history", "weather"))
        self.assertFalse(x.issued)
        for reason in (
            {"history_received": w.issue + 1},
            {"weather_received": w.issue + 1},
            {"weather_received": w.released - 1},
            {"released": w.issue},
            {"issue": True},
        ):
            with self.subTest(reason=reason), self.assertRaises(Unavailable):
                drive(replace(w, **reason), allow_unverified_archive=True)

    def test_omissions(self):
        w = forecast()
        bad = w.observed_air.copy()
        bad[-2] = np.nan
        for reason in (
            {"cells": ("a", "b", " a ")},
            {"weather_times": w.weather_times[1:]},
            {"weather_times": w.weather_times - 1},
            {"history_times": w.history_times + 900},
            {"oldest_age_s": 21601},
            {"history_count": 604},
            {"observed_air": bad},
            {"observed_dew": bad},
            {"valid_through": w.issue + 86401},
        ):
            with self.subTest(reason=tuple(reason)), self.assertRaises(Unavailable):
                drive(replace(w, **reason))

    def test_persistence_and_clipping(self):
        w = forecast()
        # A +2 degree step after one day. Retention from the centered
        # sequence [-3,...,3] is (6+2+0+0+2+6)/(9+4+1+0+1+4).
        y = np.repeat(18 + np.arange(-3, 4), 96)
        a = w.air_c.copy()
        a[8:, :] += 2
        x = drive(replace(w, observed_air=y, observed_dew=np.full(672, 30.0), air_c=a))
        self.assertAlmostEqual(x.persistence, 16 / 19)
        self.assertAlmostEqual(x.air_c[27 * 4 - 1], 20)
        self.assertAlmostEqual(x.air_c[51 * 4 - 1], 19 + 16 / 19)
        np.testing.assert_array_equal(x.air_c, x.dew_c)


if __name__ == "__main__":
    unittest.main()
