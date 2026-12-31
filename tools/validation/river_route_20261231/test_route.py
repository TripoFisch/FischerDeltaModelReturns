"""Synthetic forcing, cutoff and routing checks for the Feather replay."""
import unittest
import numpy as np
from offset import alternatives
from pairs import interpolate
from replay import profiles, past, NOW, CLOCK, SITES, CODES, DAY, H, geometry, route


class RiverChecks(unittest.TestCase):
    def test_brackets_and_gaps(self):
        self.assertEqual(interpolate([0, H], [1., 5.], 900, -1), 2.)
        self.assertIsNone(interpolate([0, 2*H], [1., 5.], 900, -1))
        self.assertIsNone(interpolate([0, H], [1., 5.], 900, 0))
        self.assertIsNone(interpolate([0, H], [1., 5.], H+300, -1))

    def test_freshness(self):
        times = np.arange(-48, -1) * H
        records = {k: (times, np.full(len(times), 20.)) for k in SITES}
        self.assertIsNotNone(past(records, 0, 0)[0])
        records["THA"] = times[:-7], np.full(len(times)-7, 20.)
        self.assertIsNone(past(records, 0, 0)[0])
        records["THA"] = times+3*H, np.full(len(times), 20.)
        self.assertIsNone(past(records, 0, 0)[0])

    def test_station_and_routing(self):
        times = list(range(-5*DAY, 10*DAY+1, H))
        flow = [13. if t < 2*DAY else 28. for t in times]
        signal = {k:(times, flow) for k in CODES.values()}
        source = {k:np.full(len(CLOCK), 16.) for k in SITES}
        products = profiles(source, signal, 0)["GRL"]
        self.assertEqual(products["change"][NOW+96], 16.)
        self.assertEqual(products["join"][NOW+96], 13.)
        self.assertEqual(products["change"][NOW+192], 28.)
        self.assertEqual(products["change"][-1], 28.)
        series = [(t, 1.) for t in range(H, 14*DAY+1, H)]
        grid = [(t, 1., flow[times.index(t)]) for t,_ in series if t <= 10*DAY]
        row = dict(issue=0, held=16., issued=-DAY, grid=grid, long=series, published_hold=16.)
        candidates, _ = alternatives(row, [], times, flow, True)
        for dst in ("change","join"):
            np.testing.assert_allclose(products[dst][NOW+4::4], [r[1][dst] for r in candidates])

    def test_holdout(self):
        fields = {k:np.full(len(CLOCK), 16.) for k in SITES}
        a = route(0, fields, geometry(), 1., False)
        fields["FSB"][:] = 1000.
        b = route(0, fields, geometry(), 1., False)
        np.testing.assert_array_equal(a, b)
        np.testing.assert_allclose(a[:,2], 32.)


if __name__ == "__main__":
    unittest.main()
