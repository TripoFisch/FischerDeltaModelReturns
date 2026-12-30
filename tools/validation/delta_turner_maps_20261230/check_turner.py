"""Synthetic checks on conventions and adverse cases. No calibration data."""

from datetime import UTC, datetime
from unittest import TestCase, main

import numpy as np
import shapely as sh
from components import OMEGA, pair, screen, storage
from terrain import assign, connected


class Checks(TestCase):
    def test_amplitude_delay(self):
        t = 900 * np.arange(745)
        model = np.sin(OMEGA * (t + 45 * 60)) * 2.5 + 3
        obs = np.sin(OMEGA * t) + 100
        m = pair(model, obs)
        self.assertAlmostEqual(m["delay_minutes"], -45)
        self.assertAlmostEqual(m["model_amplitude"], 2.5)
        self.assertAlmostEqual(m["measured_amplitude"], 1)
        obs[:190] = np.nan
        self.assertNotIn("delay_minutes", pair(model, obs))

    def test_storage_direction(self):
        t = 900 * np.arange(745)
        z = np.cos(t * OMEGA) * 0.3
        q = np.zeros(len(z))
        extra = 0.3 * OMEGA * 400000 * np.sin(t * OMEGA)
        m = storage(q, extra, z)
        self.assertAlmostEqual(m["extra_storage_angle_deg"], 0)
        self.assertAlmostEqual(m["synchronous_area_scale_m2"], 400000)
        self.assertAlmostEqual(
            abs(storage(q, -extra, z)["extra_storage_angle_deg"]), 180
        )

    def test_clock_and_codes(self):
        start = int(datetime(2026, 9, 4, 8, tzinfo=UTC).timestamp())
        clock = start + 900 * np.arange(6)
        a = {
            "stationId": "TRN",
            "durCode": "E",
            "date": "2026-9-4 00:00",
            "SENSOR_NUM": 20,
            "dataFlag": " ",
            "value": -10,
            "units": "CFS",
        }
        rows = [
            a,
            {**a, "date": "2026-9-4 00:15", "value": -9999},
            {**a, "date": "2026-9-4 00:30", "dataFlag": "Q"},
        ]
        values, c = screen(rows, clock)
        self.assertAlmostEqual(values["TRN", 20][0], -0.28316846592)
        self.assertEqual(c["flagged"], 1)
        self.assertEqual(c["invalid"], 1)
        with self.assertRaises(ValueError):
            screen([a, a], clock)

    def test_keep_levee(self):
        x = np.arange(6) * 10
        y = x[::-1]
        low = np.ones((6, 6), bool)
        low[:, 2] = False
        river = np.zeros_like(low)
        river[:, 4:] = True
        point = sh.Point(11, 12)
        a, _ = connected(low, x, y, point)
        b, _ = connected(low, x, y, point, river)
        self.assertFalse((a & b).any())
        self.assertEqual(int(b.sum()), 18)

    def test_open_bank_is_not_an_island(self):
        from mouths import holes

        wet = np.ones((21, 21), bool)
        wet[5:15, 5:15] = False
        j = np.arange(21)
        i = np.full(21, 10)
        found = holes(wet, i, j, 10)
        self.assertEqual(found["islands"], 1)
        self.assertEqual(found["areas_m2"], [10000])
        self.assertEqual(found["island_crossing_m"], 100)
        wet[:6, 10] = False
        self.assertEqual(holes(wet, i, j, 10)["islands"], 0)

    def test_exclusive_allocation(self):
        axes = {
            172: sh.LineString([(0, 50), (50, 50)]),
            173: sh.LineString([(0, 0), (50, 0)]),
        }
        x = np.arange(6) * 10
        a, _, inside = assign(x, x[::-1], axes)
        self.assertTrue((a[:3] == 172).all())
        self.assertTrue((a[3:] == 173).all())
        self.assertFalse(inside[0, -1])
        self.assertTrue(inside[0, 0])


if __name__ == "__main__":
    main()
