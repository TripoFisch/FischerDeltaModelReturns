"""A signed triangle graph and conservative unit responses at 31 openings."""

from time import perf_counter

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu

from subframe_data import N

PAIR = np.array([[1, 2], [2, 0], [0, 1]])
SAFE = 0.10


def lengths(q):
    return np.linalg.norm(q, axis=-1)


def dot(a, b):
    return np.einsum("...j,...j->...", a, b)


def faces(tri, n):
    # First ownership sets the flux orientation. Never infer a normal from
    # numeric node ordering since a mesh can include either triangle winding.
    e = tri[:, PAIR].reshape(-1, 2)
    ids = e.min(1).astype(np.int64) * n + e.max(1)
    order = np.argsort(ids, kind="stable")
    val, first, count = np.unique(ids[order], return_index=True, return_counts=True)
    assert count.min() >= 1 and count.max() == 2
    left = order[first]
    right = np.where(count == 2, order[first + count - 1], -1)
    return val, left, right, e[left]


class Domain:
    def __init__(self, z, c):
        self.z = z
        n = len(z.x)
        assert len(c.m) == 6
        self.xy = np.column_stack((z.x, z.y))
        # A fixed analytic lower bound on each nodal depth. It uses force
        # amplitudes, not any archived future velocity or gauge outcome.
        low = z.depth - np.hypot(c.m[::2], c.m[1::2]).sum(axis=0)
        wet = (low[z.tri] >= SAFE).all(axis=1)
        candidates = np.flatnonzero(wet)

        def codes(pairs):
            return pairs.min(1).astype(np.int64) * n + pairs.max(1)

        sea = codes(z.sea)
        joining = codes(z.join)
        val, left, right, _ = faces(z.tri[candidates], n)
        i = np.flatnonzero(right >= 0)
        m = len(candidates)
        adjacent = coo_matrix(
            (np.ones(len(i)), (left[i] // 3, right[i] // 3)), shape=(m, m)
        )
        _, labels = connected_components(adjacent, directed=False)
        ocean = np.isin(val, sea)
        assert ocean.any()
        eligible = np.isin(labels, labels[left[ocean] // 3])
        self.orig = candidates[eligible]
        self.tri = z.tri[self.orig]
        self.size = len(self.tri)
        values, self.first, self.second, self.edges = faces(self.tri, n)
        self.joins = np.searchsorted(values, joining)
        available = (self.joins < len(values)) & (
            values[np.minimum(self.joins, len(values) - 1)] == joining
        )
        self.missing = np.flatnonzero(~available)
        self.sea = np.flatnonzero(np.isin(values, sea))
        self.internal = np.flatnonzero(self.second >= 0)
        self.stats = {
            "n_tri": len(z.tri),
            "wet": m,
            "retained": self.size,
            "components_retained": len(np.unique(labels[eligible])),
            "n_edges": len(self.edges),
            "sea_edges": len(self.sea),
            "unavailable_open_edges": int(len(sea) - len(self.sea)),
            "join_edges": len(joining),
            "missing_join_edges": self.missing.tolist(),
            "missing_owners": np.unique(z.owner[self.missing]).tolist(),
            "depth_bound_min_m": float(low[self.tri].min()),
        }
        if len(self.missing):
            return
        assert np.all(self.second[self.joins] < 0) and np.all(self.second[self.sea] < 0)
        assert not np.intersect1d(self.joins, self.sea).size
        self.shore = np.setdiff1d(
            np.flatnonzero(self.second < 0), np.r_[self.joins, self.sea]
        )
        cc = self.xy[self.tri].mean(axis=1)
        self.centre = cc
        self.mid = self.xy[self.edges].mean(axis=1)
        edge = self.xy[self.edges[:, 1]] - self.xy[self.edges[:, 0]]
        self.width = lengths(edge)
        self.tangent = edge / self.width[:, None]
        normal = np.column_stack((edge[:, 1], -edge[:, 0]))
        normal[dot(normal, self.mid - cc[self.first // 3]) < 0] *= -1.0
        self.normal = normal
        self.area2 = np.abs(dot(normal, self.mid - cc[self.first // 3])) * 3.0
        assert self.area2.min() > 0.0
        p = self.xy[self.tri]
        xy = p[:, 1] - p[:, 0]
        xz = p[:, 2] - p[:, 0]
        self.double = abs(xy[:, 0] * xz[:, 1] - xy[:, 1] * xz[:, 0])
        assert np.allclose(
            self.double[self.first // 3], self.area2, atol=1.0e-5, rtol=1.0e-7
        )
        self.hface = z.depth[self.edges].mean(axis=1)
        self.hcell = z.depth[self.tri].mean(axis=1)
        self.low = low[self.edges].mean(axis=1)
        self.incident = np.flatnonzero(
            np.any(np.isin(self.tri, np.unique(z.join)), axis=1)
        )
        self.new = np.flatnonzero(
            np.any(np.isin(self.tri, np.unique(z.join[z.owner >= 25])), axis=1)
        )
        self.opening = np.unique(self.first[self.joins] // 3)
        self.stats.update(
            ring=len(self.incident),
            new_ring=len(self.new),
            contact_cells=len(self.opening),
        )
        area = (self.hface * self.width)[self.joins]
        weights = area / np.bincount(z.owner, weights=area)[z.owner]
        self.port = np.eye(N)[z.owner] * weights[:, None]
        assert np.allclose(self.port.sum(0), 1)
        self.rhs = np.zeros((self.size, N))
        np.add.at(self.rhs, self.first[self.joins] // 3, self.port)
        assert np.allclose(self.rhs.sum(0), 1)
        self.free = np.r_[self.internal, self.sea]
        a = self.first[self.free] // 3
        b = self.second[self.internal] // 3
        self.graph = coo_matrix(
            (
                np.r_[np.ones(len(a)), -np.ones(len(b))],
                (np.r_[a, b], np.r_[np.arange(len(a)), np.arange(len(b))]),
            ),
            shape=(self.size, len(a)),
        ).tocsr()
        dist = np.r_[
            lengths(cc[a[: len(b)]] - cc[b]),
            lengths(cc[a[len(b) :]] - self.mid[self.sea]),
        ]
        self.conductance = (self.width * self.hface)[self.free] / dist

    def unit(self, model):
        start = perf_counter()
        q = np.zeros((len(self.edges), N))
        q[self.joins] = -self.port
        if model != "opening":
            weight = (
                self.conductance
                if model == "geometry"
                else np.ones_like(self.conductance)
            )
            A = self.graph.multiply(weight) @ self.graph.T
            solver = splu(A.tocsc())
            p = solver.solve(self.rhs)
            q[self.free] = (self.graph.T @ p) * weight[:, None]
            del A, solver, p
        flow = np.zeros((3 * self.size, N))
        flow[self.first] = q
        i = self.internal
        flow[self.second[i]] = -q[i]
        flow = flow.reshape(self.size, 3, N)
        residual = flow.sum(axis=1)
        # Raviart-Thomas basis. A residual creates a linear expansion term
        # about the centroid. Retain that defect for the opening-only control.
        carrier = (
            np.einsum("evk,evd->edk", flow, self.centre[:, None, :] - self.xy[self.tri])
            / self.double[:, None, None]
        )
        del flow

        def trace(which, ids):
            cell = which[ids] // 3
            t = np.einsum("id,idk->ik", self.normal[ids], carrier[cell])
            scale = (
                dot(self.normal[ids], self.mid[ids] - self.centre[cell])
                / self.double[cell]
            )
            return t + scale[:, None] * residual[cell]

        recovered = trace(self.first, self.joins)
        port = np.zeros((N, N))
        np.add.at(port, self.z.owner, -recovered)
        sea = trace(self.first, self.sea).sum(axis=0)
        bank = trace(self.first, self.shore)
        own = trace(self.first, i)
        neighbour = trace(self.second, i)
        checks = {
            "imbalance": float(abs(residual).max()),
            "normal": float(abs(own - neighbour).max()),
            "shore": float(abs(bank).max()),
            "unit_contact": float(abs(port - np.eye(N)).max()),
            "release_to_sea": sea.tolist(),
            "residual_sum_abs": abs(residual).sum(axis=0).tolist(),
            "basis_bytes": carrier.nbytes,
            "construction_s": perf_counter() - start,
        }
        return carrier, port, sea, checks
