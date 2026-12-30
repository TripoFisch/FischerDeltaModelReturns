"""Synthetic invariants on issue clocks, offsets and replacement limits."""

import unittest
from datetime import UTC, datetime
from unittest.mock import patch

import numpy as np
from contrast import adjust
from receipts import clocks
from shares import share


class Checks(unittest.TestCase):
    def setUp(self):
        self.h = np.arange(-99, 1) * 0.25
        self.t = np.arange(1, 201) * 0.25
        self.sim = 12.0 + np.zeros_like(self.t)

    def test_short_or_stale(self):
        for h in (self.h[-79:], self.h[:-5], self.h[:0]):
            out, val = adjust(h, np.ones_like(h), 14.0, self.t, self.sim, self.sim)
            self.assertIsNone(val)
            for v in out.values():
                np.testing.assert_array_equal(v, self.sim)

    def test_refuse_future(self):
        with self.assertRaises(AssertionError):
            adjust(self.h + 0.25, self.h, 11.0, self.t, self.sim, self.sim)

    def test_mean_and_trend(self):
        result, b = adjust(self.h, 1.0 + self.h * 0.1, 13.0, self.t, self.sim, np.zeros_like(self.t))
        np.testing.assert_allclose(result["cycles"], result["local"])
        np.testing.assert_allclose(result["moving"][99:], self.sim[99:])
        np.testing.assert_allclose(result["local"][99:], self.sim[99:] + b)

    def test_constant_heat(self):
        for memory in (-0.1, 0.0, 0.1, 1.0, 1.1):
            out, _ = adjust(self.h, np.ones_like(self.h), 13.0, self.t, self.sim, self.sim * 0.0 + memory)
            np.testing.assert_allclose(out["moving"][99:], 12.0 + np.clip(memory, 0, 1))

    def test_complete_replacement(self):
        z = self.sim[:100] - 1.0
        result, notes = share(self.t * 3600, z, self.sim, self.sim + 1.0, self.sim * 0.0, self.sim * 0.0)
        np.testing.assert_allclose(result["partition"][99:], 13.0)
        np.testing.assert_allclose(result["trend"][99:], 11.0)
        self.assertEqual(notes["n_clip"], 0)

    def test_retained_and_dissipated(self):
        z = self.sim[:100] - 1.0
        water = np.ones_like(self.sim)
        result, _ = share(self.t * 3600, z, self.sim, self.sim + 1.0, water, self.sim * 0.0)
        np.testing.assert_allclose(result["partition"], result["trend"])
        np.testing.assert_allclose(result["water"], result["trend"])

    def test_after_issue_weather(self):
        t = datetime.fromtimestamp(0, UTC).isoformat()
        packet = {"issue": 0, "cycle": 0, "driver_sha256": "abc"}
        receipt = {"issue": t, "cycle": t, "latest_noaa": t, "latest_surface": t, "driver_digest": "abc"}
        early = {
            "issue": 0,
            "restart": -10,
            "warm_start": -20,
            "donors": {"a": {"difference": 0.1, "n": 1, "last": -10}},
        }
        with patch("receipts.readings", return_value={-10: (11.0, 1)}):
            self.assertEqual(clocks(None, early, packet, receipt)["by_site"]["a"]["by_issue"], 0)
            receipt["latest_noaa"] = datetime.fromtimestamp(1, UTC).isoformat()
            with self.assertRaises(AssertionError):
                clocks(None, early, packet, receipt)


if __name__ == "__main__":
    unittest.main()
