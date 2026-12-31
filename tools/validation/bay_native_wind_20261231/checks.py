"""Deterministic negative and limiting cases without any remote downloads."""
import unittest

import numpy as np

from gfs import GFS, checked_index
from weather import WindGrid, tails


class TestForecast(unittest.TestCase):
    def test_only_the_requested_issue_and_two_components(self):
        sample = (
            b"1:0:d=2026123018:UGRD:10 m above ground:12 hour fcst:\n"
            b"2:30:d=2026123018:VGRD:10 m above ground:12 hour fcst:\n"
            b"3:70:d=2026123018:TMP:surface:12 hour fcst:\n"
        )
        self.assertEqual(checked_index(sample, GFS, 12), (0, 30, 70))
        for invalid in (sample.replace(b"VGRD", b"UGRD"), sample.replace(b"10 m", b"80 m"),
                        sample.replace(b"2026123018", b"2026123012"), sample.split(b"3:")[0]):
            with self.assertRaises(ValueError):
                checked_index(invalid, GFS, 12)

    def test_hourly_vectors_and_no_extrapolation(self):
        grid = WindGrid.__new__(WindGrid)
        grid.origin = 0
        grid.knots = np.array([0, 10800])
        grid.x = np.array([237., 237.25])
        grid.y = np.array([38., 37.75])
        grid.values = np.arange(16.).reshape(2, 2, 2, 2)
        result = grid.points([-122.875], [37.875], np.array([0., 3600., 10800.]))
        np.testing.assert_allclose(result[:, 0], [[3., 4.], [3.+8./3., 4.+8./3.], [11., 12.]])
        with self.assertRaises(ValueError):
            grid.points([-122.875], [37.875], np.array([10801]))
        with self.assertRaises(ValueError):
            grid.points([-123.1], [37.875], np.array([0]))

    def test_no_missing_wind_or_changes_to_source(self):
        held = np.ones((2, 3, 2))
        raw = np.zeros((6, 3, 2))
        out = tails(1, held, raw)
        self.assertEqual(out["direct"].shape, (4, 3, 2))
        np.testing.assert_array_equal(out["direct"], 0.)
        np.testing.assert_allclose(out["bridge"][0], np.exp(-1./3.))
        np.testing.assert_array_equal(held, 1.)
        raw[-1, -1, 0] = np.nan
        with self.assertRaises(ValueError):
            tails(1, held, raw)


if __name__ == "__main__":
    unittest.main()
