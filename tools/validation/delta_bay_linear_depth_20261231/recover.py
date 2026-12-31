"""Boundary recovery experiments. Runtime code and original fields are read only."""

from __future__ import annotations

import numpy as np
from fdmr_plugins.fvcom.correct import _BoundaryTrace, _PotentialFlow
from fdmr_plugins.fvcom.flux import edge_normals
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import factorized, spsolve


def require(condition, why):
    if not condition:
        raise ValueError(why)


def weights(a, b):
    """Integrals of max(0,linear depth) times each linear nodal basis on [0,1]."""
    full = (a > 0) & (b > 0)
    left = (a > 0) & ~full
    right = (b > 0) & ~full
    x = np.where(full, (2 * a + b) / 6.0, 0.0)
    y = np.where(full, (a + 2 * b) / 6.0, 0.0)
    for mask, h, d, u, v in ((left, a, b, x, y), (right, b, a, y, x)):
        ratio = h[mask] / (h[mask] - d[mask])
        area = h[mask] * ratio / 2.0
        u[mask] = area * (1 - ratio / 3.0)
        v[mask] = area * ratio / 3.0
    return x, y


def component(edges, normal, n, a, b):
    """Map nodal u,v to the average normal speed at each edge, with given weights."""
    i, j = edges.T
    x, y = normal.T
    values = np.column_stack([x * a, x * b, y * a, y * b])
    cols = np.column_stack([i, j, i + n, j + n])
    rows = np.repeat(np.arange(len(i)), 4)
    return coo_matrix((values.ravel(), (rows, cols.ravel())), shape=(len(i), 2 * n)).tocsr()


