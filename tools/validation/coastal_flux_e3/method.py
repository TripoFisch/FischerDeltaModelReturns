"""Fixed-reference, conservative transport increments carried by a P1 streamfunction.

curl(psi)=(psi_y,-psi_x) is constant in each triangle and has continuous
normal transport at shared edges. Particle velocity is base_u+curl(psi)/H.
Boundary constraints apply to exact integrated discharge, not point traces.
"""
from __future__ import annotations

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import factorized


def elements(xy, tri):
    xy, tri = np.asarray(xy, float), np.asarray(tri, int)
    if (xy.ndim != 2 or xy.shape[1] != 2 or tri.ndim != 2 or tri.shape[1] != 3
            or not np.isfinite(xy).all() or np.any(tri < 0) or np.any(tri >= len(xy))):
        raise ValueError("Invalid finite triangle geometry")
    a, b = (xy[tri[:, i]] - xy[tri[:, 0]] for i in (1, 2))
    det = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    if np.any(det == 0) or len(np.unique(np.sort(tri, axis=1), axis=0)) != len(tri):
        raise ValueError("Degenerate or duplicate triangles")
    gradient = np.empty((len(tri), 3, 2))
    gradient[:, 1] = np.c_[b[:, 1], -b[:, 0]] / det[:, None]
    gradient[:, 2] = np.c_[-a[:, 1], a[:, 0]] / det[:, None]
    gradient[:, 0] = -gradient[:, 1] - gradient[:, 2]
    return np.abs(det) / 2, gradient


def topology(xy, tri):
    owners = {}
    for cell, nodes in enumerate(tri):
        for a, b, opposite in ((nodes[0], nodes[1], nodes[2]), (nodes[1], nodes[2], nodes[0]),
                               (nodes[2], nodes[0], nodes[1])):
            key = tuple(sorted((int(a), int(b))))
            owners.setdefault(key, []).append((cell, int(opposite)))
    edges = np.array(sorted(owners), dtype=int)
    adjacency, signs = [], []
    for a, b in edges:
        oo = owners[(int(a), int(b))]
        if len(oo) > 2:
            raise ValueError("Nonmanifold edge")
        normal = np.array([xy[b, 1] - xy[a, 1], xy[a, 0] - xy[b, 0]])
        ss = [1 if np.dot(normal, xy[c] - xy[a]) < 0 else -1 for _, c in oo]
        if len(ss) == 2 and ss[0] == ss[1]:
            raise ValueError("Overlapping triangles on the same side of an edge")
        adjacency.append([cell for cell, _ in oo])
        signs.append(ss)
    return edges, adjacency, signs


def exact_product_flux(xy, edges, outward_sign, depth, velocity):
    """Exact integral of P1 depth times P1 velocity at a fully wet edge."""
    xy, depth, velocity = np.asarray(xy), np.asarray(depth), np.asarray(velocity)
    used = np.unique(edges)
    if not np.isfinite(depth[used]).all() or np.min(depth[used]) < .1 or not np.isfinite(velocity[used]).all():
        raise ValueError("Transport product requires finite H>=0.1m and velocities")
    a, b = np.asarray(edges, int).T
    normal = np.c_[xy[b, 1] - xy[a, 1], xy[a, 0] - xy[b, 0]] * np.asarray(outward_sign)[:, None]
    integral = ((2 * depth[a] + depth[b])[:, None] * velocity[a]
                + (depth[a] + 2 * depth[b])[:, None] * velocity[b]) / 6
    return (normal * integral).sum(axis=1)


def split_float32(values):
    values = np.asarray(values, dtype=float)
    hi = values.astype(np.float32)
    lo = (values - hi.astype(float)).astype(np.float32)
    if not np.isfinite(hi).all() or not np.isfinite(lo).all():
        raise ValueError("Nonfinite streamfunction serialization")
    return hi, lo


def interpolate_psi(left, right, bubble, fraction):
    if not 0 <= fraction <= 1:
        raise ValueError("No unsupported temporal extrapolation")
    return (1 - fraction) * left + fraction * right + 4 * fraction * (1 - fraction) * bubble


def interpolate_field(left, right, fraction):
    """Native f64 interpolation of both F32 endpoint arrays (NumPy2-safe)."""
    return (1 - fraction) * np.asarray(left, dtype=float) + fraction * np.asarray(right, dtype=float)


