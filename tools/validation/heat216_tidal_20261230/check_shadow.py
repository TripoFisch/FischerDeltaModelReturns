"""Synthetic clock, shape, rank and fallback checks for the isolated offline function."""

import sys
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from thermal_point import Donor, Section, Timing, Unsupported, estimate, physical


def sample():
    issue = 2_000_000_000
    epoch = np.arange(-671, 193)
    clock = issue + epoch * 900
    duration = clock[-1]
    l = epoch * 2 * np.pi / 96.0
    tide = epoch * 2 * np.pi / (12.4206 * 4)
    sun = np.maximum(0.0, -750.0 * np.cos(l))
    q = 4 * np.sin(tide)
    meta = Timing(
        issue, issue, issue - 36000, issue - 3600, duration, issue, issue, issue
    )
    fields = Section(
        1,
        600,
        150,
        clock,
        np.zeros(672),
        sun,
        120000.0 + 30000.0 * np.cos(tide),
        np.full(len(clock), 60000.0),
        np.column_stack([q, q * 1.1]),
        np.full(192, 17.0),
        sun[-192:] - 300,
        np.full(192, 20.0),
    )
    depth, signals = physical(fields, clock)
    history = 18 + signals[:672, 0] + (depth.mean() / 2e5) * signals[:672, 1]
    history[:95] = 18.0
    reach = replace(fields, observations_c=history)
    peers = [
        Donor(j, issue, issue - 900, issue - 1, clock[-192:], np.full(191, 0.001))
        for j in range(1, 5)
    ]
    return meta, reach, peers


class Portable(unittest.TestCase):
    def test_exclude_self_and_fallback(self):
        c, r, z = sample()
        x = estimate(c, r, z)
        self.assertEqual(x.channels_used, 3)
        self.assertFalse(x.issued)
        self.assertIsNone(x.fallback)
        np.testing.assert_array_equal(
            x.temperature_c, estimate(c, r, z[1:]).temperature_c
        )
        fallback = estimate(c, r, z[:-1])
        self.assertTrue(fallback.fallback)
        np.testing.assert_allclose(fallback.temperature_c, r.observations_c[-1])

    def test_missing_receipts(self):
        c, r, z = sample()
        late = replace(c, thermometer_received=None, input_received=None)
        z[2] = replace(z[2], received=None)
        with self.assertRaises(Unsupported):
            estimate(late, r, z)
        x = estimate(late, r, z, allow_unverified_archive=True)
        self.assertEqual(len(x.missing_receipts), 3)
        self.assertFalse(x.issued)

    def test_unknown_or_late(self):
        c, r, z = sample()
        for k in ("weather_cycle", "weather_published", "input_cutoff"):
            with self.assertRaises(Unsupported):
                estimate(replace(c, **{k: None}), r, z, allow_unverified_archive=True)
        for k in (
            "weather_published",
            "input_cutoff",
            "input_received",
            "thermometer_received",
        ):
            with self.assertRaises(Unsupported):
                estimate(
                    replace(c, **{k: c.issue + 1}), r, z, allow_unverified_archive=True
                )

    def test_observation_history(self):
        c, r, z = sample()
        for field, v in (
            ("observations_c", np.zeros(673)),
            ("observations_c", np.full(672, np.nan)),
            ("position_m", -1),
            ("clock_s", r.clock_s + 1),
            ("volume_m3", np.full(len(r.clock_s), -1)),
            ("end_flow_m3_s", np.zeros_like(r.end_flow_m3_s)),
        ):
            with self.assertRaises(Unsupported):
                estimate(c, replace(r, **{field: v}), z)
        with self.assertRaises(Unsupported):
            estimate(replace(c, cutoff=c.issue - 1), r, z)

    def test_missing_fields(self):
        c, r, z = sample()
        for field in ("net_w_m2", "solar_w_m2", "loss_w_m2_k", "water_c"):
            with self.assertRaises(Unsupported):
                estimate(c, replace(r, **{field: None}), z)
        with self.assertRaises(Unsupported):
            estimate(c, replace(r, solar_w_m2=np.zeros_like(r.solar_w_m2)), z)

    def test_duplicate_donors(self):
        c, r, z = sample()
        with self.assertRaises(Unsupported):
            estimate(c, r, z + [z[-1]])
        with self.assertRaises(Unsupported):
            estimate(c, r, [replace(z[-1], issue=c.issue - 1)])
        with self.assertRaises(Unsupported):
            estimate(c, r, [replace(z[-1], channel="1")])


if __name__ == "__main__":
    unittest.main()
