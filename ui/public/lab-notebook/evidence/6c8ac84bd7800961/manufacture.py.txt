"""Independent tiny control volumes, projected geometry, shear and tracer checks."""

import unittest
from types import SimpleNamespace

import numpy as np
import shapely
from boundary_path import candidate
from directional import orientation, reconstruction, scalar, stencil, water
from dual import integrator, topology
from dual_balance import published
from dual_geometry import exact_area, groups, overlap
from dual_links import paths
from layer_flux import compress
from local_lift import allowed
from paired_budget import antisymmetric
from route_sections import linear_product
from support_grid import bary, build


def cells(low=0.0, high=2.0):
    source = SimpleNamespace(
        xy=np.array([[0.0, 0.0], [2.0, 0.0], [2.0, 2.0], [0.0, 2.0], [1.0, 1.0]]),
        tri=np.array([[0, 1, 4], [2, 1, 4], [2, 3, 4], [0, 3, 4]]),
        bed=np.full(5, 3.0),
    )
    mesh = SimpleNamespace(
        xy=np.array([[low, low], [high, low], [high, high], [low, high]]),
        tri=np.array([[0, 1, 2], [0, 3, 2]]),
        inside=np.array([True, False]),
        raw_nodes=np.arange(4),
    )
    t = topology(source)
    o, s, V, _ = build(mesh, source)
    area = np.asarray(V.matrix.sum(axis=1)).ravel()
    centres = (V.matrix @ source.xy) / area[:, None]
    weight = bary(centres, o.triangles)
    data = SimpleNamespace(fine=source, mesh=mesh, sigma=np.full(20, 0.05))
    return SimpleNamespace(
        t=t,
        s=s,
        o=o,
        data=data,
        operator=integrator(s, t, o),
        c=np.ones(4),
        z=np.zeros(4),
        weight=weight,
        area=area,
    )


