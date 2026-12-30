"""Focused synthetic tests. No archives, forecasts or network calls needed."""

import sqlite3
import unittest
from types import SimpleNamespace

import numpy as np
from fdmr_plugins.transport import Network, Transport
from memory import GROUPS, RHO_CP, SITES, STEP, donor, initialize, readings
from network import FOLDS, HISTORY, adjust, anchors_for, connections, infer
from scipy.sparse import csr_matrix


def line():
    net = Network(4, [0, 1, 2], [1, 2, 3], [500.0, 500.0, 500.0], [0.0, 0.0, 0.0], pools=1, openings=[(0, 1)])
    tr = Transport(net, np.array([10.0, 20.0, 30.0]), np.array([40.0]), conc=15.0)
    # Two equal and opposite discharges, one beforehand and one later that must be ignored.
    flow = np.ones((4, 3, 2))
    flow[2] *= -1
    flow[[0, 3]] = 9000.0
    water = SimpleNamespace(dt=HISTORY / 2, flow=flow, opening_flow=np.array([[42.0], [1.0], [-1.0], [12.0]]))
    return net, tr, water


class TemperatureHistory(unittest.TestCase):
    def test_valid_time_unit_and_flags(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE series(id,source,site,parameter,unit);
            CREATE TABLE obs(series_id,t,value,qualifier,fetched_at);
            INSERT INTO series VALUES(1,'cdec','X','water_temperature','degC');
            INSERT INTO obs VALUES(1,0,14.,'',5000),(1,900,3.,'flag',900),(1,1800,46.,'',1800),
                (1,2100,3.,'',2100),(1,2700,10.,'',2700);
        """)
        self.assertEqual(readings(db, "X", 0, 2600), {0: (14.0, 5000)})
        db.execute("UPDATE series SET unit='degF'")
        with self.assertRaises(ValueError):
            readings(db, "X", 0, 2600)

    def test_issue_is_inclusive_and_no_futures(self):
        rows = {i * STEP: (16.0, 1000 * STEP) for i in range(101)}
        base = np.full(101, 15.0)
        info = donor(rows, 100 * STEP, base, base + 0.25)
        self.assertEqual((info["difference"], info["response"], info["later_retrievals"]), (1.0, 0.25, 101))
        self.assertIn("skipped", donor({}, 100 * STEP, base, base))
        rows[101 * STEP] = (17.0, 101 * STEP)
        with self.assertRaises(ValueError):
            donor(rows, 100 * STEP, base, base)

    def test_pulse_accounts_and_safety(self):
        _, control, _ = line()
        _, raised, _ = line()
        raised.c += 0.25
        raised.cp += 0.25
        anchors = [{"difference": 1.0, "response": 0.25}] * 2
        for mode, delta in (("A", 1.0), ("B", 1.0), ("C", 0.5)):
            updated, info = initialize(control, raised, anchors, mode)
            np.testing.assert_allclose(updated.c, 15.0 + delta)
            np.testing.assert_allclose(updated.cp, 15.0 + delta)
            self.assertAlmostEqual(info["adjustment_J"] / RHO_CP, 100 * delta)
            np.testing.assert_allclose(control.c, 15.0)
        self.assertIsNone(initialize(control, raised, anchors[:1], "A")[0])
        self.assertIsNone(initialize(control, raised, [{"difference": 5.0, "response": 0.25}] * 2, "A")[0])


class HydraulicInterpolation(unittest.TestCase):
    def test_holdout_has_no_access(self):
        self.assertEqual(sorted(s for pair in FOLDS for s in pair), sorted(SITES))
        sites = dict(zip(SITES, range(len(SITES)), strict=True))
        for pair in FOLDS:
            self.assertTrue(all(len(set(g).intersection(pair)) == 1 for g in GROUPS))
            donors = {n: {"difference": 1.0} for n in SITES if n not in pair}
            self.assertEqual(len(anchors_for(sites, donors, pair)), 4)

    def test_no_edges_from_before_or_after_window(self):
        net, _, water = line()
        graph = connections(net, water, 2)
        self.assertEqual(graph.nnz, 14)
        np.testing.assert_allclose(graph.data, 1.0)
        water.opening_flow[1:3] = 0.0
        graph = connections(net, water, 2)
        self.assertEqual(graph[3, :].nnz, 0)

    def test_linear_limit_and_finite_replacement(self):
        net, state, w = line()
        graph = connections(net, w, 2)
        donors = [(0, 1.0, 0), (2, 2.0, 1)]
        updated, diag = adjust(net, state, graph, donors, "D")
        np.testing.assert_allclose(updated.c, [1.0 + 15, 1.0 + 15, 1.5 + 15, 1.5 + 15, 2.0 + 15, 2.0 + 15])
        np.testing.assert_allclose(updated.cp, [16.25])
        self.assertAlmostEqual(diag["adjustment_J"] / RHO_CP, 150.0)
        self.assertLess(infer(graph, np.full(4, HISTORY), donors, "E")[1], 1.5)
        self.assertIsNone(adjust(net, state, graph, donors[:1], "D")[0])

    def test_two_nearest_respect_ties_and_missing_paths(self):
        a = np.zeros((8, 8))
        a[0, 4] = a[4, 5] = 2.0
        a[1:3, 5] = 3.0
        a[3, 6] = 2.0
        graph = csr_matrix(a + a.T)
        donors = [(0, 1.0, 0), (1, 3.0, 1), (2, 1.0, 1), (3, 2.0, 0)]
        f = infer(graph, np.ones(8), donors, "nearest")
        self.assertAlmostEqual(f[4], 1.5)  # Station 0, then a tie at distance two.
        self.assertAlmostEqual(f[5], 2.0)
        self.assertEqual(f[3], 0.0)  # Isolated donor has no second reading.
        self.assertEqual(f[6], 0.0)
        self.assertEqual(f[7], 0.0)

    def test_hydraulic_weights_ties_and_isolated_edges(self):
        # Four donors connected in pairs to the central station, plus one isolated site.
        a = np.zeros((6, 6))
        a[4, :4] = [3.0, 3.0, 1.0, 1.0]
        graph = csr_matrix(a + a.T)
        donors = [(0, 1.0, 0), (1, 3.0, 0), (2, 0.0, 1), (3, 0.0, 1)]
        for mode, middle in (("D", 1.5), ("E", 12 / 9), ("F", 1.0)):
            f = infer(graph, np.full(6, HISTORY), donors, mode)
            self.assertEqual(f[-1], 0.0)
            self.assertAlmostEqual(f[4], middle)


if __name__ == "__main__":
    unittest.main()
