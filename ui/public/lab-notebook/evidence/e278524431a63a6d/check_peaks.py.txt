"""Closed-form synthetic controls on event eligibility and thermometer response."""

import unittest
from types import SimpleNamespace

import numpy as np
from changepeaks import transitions
from changewaves import alternatives


class Checks(unittest.TestCase):
    def test_amplitude_and_clock(self):
        # Ten complete days including two equal cooling spikes.
        lead = 3600 * np.arange(1, 241)
        day = (lead - 1) // 86400 + 1
        y = 18.0 - (day >= 4) * 2.0 - (day >= 8) * 2.0
        late = 18.0 - (day >= 6) * 1.0
        event = transitions(y, lead, np.vstack([np.full(len(y), 15.0), y, late]))
        self.assertEqual(event["observed_day"], 4)
        self.assertEqual(event["type"], -1)
        self.assertEqual(event["timing"], [0, 2])
        self.assertEqual(event["within"], [1, 0])
        self.assertEqual(event["coincident"], [2, 0, 2])
        self.assertEqual(event["magnitude"], [2, 0, 1])
        self.assertEqual(event["sign"], [0, 1, 0])

    def test_eligibility(self):
        # A daily transition needs both endpoints for 18 distinct hours.
        lead = np.arange(1, 8 * 96 + 1) * 900
        temp = lead * 0.000001
        valid = ((lead - 1) // 3600) % 24 < 18
        invalid = ((lead - 1) // 3600) % 24 < 17

        def event(t):
            return transitions(
                temp[t], lead[t], np.vstack([np.zeros(t.sum()), temp[t]])
            )

        self.assertEqual(event(valid)["support"], [(i, 18, 72) for i in range(2, 9)])
        self.assertIsNone(event(invalid))

    def test_balance(self):
        n = 240
        water = np.full(n, 17.0)
        reach = SimpleNamespace(
            water_c=water,
            volume_m3=np.full(n, 3.0),
            area_m2=np.ones(n),
            net_w_m2=np.full(n, -20.0),
        )
        source = water + 2
        fast, flux, tide = alternatives(source, reach)
        np.testing.assert_allclose(fast, source)
        np.testing.assert_allclose(tide, source)
        np.testing.assert_allclose(flux[96:], water[96:])
        reach.net_w_m2[::2] *= -1
        np.testing.assert_allclose(alternatives(source, reach)[1][96:], source[96:])


if __name__ == "__main__":
    unittest.main()
