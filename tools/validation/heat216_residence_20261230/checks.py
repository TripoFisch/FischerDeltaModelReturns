"""Small deterministic guards without private data or a hydraulic replay."""

import sqlite3
import unittest

import numpy as np
from donorheat import aggregate, innovation
from fdmr_plugins.river_routing import heat
from liberty import pairs
from pondchannels import matched
from pondflux import advance
from pondlayers import mix, redistribute
from pondmemory import remove
from ponds import invert
from pondsites import unmatched
from rritemp import screening
from thermdecay import decompose, survival
from thermfront import forecast
from thermpulse import integrate
from thermreceipt import altered


class Inventory(unittest.TestCase):
    def test_curve(self):
        parts = (
            np.array([0.0, 1.0, 2.0]),
            np.array([2.0, 4.0, 4.0]),
            np.array([0.0, 3.0, 7.0]),
        )
        np.testing.assert_allclose(
            invert(np.array([0.0, 1.25, 3.0, 7.0, 8.0]), parts),
            [0.0, 3.0, 4.0, 4.0, 0.0],
        )

    def test_flux_ledger(self):
        temp = np.array([20.0, 21.0, 22.0])
        v = np.array([10.0, 0.0, 12.0])
        area = np.array([1.0, 2.0, 0.0])
        gain, stored, n = advance(
            temp, v, area, 300.0, lambda t: np.full_like(t, 100.0)
        )
        self.assertEqual(n, 1)
        np.testing.assert_allclose(gain, [30000.0, 0.0, 0.0])
        np.testing.assert_allclose(heat.RHO_CP * stored, gain)
        np.testing.assert_array_equal(temp[1:], [21.0, 22.0])

    def test_turnover(self):
        retained, export = remove(
            np.array([30.0, -20.0]),
            np.array([100.0, 200.0]),
            np.array([5.0, 5.0]),
            10.0,
        )
        np.testing.assert_allclose(retained, [15.0, -15.0])
        np.testing.assert_allclose(retained + export, [30.0, -20.0])
        with self.assertRaises(ValueError):
            remove(np.ones(1), np.ones(1), np.ones(1), 2.0)

    def test_layers(self):
        a = np.ones(3)
        b = np.array([1.0, 1.0, 0.0])
        H, inverted, n = mix(
            np.array([20.0, 10.0, 15.0]), np.array([10.0, 20.0, 15.0]), a, b, 0.5
        )
        self.assertEqual((inverted, n), (1, 2))
        np.testing.assert_allclose(H, [2.5, 0.0, 0.0])
        np.testing.assert_allclose(
            redistribute(H, (a, b), (a * 0.5, b)), [1.25, 0.0, 0.0]
        )

    def test_open_rings(self):
        edges = [[(0, 0), (1, 0)], [(1, 0), (1, 1)], [(1, 1), (0, 0)]]
        self.assertEqual(unmatched(edges), 0)
        self.assertEqual(unmatched(edges[:2]), 2)


class Observations(unittest.TestCase):
    def test_sparse_intervals(self):
        t = np.array([0, 900, 86400, 87300, 88200])
        first, last = pairs(t)
        self.assertEqual(list(zip(first, last, strict=True)), [(0, 2), (1, 3)])
        r = screening(t, np.array([12.0, 20.0, 12.0, 15.0, 12.0]))
        self.assertEqual(r["spikes"], 1)
        self.assertEqual(r["hour_jumps"], 0)

    def test_exact_hold(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE series(id INTEGER,site TEXT,source TEXT,parameter TEXT,unit TEXT);
            CREATE TABLE obs(series_id INTEGER,t INTEGER,value REAL,qualifier TEXT,fetched_at INTEGER);
            INSERT INTO series VALUES(1,'X','cdec','water_temperature','degC');
            INSERT INTO obs VALUES(1,0,15,'',86400);
            INSERT INTO obs VALUES(1,3600,17,'',86400);
        """)
        t = 900 * np.arange(1, 769)
        db.executemany(
            "INSERT INTO obs VALUES(1,?,20,'',980000)", [(int(x),) for x in t]
        )
        report, usable = matched(db, "X", 0, t)
        self.assertEqual(report["lag_s"], 0)
        index, _, held = usable
        self.assertNotIn(3, index)
        self.assertEqual(len(held), len(t) - 1)
        np.testing.assert_array_equal(held, np.full(len(index), 15.0))

    def test_consistency(self):
        y = [1.0, -1.0, 3.0, 1.0]
        self.assertEqual(innovation(y, "donorheat"), 1 / 3)
        self.assertEqual(innovation(y, "uniformreach"), 1.0)
        self.assertEqual(innovation([0.0, 0.0], "donorheat"), 0.0)
        np.testing.assert_allclose(
            aggregate([-3600, -2700, -1800, 0], 0, y), [1.0, 1.0]
        )


class Transfer(unittest.TestCase):
    def test_clock(self):
        t = np.arange(192) / 96 + 15.0
        values = {-3600 * i: 14.0 for i in range(24)}
        out, ok = forecast(t, [t, t, t], values, 0)
        self.assertTrue(ok)
        for k in ("half", "shared", "local"):
            np.testing.assert_allclose(out[k], t - 1.0)
        with self.assertRaises(AssertionError):
            forecast(t, [t, t, t], {900: 14.0}, 0)

    def test_damping(self):
        x = np.ones(120)
        f = survival(20 * x, 2 * x)
        self.assertEqual(f[0], 1.0)
        self.assertTrue(np.all(np.diff(f) < 0))
        np.testing.assert_allclose(integrate(x, f), f)
        np.testing.assert_allclose(integrate(f, x), f)
        pred = {"routine": 15 * x, "channel": 14 * x, "hold": 15 * x}
        a = decompose(pred, f)
        np.testing.assert_allclose(a["damped"], a["initial"])
        np.testing.assert_allclose(a["permanent"], 15 * x)
        target, fields = altered({**pred, **a}, f, 15 * x, 15.0, 0.1)
        np.testing.assert_allclose(target, fields["hold"])
        np.testing.assert_allclose(fields["channel"], 14 * x)
        np.testing.assert_allclose(fields["point"], 14 * x + 1.1 * f)


if __name__ == "__main__":
    unittest.main()
