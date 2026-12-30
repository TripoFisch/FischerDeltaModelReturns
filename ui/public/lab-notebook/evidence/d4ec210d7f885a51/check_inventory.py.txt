"""Offline timing, eligibility and no-invention checks."""
from datetime import datetime, timedelta, timezone
import unittest

from inventory import clocks, drivers, summarize

UTC = timezone.utc


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.start, self.issue, self.end = clocks("2026-06")

    def test_seven_plus_fourteen_days_with_february_boundary(self):
        a, b, c = clocks("2026-02")
        self.assertEqual(b - a, timedelta(days=7))
        self.assertEqual(c - b, timedelta(days=14))
        self.assertEqual(c, datetime(2026, 3, 1, 8, tzinfo=UTC))
        self.assertEqual(summarize({"interval_minutes": 15}, [], a, c)["ticks"], 2017)

    def test_config_includes_no_validation_fields(self):
        spec = drivers()
        self.assertEqual(len(spec), 13)
        self.assertEqual(spec["11447650"]["average_h"], 25)
        self.assertEqual(spec["MRZ"]["parameter"], "gage_height")
        self.assertEqual(spec["DLC"]["interval_minutes"], 60)
        self.assertEqual({s["unit"] for s in spec.values()}, {"FEET", "CFS"})

    def test_preserve_zero_and_identify_an_unusable_streak(self):
        rows = [(self.start + timedelta(minutes=15 * i), v, "Provisional", "")
                for i, v in enumerate([0., 0., -9999., float("nan"), 2.])]
        score = summarize({"interval_minutes": 15}, rows, self.start, self.start + timedelta(hours=1))
        self.assertEqual(score["available"], 3)
        self.assertEqual(score["longest_missing"], 2)
        self.assertEqual(score["identical_adjacent"], 1)
        self.assertEqual(score["status"], {"Provisional": 3})

    def test_duplicate_and_qualifier_are_different(self):
        rows = [(self.start, 12., "Approved", ""), (self.start, 11., "Approved", ""),
                (self.start + timedelta(minutes=15), 3., "Provisional", "ESTIMATED")]
        score = summarize({"interval_minutes": 15}, rows, self.start, self.start + timedelta(minutes=15))
        self.assertEqual(score["duplicate_times"], 1)
        self.assertEqual(score["missing"], 1)
        self.assertEqual(score["flags"], {"ESTIMATED": 1})

    def test_six_minute_levels_are_not_fifteen_minute_positions(self):
        times = [(self.start + timedelta(minutes=6 * i), 1., "v", "") for i in range(11)]
        end = self.start + timedelta(hours=1)
        self.assertEqual(summarize({"interval_minutes": 6}, times, self.start, end)["available"], 11)
        score = summarize({"interval_minutes": 15}, times, self.start, end)
        self.assertEqual(score["available"], 3)
        self.assertEqual(score["missing"], 2)
        self.assertEqual(score["off_grid"], 8)

    def test_nonaligned_window_rejected(self):
        with self.assertRaises(ValueError):
            summarize({"interval_minutes": 15}, [], self.start, self.end - timedelta(minutes=1))


if __name__ == "__main__":
    unittest.main()