class Correction:
    def __init__(self, xy, tri, reference_depth, join, open_edges):
        self.xy, self.tri = np.asarray(xy, float), np.asarray(tri, int)
        self.area, self.gradient = elements(self.xy, self.tri)
        self.n = len(self.xy)
        if not np.array_equal(np.unique(self.tri), np.arange(self.n)):
            raise ValueError("Every node must belong to the mesh")
        ref = np.asarray(reference_depth, float)
        if ref.shape != (self.n,) or not np.isfinite(ref).all() or np.min(ref) < .1:
            raise ValueError("Finite positive reference depth>=0.1m is required")
        self.reference_h = ref[self.tri].mean(axis=1)
        self.edges, self.owners, self.signs = topology(self.xy, self.tri)
        by_edge = {tuple(edge): k for k, edge in enumerate(self.edges)}
        def indices(asked):
            keys = [tuple(sorted(edge)) for edge in np.asarray(asked, int).reshape(-1, 2)]
            if len(set(keys)) != len(keys) or any(key not in by_edge for key in keys):
                raise ValueError("Duplicate or unknown declared boundary edge")
            answer = np.array([by_edge[key] for key in keys], int)
            if any(len(self.owners[k]) != 1 for k in answer):
                raise ValueError("Declared boundary contains interior edges")
            return answer
        self.join, self.open = indices(join), indices(open_edges)
        if not len(self.join) or not len(self.open) or np.intersect1d(self.join, self.open).size:
            raise ValueError("Distinct nonempty join and open boundary are required")
        self.boundary = np.array([k for k, owner in enumerate(self.owners) if len(owner) == 1])
        self.land = np.setdiff1d(self.boundary, np.r_[self.join, self.open])
        self.fixed = np.r_[self.join, self.land]
        self.fixed_sign = np.array([self.signs[k][0] for k in self.fixed])
        self.interior = np.array([k for k, owner in enumerate(self.owners) if len(owner) == 2])
        # A constraint graph supplies an exact affine lift. Cycles are checked
        # explicitly rather than deleted by a least-squares residual tolerance.
        links = [[] for _ in range(self.n)]
        for row, (a, b) in enumerate(self.edges[self.fixed]):
            links[a].append((b, row, 1))
            links[b].append((a, row, -1))
        groups = np.full(self.n, -1, int)
        self.tree = []
        count = 0
        for root in range(self.n):
            if groups[root] != -1:
                continue
            groups[root] = count
            queue = [root]
            for parent in queue:
                for child, edge, sign in links[parent]:
                    if groups[child] == -1:
                        groups[child] = count
                        queue.append(child)
                        self.tree.append((parent, child, edge, sign))
            count += 1
        self.groups = groups
        e0, e1 = self.edges.T
        adjacency = coo_matrix((np.ones(2 * len(e0)), (np.r_[e0, e1], np.r_[e1, e0])), shape=(self.n, self.n)).tocsr()
        components, labels = connected_components(adjacency, directed=False)
        gauges = {groups[np.flatnonzero(labels == k)[0]] for k in range(components)}
        self.components = components
        free = [k for k in range(count) if k not in gauges]
        prolongation = coo_matrix((np.ones(self.n), (np.arange(self.n), groups)), shape=(self.n, count)).tocsr()
        self.prolongation = prolongation[:, free]
        local = self.area[:, None, None] / self.reference_h[:, None, None] * (self.gradient @ self.gradient.transpose(0, 2, 1))
        rows = np.repeat(self.tri, 3, axis=1).ravel()
        cols = np.tile(self.tri, (1, 3)).ravel()
        self.stiffness = coo_matrix((local.ravel(), (rows, cols)), shape=(self.n, self.n)).tocsr()
        reduced = (self.prolongation.T @ self.stiffness @ self.prolongation).tocsc()
        self.solve_reduced = factorized(reduced) if len(free) else None

    def solve(self, join_added_outflow):
        value = np.asarray(join_added_outflow, float)
        if value.shape != self.join.shape or not np.isfinite(value).all():
            raise ValueError("Finite discharge for every join edge is required")
        prescribed = np.r_[value, np.zeros(len(self.land))] * self.fixed_sign
        lift = np.zeros(self.n)
        for parent, child, edge, sign in self.tree:
            lift[child] = lift[parent] + sign * prescribed[edge]
        edge = self.edges[self.fixed]
        if np.max(np.abs(lift[edge[:, 1]] - lift[edge[:, 0]] - prescribed), initial=0.) > 1e-8:
            raise ValueError("Incompatible constrained boundary cycle; unsupported net hole flux")
        psi = lift.copy()
        if self.solve_reduced is not None:
            rhs = -self.prolongation.T @ (self.stiffness @ lift)
            psi += self.prolongation @ self.solve_reduced(rhs)
        if not np.isfinite(psi).all():
            raise ValueError("Nonfinite conservative correction")
        return psi

    def transport(self, psi):
        # Differences eliminate arbitrary gauge offsets before the gradient.
        p = np.asarray(psi)[self.tri]
        gradient = np.einsum("ti,tij->tj", p[:, 1:] - p[:, :1], self.gradient[:, 1:])
        return np.c_[gradient[:, 1], -gradient[:, 0]]

    def point_velocity(self, psi, depth, velocity, cells, barycentric):
        depth, velocity = np.asarray(depth), np.asarray(velocity)
        if not np.isfinite(depth).all() or np.min(depth) < .1:
            raise ValueError("Every participating H must be finite and>=0.1m")
        cells, weights = np.asarray(cells, int), np.asarray(barycentric, float)
        if np.any(weights < 0) or not np.allclose(weights.sum(axis=-1), 1., rtol=0, atol=1e-12):
            raise ValueError("Invalid barycentric support")
        nodes = self.tri[cells]
        h = (depth[nodes] * weights).sum(axis=-1)
        base = (velocity[nodes] * weights[..., None]).sum(axis=-2)
        return base + self.transport(psi)[cells] / h[..., None]