class Transfer(unittest.TestCase):
    def test_partial_wet_linear_divergence(self):
        env = cells(0.2, 1.8)
        W = overlap(env)
        area = W.sum(axis=1).A1
        self.assertAlmostEqual(float(area.sum()), 1.6**2)
        # h(x)=1+x, U=(x,0), divergence 1+2x.
        x = env.data.mesh.xy[:, 0]
        velocity = np.column_stack((x, np.zeros_like(x)))
        net = published(env, W, 1 + x, velocity)
        self.assertAlmostEqual(float(net.sum()), 3 * 1.6**2)
        self.assertAlmostEqual(float(net[4]), 3 * area[4])

    def test_ownership_and_pressure_weights(self):
        env = cells()
        a = exact_area(env)
        f = env.data.fine
        self.assertAlmostEqual(float((a @ f.xy[:, 0]).sum()), 4.0)
        self.assertAlmostEqual(float((a @ f.xy[:, 1]).sum()), 4.0)
        for scheme in ("wave", "length"):
            m, detail = groups(env, scheme)
            np.testing.assert_allclose(m.sum(axis=0).A1, np.ones(5))
            self.assertEqual(detail["unassigned"], 0)
            np.testing.assert_array_equal(m[:, :4].toarray(), np.eye(4))
            self.assertAlmostEqual(float((m @ env.t.dual_area).sum()), 4.0)

    def test_opposed_subvolumes(self):
        env = cells(0.13, 1.61)
        t = env.t
        # The signed change on a diagonal has opposite divergence on its
        # two subtriangles. Check by clipping areas without the line operator.
        delta = np.linspace(-0.7, 0.8, len(t.node))
        normal = (env.operator.j + antisymmetric(env)) @ delta
        whole = shapely.polygons(env.o.triangles)
        expected = np.zeros(len(whole))
        for sign, mid in [(1.0, t.mid), (-1.0, t.mid[t.prev])]:
            area = shapely.polygons(np.stack((t.points, mid, t.centre), axis=1))
            for k, poly in enumerate(whole):
                overlap_area = shapely.area(shapely.intersection(poly, area))
                expected[k] += np.sum(sign * delta * overlap_area * 2 / t.sector)
        np.testing.assert_allclose(env.o.B @ normal, expected, atol=1e-11)
        self.assertGreater(float(np.max(abs(expected))), 1e-3)

    def test_outward_orientation(self):
        # An original path 1 mm inside the straight boundary. Signed
        # outward normals must telescope along that same direction.
        coords = np.array([[0.0, 0.0], [2.0, 0.0]])
        corners = np.array([[0.0, 0.0], [1.0, 0.001], [2.0, 0.0]])
        dx = np.diff(corners, axis=0)
        t = SimpleNamespace(outward=0.5 * np.stack([dx[:, 1], -dx[:, 0]], axis=1))
        r = candidate(t, corners, coords, [0, 1], [1])
        self.assertTrue(r["along"])
        self.assertAlmostEqual(r["area_m2"], 0.001)
        self.assertAlmostEqual(r["min_m"], -0.001)

    def test_unequal_widths(self):
        sigma = np.array([0.1, 0.3, 0.1, 0.5])
        flow = np.array([[1.0, -2.0], [1.0, 0.0], [1.0, 2.0], [-1.0, 2.0]])
        for depth in (1, 2, 4, "jump", "shear"):
            grouped = compress(depth, sigma, flow)
            np.testing.assert_allclose(sigma @ grouped, sigma @ flow, atol=1e-13)
        np.testing.assert_allclose(compress("shear", sigma, flow)[:, 0], flow[:, 0])
        self.assertAlmostEqual(linear_product(1.0, 3.0, 2.0, 5.0), 7.5)

    def test_halfedge_sign(self):
        rate = np.array([0.3, -0.3, 0.05, -0.05])
        lo, hi = allowed(rate, np.ones(4))
        self.assertGreater(rate[0] + lo[0], 0)
        self.assertLess(rate[1] + hi[1], 0)
        self.assertLess(rate[2] + lo[2], 0)

    def paired(self):
        e = cells()
        G, _ = groups(e, "length")
        g = SimpleNamespace(G=G, area=G @ e.t.dual_area)
        x = paths(e, g)
        o = orientation(g, x)
        r = SimpleNamespace(
            u=np.repeat([[1.0] * 4, [-1.0] * 4], 10, axis=0), v=np.zeros((20, 4)), level=np.zeros(5)
        )
        w = water(e, g, x, o, r)
        st = stencil(e, g, x, o, w)
        return e, g, x, o, w, st

    def test_counterflow_tracer(self):
        e, g, x, o, w, st = self.paired()
        self.assertGreater(float(np.sum(w.gross)), 0.0)
        np.testing.assert_allclose(w.net, 0.0, atol=1e-13)
        np.testing.assert_allclose(w.rates[1]["vertical"], 0.0, atol=1e-13)
        np.testing.assert_allclose(w.rates[2]["vertical"], w.gross, atol=1e-13)
        salt = np.repeat([[1.0] * 5, [4.0] * 5], 10, axis=0)
        z = scalar(e, g, x, o, w, st, salt)
        self.assertGreater(float(np.max(abs(z.reference))), 0.2)
        for mode, layer in z.variants.items():
            for value in layer.values():
                np.testing.assert_allclose(value, 0.0 if mode == 1 else z.reference, atol=1e-12)
        np.testing.assert_allclose(np.sum(o.owner @ z.reference), 0.0, atol=1e-13)

    def test_bounded_gradient(self):
        _, g, x, o, _, st = self.paired()
        c = np.array([0.25, 2.0, 3.0, 8.0])
        left, right = reconstruction(x, o, st, c)
        self.assertGreaterEqual(float(min(left.min(), right.min())), c.min() - 1.0e-13)
        self.assertLessEqual(float(max(left.max(), right.max())), c.max() + 1.0e-13)
        for val in reconstruction(x, o, st, np.ones(len(g.area))):
            np.testing.assert_allclose(val, 1.0, atol=1e-13)


if __name__ == "__main__":
    unittest.main()