class Solver:
    def __init__(self, mesh, inlet, outlet, seg):
        self.mesh = mesh
        self.seg = seg
        self.source = np.asarray(mesh.edges[inlet], int)
        self.ocean = np.asarray(mesh.edges[outlet], int)
        self.potential = _PotentialFlow(mesh, self.ocean)
        self.trace = trace = _BoundaryTrace(mesh, self.source, self.ocean)
        self.edges = e = trace.edges
        self.inlet, self.outlet = trace.join, trace.sea
        self.port = np.r_[trace.join, trace.sea]
        self.wall = np.setdiff1d(np.arange(len(e)), self.port)
        self.normals = edge_normals(mesh, e)[:, 2:] / trace.length[:, None]
        self.n = len(mesh.x)
        self.normal_diff = component(e[self.port], self.normals[self.port], self.n, 1.0, -1.0)
        self.group = np.zeros(
            (max(seg) + 1 + (1 if outlet == "open" else len(trace.sea)), len(self.port))
        )
        self.group[seg, np.arange(len(seg))] = 1
        if outlet == "open":
            self.group[-1, len(seg) :] = 1
        else:
            self.group[max(seg) + 1 :, len(seg) :] = np.eye(len(trace.sea))
        self.projectors = {}
        # Stable small least squares per boundary node, including nonmanifold junctions.
        incident = {}
        for j, pair in enumerate(e):
            for i in pair:
                incident.setdefault(int(i), []).append(j)
        rows, cols, vals = [], [], []
        for n, look in incident.items():
            pinv = np.linalg.pinv(self.normals[look], rcond=1e-10)
            for index, k in enumerate(look):
                rows.extend((n, n + self.n))
                cols.extend((k, k))
                vals.extend(pinv[:, index])
        self.pin = coo_matrix((vals, (rows, cols)), shape=(2 * self.n, len(e))).tocsr()

    def pressure(self, h, wanted):
        trace = self.trace
        a, b = self.edges.T
        area = trace.length * np.maximum((h[a] + h[b]) / 2, 0)
        require(np.all(h[self.edges[self.port]] > 0), "dry exchange")
        wet = area[self.inlet]
        size = np.bincount(self.seg, wet, minlength=len(wanted))
        require(np.all(size > 0), "missing mouth")
        incoming = wet * (wanted / size)[self.seg]
        uv, reaction = self.potential.solve(h, self.source, incoming)
        vel = trace.recover(uv, area, incoming, reaction, h > 0)
        result = np.zeros(len(area))
        result[self.inlet] = -incoming
        x, y = self.edges[self.outlet].T
        cross = area[self.outlet]
        nodal = np.bincount(np.r_[x, y], np.tile(cross, 2), minlength=self.n)
        share = np.divide(reaction, nodal, out=np.zeros(self.n), where=nodal > 0)
        result[self.outlet] = cross * (share[x] + share[y])
        require(abs(result.sum()) < 1e-5, "unbalanced pressure")
        return vel, area, result

    def integral(self, uv, h, target):
        """Minimum Euclidean edit with an exact integrated normal constraint per wet edge."""
        i, j = self.edges.T
        l, r = weights(h[i], h[j])
        wet = l + r > 0
        scale = l[wet] + r[wet]
        matrix = component(
            self.edges[wet], self.normals[wet], self.n, l[wet] / scale, r[wet] / scale
        )
        active = np.tile(h > 0, 2)
        matrix = matrix[:, active]
        desired = target[wet] / (self.trace.length[wet] * scale)
        actual = uv.ravel().copy()
        residual = desired - matrix @ actual[active]
        actual[active] += matrix.T @ spsolve((matrix @ matrix.T).tocsc(), residual)
        require(np.isfinite(actual).all(), "singular depth-weighted trace")
        return actual.reshape(uv.shape)

    def endpoint(self, uv, h, area, target):
        """Stress test. Require each incident boundary normal at the node itself."""
        want = np.divide(target, area, out=np.zeros_like(target), where=area > 0)
        # For each normal feed its endpoint-specific residual to the node's left inverse.
        # The same result is obtained by retaining the tangential null space at that node.
        u = np.zeros_like(uv)
        projected = (self.pin @ want).reshape(uv.shape)
        rows = self.pin.tocoo()
        n = rows.row % self.n
        actual_normal = (self.normals[rows.col] * uv[:, n].T).sum(axis=1)
        off = np.bincount(rows.row, weights=rows.data * actual_normal, minlength=2 * self.n)
        u[:] = uv + projected - off.reshape(uv.shape)
        u[:, h <= 0] = 0.0
        return u

    def projector(self, h, area):
        """Return P D^T for D endpoint differences, P the midpoint-preserving projector."""
        active = np.tile(h > 0, 2)
        wet = area > 0
        key = (active.tobytes(), wet.tobytes())
        if key not in self.projectors:
            normal = self.trace.normal[wet][:, active]
            differences = self.normal_diff[:, active]
            solve = factorized((normal @ normal.T).tocsc())
            local = differences.T.toarray() - normal.T @ solve((normal @ differences.T).toarray())
            response = np.zeros((len(active), len(self.port)))
            response[active] = local
            require(abs(normal @ local).max() < 1e-7, "failed midpoint constraint projection")
            self.projectors[key] = (response, self.normal_diff @ response)
        return self.projectors[key]

    def combined(self, uv, h, area):
        """Try simultaneous exact and unit-regularized integrated port constraints."""
        response, gram = self.projector(h, area)
        a, b = self.edges[self.port].T
        weight = self.trace.length[self.port] * (h[a] - h[b]) / 12.0
        grouped = self.group * weight
        scale = np.linalg.norm(grouped, axis=1)
        use = scale > 0.0
        unit = grouped[use] / scale[use, None]
        small = unit @ gram @ unit.T
        rhs = unit @ (self.normal_diff @ uv.ravel())
        value = np.linalg.lstsq(small, rhs, rcond=1e-10)[0]
        limited = np.linalg.solve(small + np.eye(len(rhs)), rhs)
        corrections = response @ (unit.T @ np.column_stack((value, limited)))
        return [uv - corrections[:, k].reshape(uv.shape) for k in (0, 1)]

    def compute(self, depth, target):
        expected = []
        result = {k: [] for k in ("pressure", "linear", "endpoint", "both", "bounded")}
        for h, wanted in zip(depth, target, strict=True):
            uv, area, q = self.pressure(h, wanted)
            expected.append(q)
            result["pressure"].append(uv)
            result["linear"].append(self.integral(uv, h, q))
            result["endpoint"].append(self.endpoint(uv, h, area, q))
            exact, limited = self.combined(uv, h, area)
            result["both"].append(exact)
            result["bounded"].append(limited)
        return np.array(expected), {k: np.array(v) for k, v in result.items()}
