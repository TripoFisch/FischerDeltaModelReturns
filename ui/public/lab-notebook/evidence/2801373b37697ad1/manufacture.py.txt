"""Small exact water ledgers and proof of input isolation for the transfer."""

import unittest
from types import SimpleNamespace

import numpy as np
from transport_steps import METHODS, advance, directed, evolve


def tiny():
    # Counterflow with no net water, no exterior exchange and no storage.
    return SimpleNamespace(
        L=np.array([0]),
        R=np.array([1]),
        V=np.ones((2, 2)),
        Q=np.full((2, 2, 1), 0.2),
        counts=np.array([1]),
        block=1.0,
    )


class Transport(unittest.TestCase):
    def test_constant_field(self):
        p = tiny()
        p.V[1] = [2.0, 0.5]
        p.Q[:, 1] = 0.09
        field = np.array([[3.0, 3.0], [10.0, 10.0]])
        for method in METHODS:
            r = evolve(p, field, method)
            np.testing.assert_allclose(r.final, field, atol=1e-13)
            np.testing.assert_allclose(r.other_water, [1.11, -0.61], atol=1e-13)
            self.assertAlmostEqual(r.summary["scalar"][0]["other"], 1.5)
            self.assertAlmostEqual(r.summary["scalar"][1]["other"], 5.0)

    def test_two_directions_one_volume(self):
        p = tiny()
        salt = np.array([[1.0, 4.0]])
        untreated = evolve(p, salt, "net")
        mixed = evolve(p, salt, "opposed")
        restored = evolve(p, salt, "opposed_limited")
        np.testing.assert_allclose(untreated.final, salt)
        np.testing.assert_allclose(mixed.final, [[1.6, 3.4]])
        np.testing.assert_allclose(restored.final, salt)
        self.assertAlmostEqual(float(mixed.final.sum()), 5.0)
        self.assertAlmostEqual(float(np.sum(mixed.other_water)), 0.0)

    def test_unequal_volumes(self):
        p = tiny()
        p.Q[:, 1] = 0
        p.V[1] = [0.8, 1.2]
        salt = np.array([[1.0, 4.0]])
        for method in METHODS:
            r = evolve(p, salt, method)
            np.testing.assert_allclose(r.other_water, 0.0, atol=1e-12)
            np.testing.assert_allclose(r.final, [[1.0, 3.5]], atol=1e-12)
            self.assertAlmostEqual(float(p.V[1] @ r.final[0]), 5.0)
            np.testing.assert_array_equal(salt, [[1.0, 4.0]])

    def test_one_way_hidden_exchange(self):
        p = tiny()
        p.Q[:, 1] = 0.05
        p.V[1] = [0.85, 1.15]
        x = np.array([[0.0, 3.0]])
        a = evolve(p, x, "net").final
        b = evolve(p, x, "opposed").final
        self.assertAlmostEqual(float(a[0, 0]), 0.0)
        self.assertAlmostEqual(float(b[0, 0]), 0.15 / 0.85)
        self.assertAlmostEqual(float(b[0] @ p.V[1]), 3.0)

    def test_linear_rates(self):
        p = tiny()
        p.Q[0] = 0.0
        p.Q[1] = [[0.40], [0.10]]
        p.V[1] = [0.85, 1.15]
        field = np.array([[1.0, 2.0]])
        a = evolve(p, field, "net", 2)
        np.testing.assert_allclose(a.other_water, 0.0, atol=1e-12)
        # Linear volume admits opposite unmatched amounts at different
        # concentrations. The independent water curve eliminates both.
        self.assertAlmostEqual(float(a.final[0] @ p.V[1]), 3.0013081395348835)
        self.assertAlmostEqual(float(a.final[0] @ p.V[1]) - 3.0, a.summary["scalar"][0]["other"])
        b = evolve(p, field, "net", 2, True)
        self.assertAlmostEqual(float(b.final[0] @ p.V[1]), 3.0)
        self.assertAlmostEqual(b.summary["absolute_other_volume_m3"], 0.0)

    def test_no_new_extrema(self):
        rng = np.random.default_rng(6203)
        L = np.array([0, 0, 1, 1, 2, 3])
        R = np.array([1, 2, 2, 3, 3, 4])
        for _ in range(200):
            c = rng.uniform(-2.0, 4.0, size=5)
            rates = rng.uniform(0.0, 0.08, size=(2, len(L)))
            v, w = rng.uniform(0.6, 1.3, size=(2, 5))
            for mode in (True, False):
                s = directed(L, R, v, w, rates, 1.0, mode)
                result, accepted, requested, _ = advance(s, c, True)
                self.assertLessEqual(accepted, requested + 1e-12)
                self.assertAlmostEqual(
                    float(result @ w - c @ v), float(c @ s.adjustment), places=12
                )
                for idx, val in enumerate(result):
                    neighbor = np.r_[idx, R[L == idx], L[R == idx]]
                    self.assertLessEqual(val, np.max(c[neighbor]) + 1e-12)
                    self.assertGreaterEqual(val, np.min(c[neighbor]) - 1e-12)

    def test_courant_failure(self):
        p = tiny()
        p.Q[:, 0] = 1.0
        with self.assertRaisesRegex(ValueError, "unstable"):
            evolve(p, np.ones((1, 2)), "opposed")

    def test_unknown_method_and_sign(self):
        p = tiny()
        with self.assertRaisesRegex(ValueError, "unknown"):
            evolve(p, np.ones((1, 2)), "other")
        p.Q[:, 0] = -0.02
        with self.assertRaisesRegex(ValueError, "unusable"):
            evolve(p, np.ones((1, 2)), "opposed")

    def test_countercurrent_needs_vertical_closure(self):
        from layers import shafts
        from scipy.sparse import csr_matrix

        o = SimpleNamespace(owner=csr_matrix([[1.0], [-1.0]]))
        pair = np.array([[[3.0], [0.0]], [[0.0], [1.0]]])
        v, error = shafts(o, pair, np.array([0.25, 0.75]))
        np.testing.assert_allclose(v, [[-2.5, 2.5]])
        self.assertLess(error, 1e-13)
        uniform = np.array([[[1.0], [0.0]], [[3.0], [0.0]]])
        z, _ = shafts(o, uniform, np.array([0.25, 0.75]))
        np.testing.assert_allclose(z, 0.0, atol=1e-13)

    def test_closed_two_layer_column(self):
        # Two owners, two layers and equal opposite horizontal currents.
        # Vertical return closes both layer ledgers. No exterior contribution.
        p = SimpleNamespace(
            L=np.array([0, 2, 0, 1]),
            R=np.array([1, 3, 2, 3]),
            V=np.ones((2, 4)),
            Q=np.repeat(np.array([[[0.2, 0.0, 0.0, 0.2], [0.0, 0.2, 0.2, 0.0]]]), 2, axis=0),
            counts=np.array([1]),
            block=1.0,
        )
        origin = np.array([[1.0, 1.0, 4.0, 4.0]])
        a = evolve(p, origin, "net")
        np.testing.assert_allclose(a.final, [[1.6, 1.0, 4.0, 3.4]])
        self.assertAlmostEqual(a.summary["absolute_other_volume_m3"], 0.0)
        self.assertAlmostEqual(float(np.sum(a.final)), 10.0)

    def test_curvature_range(self):
        from transport_steps import curvature

        p = tiny()
        p.Q[0] = 0.0
        p.Q[1] = [[0.80], [0.10]]
        p.V[1] = [0.99, 1.01]
        correction, info = curvature(p)
        self.assertEqual(info["limited"], 2)
        t = np.linspace(0.0, 1.0, 101)[:, None]
        q = (1 - t) * p.V[0] + t * p.V[1] + t * (1 - t) * correction[0]
        self.assertTrue(np.all(np.diff(q[:, 0]) <= 1e-13) and np.all(np.diff(q[:, 1]) >= -1e-13))

    def test_earlier_solution_isolated(self):
        from transport_steps import interval

        origin = np.array([[1.0, 4.0]])
        item = tiny()
        p = SimpleNamespace(
            o=SimpleNamespace(left=item.L, right=item.R),
            V=np.ones((5, 2)),
            Q=np.full((5, 2, 1), 0.2 / 1800.0),
            counts=np.ones(4, dtype=int),
        )
        a = interval(p, 0, 1)
        first = evolve(a, origin, "opposed")
        p.Q[3:] *= 2
        p.V[3:] *= 2
        second = evolve(interval(p, 0, 1), origin, "opposed")
        np.testing.assert_array_equal(first.final, second.final)

    def test_counterbalancing_adjustments(self):
        from common import water

        p = tiny()
        p.o = SimpleNamespace(left=p.L, right=p.R)
        p.Q[:] = 0.0
        p.Q[1, 0, 0] = 0.2 / 1800.0
        p.V[1] = [0.9, 1.1]
        p.residual = np.zeros((1, 2))
        result = water(p, np.ones(1), np.array([2]))
        np.testing.assert_allclose(result.signed, 0.0, atol=1e-13)
        np.testing.assert_allclose(result.absolute, [0.05, 0.05], atol=1e-13)

    def test_unbalanced_layer_refusal(self):
        from common import water

        p = SimpleNamespace(
            o=SimpleNamespace(left=np.array([0]), right=np.array([1])),
            V=np.ones((2, 4)),
            Q=np.zeros((2, 2, 1)),
            residual=np.zeros((1, 4)),
        )
        p.Q[1, 0, 0] = 0.2 / 1800.0
        p.residual[0, :2] = [0.1, -0.1]
        with self.assertRaisesRegex(ValueError, "layer shares"):
            water(p, np.array([0.5, 0.5]), np.array([2]))

    def test_prescribed_identity(self):
        from common import water

        p = SimpleNamespace(
            o=SimpleNamespace(left=np.array([0]), right=np.array([1])),
            V=np.ones((2, 2)),
            Q=np.full((2, 2, 1), 0.03),
            residual=np.ones((1, 2)),
        )
        with self.assertRaisesRegex(ValueError, "pressure ledger"):
            water(p, np.ones(1), np.array([1]))

    def test_distinct_comparison_weight(self):
        from common import compare

        marker = {"volume_rms": 5.0, "volume_bias": -3.0}
        scores = {"site": {"salinity": {"hold": marker, "net": marker}}}
        row = {"windows": [{"scores": scores}]}
        trial = compare({"1": row, "4": row})["site"]["salinity"]
        for value in trial.values():
            self.assertAlmostEqual(value["centred_rms"], 4.0)
            self.assertAlmostEqual(value["bias_fraction"], 0.36)


if __name__ == "__main__":
    unittest.main()
