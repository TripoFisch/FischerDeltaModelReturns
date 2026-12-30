"""No archives needed. Synthetic directional, temporal and scoring guards."""

import unittest
from types import SimpleNamespace

import numpy as np
from fdmr_plugins.transport import Network, Transport
from grade import REGIMES, checks
from memory import RHO_CP
from network import HISTORY
from routing import apply, attenuate, exchange, paths


def chain(q1, q2):
    net = Network(4, [0, 1, 2], [1, 2, 3], [500.0] * 3, [0.0] * 3, pools=1, openings=[(0, 1)])
    flow = np.ones((4, 3, 2)) * 999.0
    flow[1] = q1
    flow[2] = q2
    water = SimpleNamespace(dt=HISTORY / 2, flow=flow, opening_flow=flow[:, 0, :1].copy())
    return net, water, np.full(4, HISTORY, dtype=float)


class TravelTimes(unittest.TestCase):
    def test_reach_direction_and_pool_sign(self):
        net, w, v = chain(2.0, 2.0)
        _, a = exchange(net, w, 2)
        t = paths(a, v, [0, 2, 3])
        np.testing.assert_allclose(t[0] / HISTORY, [0.0, 0.5, 1.0, 0.5])
        self.assertTrue(np.isinf(t[1, 0]) and np.isinf(t[2, 0]))
        net, w, v = chain(-2.0, -2.0)
        _, a = exchange(net, w, 2)
        t = paths(a, v, [2, 0, 3])
        np.testing.assert_allclose(t[0, :3] / HISTORY, [1.0, 0.5, 0.0])
        self.assertAlmostEqual(t[2, 0], 0.5 * HISTORY)
        self.assertTrue(np.isinf(t[1, 2]))

    def test_partial_reversal_and_zero_cost(self):
        net, w, v = chain(6.0, -2.0)
        _, a = exchange(net, w, 2)
        t = paths(a, v, [0, 1])
        self.assertAlmostEqual(t[0, 1], HISTORY / 3.0)
        self.assertAlmostEqual(t[1, 0], HISTORY)
        adverse = paths(a, v, [0, 1], True)
        self.assertAlmostEqual(adverse[0, 1], 0.0)
        self.assertAlmostEqual(adverse[1, 0], HISTORY * (3.0 - 1.0) / (3.0 + 1.0))
        v[1] = 0.0
        self.assertTrue(np.isinf(paths(a, v, [0])[0, 2]))

    def test_cutoff_and_complete_reversal(self):
        net, w, v = chain(2.0, -2.0)
        _, a = exchange(net, w, 2)
        np.testing.assert_allclose(paths(a, v, [0, 2])[:, 1], HISTORY)
        np.testing.assert_allclose(paths(a, v, [0, 2], True), 0.0)
        # Neither the prior interval nor the future interval may influence the graph.
        w.flow[[0, 3]] *= -50.0
        w.opening_flow[[0, 3]] *= -50.0
        _, b = exchange(net, w, 2)
        np.testing.assert_array_equal(a.toarray(), b.toarray())

    def test_harmonic_influence_is_directional(self):
        net, w, v = chain(1.0, 1.0)
        adj, a = exchange(net, w, 2)
        increments, t = attenuate(adj, a, v, [(0, 1.0, 0), (2, 2.0, 1)])
        self.assertTrue(np.isinf(t[1, 1]))
        for inc in increments.values():
            np.testing.assert_allclose(inc[[0, 2]], [1.0, 2.0])
        self.assertAlmostEqual(increments["T"][1], 0.5 * np.exp(-1.0))
        self.assertAlmostEqual(increments["U"][1], np.exp(-1.0))
        self.assertAlmostEqual(increments["V"][1], 0.5)

    def test_closed_and_dry_branches(self):
        net, w, v = chain(1.0, 1.0)
        w.flow[1:3, 1] = 0.0
        adj, a = exchange(net, w, 2)
        increments, _ = attenuate(adj, a, v, [(0, 1.0, 0), (2, 2.0, 1)])
        for inc in increments.values():
            self.assertEqual(inc[1], 0.0)
        state = Transport(net, v[:3], v[3:], conc=15.0)
        updated, info = apply(net, state, v, np.array([1.0, -1.0, 0.0, 1.5]))
        self.assertAlmostEqual(info["adjustment_J"] / RHO_CP, 1.5 * HISTORY)
        np.testing.assert_allclose(updated.cp, [16.5])
        np.testing.assert_allclose(state.c, 15.0)
        self.assertIsNone(apply(net, state, v, np.full(4, 3.1))[0])


class Registration(unittest.TestCase):
    def test_paired_rio_guard_and_absent_support(self):
        row = {"base": 1.0, "D": 0.7, "E": 0.9, "T": 0.8}
        report = {}
        for case in REGIMES:
            report[case] = {
                "development": {
                    "by_lead": {"all": row},
                    "stations": {"RVB": row},
                    "window": {k: row for k in range(6)},
                },
                "september": {"by_lead": {"all": row}, "stations": {"RVB": {}}},
            }
        self.assertFalse(checks(report, "T")["meets_all"])
        report["paired"]["september"]["stations"]["RVB"] = row
        self.assertFalse(checks(report, "T")["meets_all"])
        row["D"] = 1.1
        self.assertTrue(checks(report, "T")["meets_all"])
        report["paired"]["september"]["stations"]["RVB"] = {**row, "T": 1.06}
        self.assertFalse(checks(report, "T")["meets_all"])


if __name__ == "__main__":
    unittest.main()
