"""Check directional accounting, method invariants and map diagnostics on synthetic cases."""

import unittest
from types import SimpleNamespace

import numpy as np
import shapely as sh
from compare import attribution, signed
from node import Audit, fractions, outside
from paths import released
from pool import settled
from surveys import transect, width


class Tests(unittest.TestCase):
    def test_all_beds(self):
        self.assertEqual(released(5), [120, 264])
        self.assertEqual(len({tuple(released(i)) for i in range(8)}), 8)
        with self.assertRaises(ValueError):
            released(8)

    def test_attribution(self):
        # Independent background plus two interacting sources.
        a = attribution(
            {
                i: 3.0 + int(bool(i & 1)) + 5.0 * bool(i & 2) + 10.0 * ((i & 6) == 6)
                for i in range(8)
            }
        )
        self.assertEqual(a["120"]["average"], 1.0)
        self.assertEqual(a["121"]["average"], 10.0)
        self.assertEqual(a["264"]["average"], 5.0)
        self.assertEqual(a["264"]["last"], 10.0)

    def test_fractions(self):
        sources = np.array([[4.0, 0.016], [6.0, 0.012]])
        np.testing.assert_allclose(
            fractions(sources, 10.0, 2.0), [[0.8, 0.0032], [1.2, 0.0024]]
        )
        np.testing.assert_allclose(fractions(sources, 0.0, 0.0), 0.0)

    def test_independent_removal(self):
        inputs = SimpleNamespace(
            node_inflow=[7.0], node_outflow=[5.0], node_load=[140.0]
        )
        self.assertEqual(outside(inputs, 0, "node_"), (7.0, 5.0, 0.14))

    def test_signed(self):
        s = signed([500.0, 800.0, 20.0, 10.0], 10.0)
        self.assertEqual(s["net_m3s"], -30.0)
        self.assertEqual(s["net_kg"], 10.0)
        self.assertEqual(s["in_mg_l"], 40.0)

    def test_reversing(self):
        # First the pool feeds 117; then the channel supplies the pool.
        g = SimpleNamespace(
            node_ids=[102, 1],
            channel_ids=[117, 120, 121, 264],
            pool_names=["franks_tract"],
        )
        g.net = SimpleNamespace(
            up=np.zeros(4, dtype=int),
            open_pool=np.array([0]),
            open_node=np.array([0]),
            end_node=np.array([0, 0, 0, 0, 1, 1, 1, 1]),
            basins=[],
            is_boundary=[False, False],
        )
        audit = Audit(g, [0, 1, 2], 0)
        audit.tr = SimpleNamespace(cp=[6.0])
        audit.w = SimpleNamespace(
            pool_inflow=None,
            pool_load=None,
            pool_outflow=None,
            node_outflow=None,
            node_inflow=None,
            node_load=None,
            opening_flow=np.array([-20.0]),
        )
        audit.route(
            None,
            np.array([-20.0, 0.0, 0.0, 0.0]),
            np.array([20.0]),
            np.array([1.0, 0.0, 0.0, 0.0]),
            np.array([6.0]),
            5.0,
        )
        np.testing.assert_allclose(
            audit.mouth[1, 4], [100.0, 0.0, 0.6, 0.0, 100.0, 0.6, 0.0, 0.0]
        )
        audit.rec = 2
        audit.w.opening_flow *= -1.0
        audit.route(
            None,
            np.array([20.0, 0.0, 0.0, 0.0]),
            np.array([20.0]),
            np.array([3.0, 0.0, 0.0, 0.0]),
            np.array([3.0]),
            5.0,
        )
        np.testing.assert_allclose(
            audit.mouth[2, 4], [0.0, 100.0, 0.0, 0.3, 0.0, 0.0, 100.0, 0.3]
        )

    def test_finite_settling(self):
        mass = settled(20.0, 10.0, 1.0, 1.0, 300.0)
        self.assertLessEqual(mass, 0.2)
        self.assertGreater(mass, 0.19)
        with self.assertRaises(ValueError):
            settled(1.0, 0.0, 1.0, 1.0, 1.0)

    def test_profile(self):
        self.assertEqual(width(np.array([1, 0, 1, 1, 0])), (20, False))
        self.assertEqual(width(np.array([1, 1, 1, 0, 1])), (30, True))
        self.assertEqual(width(np.array([1, 1, 0, 1, 1])), (0, False))
        v = transect(sh.LineString([(0, 0), (1000, 0)]), 0.2)
        np.testing.assert_allclose(v[0, :], 200.0)
        self.assertAlmostEqual(np.ptp(v[1, :]), 1200.0)


if __name__ == "__main__":
    unittest.main()
