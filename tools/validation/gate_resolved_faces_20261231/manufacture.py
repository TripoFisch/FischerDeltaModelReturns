"""Manufactured analytic and failure cases for resolved transfer on tiny meshes."""

import unittest
from types import SimpleNamespace

import numpy as np
from acquire import name
from bounds import shape, traces
from circulation import response
from clipped import external, outside, overlap
from dual import flux, integrator, recover, topology
from joint import project, rewritten
from support_grid import build


def fan():
    return SimpleNamespace(
        xy=np.array([[0.0, 0.0], [2.0, 0.0], [2.0, 2.0], [0.0, 2.0], [1.0, 1.0]]),
        tri=np.array([[0, 1, 4], [2, 1, 4], [2, 3, 4], [0, 3, 4]]),
    )


def rectangle(low, high):
    return SimpleNamespace(
        xy=np.array([[low, low], [high, low], [high, high], [low, high]]),
        tri=np.array([[0, 1, 2], [0, 3, 2]]),
        inside=np.array([True, False]),
    )


class Transfer(unittest.TestCase):
    def setUp(self):
        self.mesh = fan()
        self.t = topology(self.mesh)
        self.height = np.full(5, 4.0)
        self.u = np.tile([1.0, -2.0], (4, 1))

    def test_ordering(self):
        self.assertEqual(self.t.cyclic.tolist(), [False] * 4 + [True])
        self.assertEqual(int(self.t.reverse.sum()), 2)
        self.assertEqual(self.t.dual_area.sum(), 4.0)

    def test_uniform_water_on_crossed_and_coincident_faces(self):
        o, s, v, valid = build(rectangle(0.2, 1.8), self.mesh)
        self.assertGreater(s.duplicate, 0)
        self.assertTrue(valid.all())
        np.testing.assert_allclose(v.matrix @ self.height, o.area * 4, atol=1e-12)
        for mode in ["element", "linear"]:
            q = recover(self.t, self.height, self.u, mode)
            f = flux(integrator(s, self.t, o), q)
            np.testing.assert_allclose(f, o.L * (o.n @ self.u[0]) * 4, rtol=0, atol=1e-11)
            np.testing.assert_allclose(o.B @ f, 0, rtol=0, atol=1e-11)

    def test_affine_depth_divergence(self):
        h = self.height + self.mesh.xy @ [0.3, 0.4]
        q = recover(self.t, h, self.u, "linear")
        np.testing.assert_allclose(q.density, self.u[0] @ [0.3, 0.4], rtol=0, atol=1e-12)

    def test_cut_boundary(self):
        o, s, v, valid = build(rectangle(-0.5, 2.5), self.mesh)
        self.assertFalse(valid.any())
        t = self.t
        b = external(t, o)
        self.assertAlmostEqual(float(b.length.sum()), 8.0)
        ix, A, area = overlap(t, o, ~valid, True)
        np.testing.assert_allclose(area, 2.0)
        np.testing.assert_allclose(v.matrix @ self.height, 8.0)
        q = recover(t, self.height, self.u, "linear")
        faces = flux(integrator(s, t, o), q)
        divergence = o.B @ faces + np.bincount(b.parent, outside(t, b, q), minlength=len(o.area))
        np.testing.assert_allclose(divergence[ix], A @ (q.target / t.sector), atol=1e-10)
        np.testing.assert_allclose(divergence[ix], 0.0, atol=1e-10)

    def test_no_duplicate_wall_transfer(self):
        o, _s, _v, valid = build(rectangle(0.0, 2.0), self.mesh)
        self.assertTrue(valid.all())
        b = external(self.t, o)
        self.assertEqual(len(b.length), 0)

    def test_no_flux(self):
        t = self.t
        closed = ~t.shared
        q = recover(t, self.height, self.u, "linear", closed)
        self.assertTrue(np.all(q.r[closed] == 0) and np.all(q.left[t.next[closed]] == 0))
        self.assertAlmostEqual(float(q.target.sum()), 0.0)

    def test_limiter_preserves_vertex_budget(self):
        t = self.t
        u = np.array([[0.3, 6.0], [0.6, -0.6], [0.1, 0.1], [-2.0, 1.0]])
        tr = traces(t, self.height, u)
        base = recover(t, self.height, u, "linear")
        self.assertTrue(np.any((base.r[tr.i] < tr.lo) | (base.r[tr.i] > tr.hi)))
        for mode in ["mean", "limiter", "cycle"]:
            q, _ = shape(t, base, tr, mode)
            np.testing.assert_allclose(
                np.bincount(t.node, q.target), np.bincount(t.node, base.target), atol=1e-12
            )
            self.assertTrue(
                np.all(q.r[tr.i] >= tr.lo - 1e-12) and np.all(q.r[tr.i] <= tr.hi + 1e-12)
            )
            np.testing.assert_allclose(q.r[tr.i] + q.left[t.next_star[tr.i]], 0.0, atol=1e-12)

    def test_linear_superposition(self):
        h = self.height + self.mesh.xy @ [0.3, 0.4]
        u = self.u
        w = np.array([[0.3, 6.0], [0.6, -0.6], [0.1, 0.1], [-2.0, 1.0]])
        q = recover(self.t, h, 0.25 * u + 0.75 * w, "linear")
        a = recover(self.t, h, u, "linear")
        b = recover(self.t, h, w, "linear")
        for k in ("r", "left", "median", "target", "j"):
            np.testing.assert_allclose(
                getattr(q, k), 0.25 * getattr(a, k) + 0.75 * getattr(b, k), atol=1e-12
            )

    def test_layer_bisection(self):
        raw = np.array([[-2.0, 0.3, 0.2], [3.0, 0.7, 3.0]])
        sigma = np.array([0.6, 0.4])
        low = np.zeros_like(raw)
        high = np.ones_like(raw)
        expected = np.array([0.5, 0.45, 0.99])
        q = project(raw, low, high, expected, sigma)
        np.testing.assert_allclose(sigma @ q, expected, atol=1e-12)
        self.assertTrue(np.all((q >= low) & (q <= high)))
        with self.assertRaises(ValueError):
            project(raw, low, high, np.ones(3) + 0.1, sigma)

    def test_response(self):
        t = self.t
        o, s, _v, _valid = build(rectangle(0.2, 1.8), self.mesh)
        op = integrator(s, t, o)
        table = response(t, op)
        ref = recover(t, self.height, self.u, "linear")
        tr = traces(t, self.height, self.u)
        change = np.linspace(-0.2, 0.3, len(tr.i))
        q = rewritten(t, ref, tr, ref.r[tr.i] + change)
        computed = flux(op, q) - flux(op, ref)
        np.testing.assert_allclose(computed, table @ change, atol=1e-11)

    def test_layer_shift(self):
        t = self.t
        o, s, _v, _valid = build(rectangle(0.2, 1.8), self.mesh)
        ref = recover(t, self.height, self.u, "linear")
        tr = traces(t, self.height, self.u)
        # A circulation changes no sector divergence at an interior star.
        delta = np.where(tr.node == 4, 0.5, 0.0)
        shifted = rewritten(t, ref, tr, ref.r[tr.i] + delta)
        np.testing.assert_allclose(ref.target, shifted.target, atol=1e-12)
        op = integrator(s, t, o)
        np.testing.assert_allclose(o.B @ flux(op, ref), o.B @ flux(op, shifted), atol=1e-11)

    def test_invalid_mesh(self):
        mesh = fan()
        mesh.tri = np.vstack((mesh.tri, mesh.tri[0]))
        with self.assertRaises(ValueError):
            topology(mesh)
        with self.assertRaises(ValueError):
            recover(self.t, self.height, self.u, "other")
        with self.assertRaises(ValueError):
            recover(self.t, self.height, self.u, "linear", self.t.shared)

    def test_forecast_support(self):
        with self.assertRaises(ValueError):
            name(3)
        with self.assertRaises(ValueError):
            name(18)


if __name__ == "__main__":
    unittest.main()
