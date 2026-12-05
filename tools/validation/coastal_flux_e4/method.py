"""P2 streamfunction: direct linear divergence-free transport, never P1 velocity."""
from __future__ import annotations

import numpy as np
from scipy.sparse import coo_matrix, vstack
from scipy.sparse.linalg import factorized

from tools.validation.coastal_flux_e3.method import Correction as P1Correction


def quadrature(order):
    x, w = np.polynomial.legendre.leggauss(order)
    x, w = (x + 1) / 2, w / 2
    s, t = np.meshgrid(x, x, indexing="ij")
    weights = (2 * w[:, None] * w[None, :] * (1 - s)).ravel()
    a, b = s.ravel(), ((1 - s) * t).ravel()
    return np.c_[1 - a - b, a, b], weights


def basis_gradients(gradient, bary):
    """Return (triangle, point, six local DOFs, coordinate) gradients."""
    g, weights = np.asarray(gradient), np.asarray(bary)
    vertex = g[:, None] * (4 * weights[None, :, :, None] - 1)
    edge = [4 * (weights[None, :, a, None] * g[:, None, b] + weights[None, :, b, None] * g[:, None, a])
            for a, b in ((0, 1), (1, 2), (2, 0))]
    return np.concatenate([vertex, np.stack(edge, axis=2)], axis=2)


def product_moments(xy, ordered_edges, outward_normals, depth, velocity):
    """Exact zeroth/first moments of P1 H*u, using the caller's s direction.

    Normals include edge length. Edge ordering sets only the centered moment's
    direction; normals set outward orientation independently.
    """
    del xy  # Explicit geometry contract; normals already carry metric factors.
    e, h, u = np.asarray(ordered_edges), np.asarray(depth), np.asarray(velocity)
    if np.min(h[e]) < .1 or not np.isfinite(h[e]).all() or not np.isfinite(u[e]).all():
        raise ValueError("Finite wet depth and velocity are required")
    s = np.array([.5 - np.sqrt(3) / 6, .5 + np.sqrt(3) / 6])
    hh = h[e[:, :1]] * (1 - s) + h[e[:, 1:]] * s
    uu = u[e[:, 0], None] * (1 - s[:, None]) + u[e[:, 1], None] * s[:, None]
    f = hh * np.einsum("epv,ev->ep", uu, outward_normals)
    return f.mean(axis=1), (f * (2 * s - 1)).mean(axis=1)


class Correction(P1Correction):
    def __init__(self, xy, tri, reference_depth, join, open_edges, order=16):
        super().__init__(xy, tri, reference_depth, join, open_edges)
        self.vertex_n = self.n
        self.dof_n = self.n + len(self.edges)
        by_edge = {tuple(edge): k for k, edge in enumerate(self.edges)}
        local_edges = np.array([[by_edge[tuple(sorted((int(nodes[a]), int(nodes[b]))))]
                                 for a, b in ((0, 1), (1, 2), (2, 0))] for nodes in self.tri])
        self.dofs = np.c_[self.tri, self.n + local_edges]
        # Fixed-edge endpoints already belong to the same constraint group.
        # Thus their midpoint has that same free affine-group coefficient.
        vertex_p = self.prolongation
        fixed_set = set(self.fixed.tolist())
        free_edges = [k for k in range(len(self.edges)) if k not in fixed_set]
        edge_free = {edge: vertex_p.shape[1] + k for k, edge in enumerate(free_edges)}
        nr = vertex_p.shape[1] + len(free_edges)
        vertex_p = coo_matrix((vertex_p.data, (vertex_p.tocoo().row, vertex_p.tocoo().col)),
                              shape=(self.n, nr)).tocsr()
        rows, cols, values = [], [], []
        for edge, (a, b) in enumerate(self.edges):
            if edge in fixed_set:
                row = .5 * (vertex_p.getrow(a) + vertex_p.getrow(b))
                rows.extend([edge] * len(row.indices))
                cols.extend(row.indices)
                values.extend(row.data)
            else:
                rows.append(edge)
                cols.append(edge_free[edge])
                values.append(1.)
        edge_p = coo_matrix((values, (rows, cols)), shape=(len(self.edges), nr)).tocsr()
        self.prolongation = vstack([vertex_p, edge_p], format="csr")
        self.reference_depth = np.asarray(reference_depth, float)
        self.stiffness = self.assemble(order)
        reduced = (self.prolongation.T @ self.stiffness @ self.prolongation).tocsc()
        self.solve_reduced = factorized(reduced) if nr else None

    def assemble(self, order):
        bary, weights = quadrature(order)
        gradients = basis_gradients(self.gradient, bary)
        h = self.reference_depth[self.tri] @ bary.T
        local = self.area[:, None, None] * np.einsum("q,tq,tqiv,tqjv->tij", weights, 1 / h, gradients, gradients)
        rows = np.repeat(self.dofs, 6, axis=1).ravel()
        cols = np.tile(self.dofs, (1, 6)).ravel()
        return coo_matrix((local.ravel(), (rows, cols)), shape=(self.dof_n, self.dof_n)).tocsr()

    def solve(self, join_added_outflow, join_first_moment):
        first = np.asarray(join_first_moment, float)
        value = np.asarray(join_added_outflow, float)
        if value.shape != self.join.shape or first.shape != value.shape or not np.isfinite([value, first]).all():
            raise ValueError("Finite zeroth and first moments on every join edge required")
        prescribed = np.r_[value, np.zeros(len(self.land))] * self.fixed_sign
        lift = np.zeros(self.dof_n)
        for parent, child, edge, sign in self.tree:
            lift[child] = lift[parent] + sign * prescribed[edge]
        e = self.edges[self.fixed]
        if np.max(np.abs(lift[e[:, 1]] - lift[e[:, 0]] - prescribed), initial=0.) > 1e-8:
            raise ValueError("Incompatible constrained boundary cycle; unsupported net hole flux")
        moments = np.r_[first, np.zeros(len(self.land))] * self.fixed_sign
        lift[self.n + self.fixed] = (lift[e[:, 0]] + lift[e[:, 1]]) / 2 - .75 * moments
        psi = lift.copy()
        if self.solve_reduced is not None:
            psi += self.prolongation @ self.solve_reduced(-self.prolongation.T @ (self.stiffness @ lift))
        if not np.isfinite(psi).all():
            raise ValueError("Nonfinite P2 conservative correction")
        return psi

    def transport_vertices(self, psi):
        local = np.asarray(psi)[self.dofs]
        # Gauge subtraction before differentiating avoids large constant offsets.
        g = np.einsum("ti,tpiv->tpv", local - local[:, :1], basis_gradients(self.gradient, np.eye(3)))
        return np.stack([g[:, :, 1], -g[:, :, 0]], axis=-1)

    def point_velocity(self, psi, depth, velocity, cells, barycentric):
        h, u = np.asarray(depth), np.asarray(velocity)
        cells, bary = np.asarray(cells, int), np.asarray(barycentric, float)
        if not np.isfinite(h).all() or np.min(h) < .1:
            raise ValueError("Every actual H must be finite and>=0.1m")
        if np.any(bary < 0) or not np.allclose(bary.sum(axis=-1), 1., rtol=0, atol=1e-12):
            raise ValueError("Invalid barycentric support")
        nodes = self.tri[cells]
        actual_h = (h[nodes] * bary).sum(axis=-1)
        base = (u[nodes] * bary[..., None]).sum(axis=-2)
        q = (self.transport_vertices(psi)[cells] * bary[..., None]).sum(axis=-2)
        return base + q / actual_h[..., None]
