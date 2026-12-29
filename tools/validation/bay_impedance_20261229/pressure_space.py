"""Independent pressure-space alternatives. Direct production solves form the reference."""

from __future__ import annotations

import numpy as np
from fdmr_plugins.fvcom.correct import _BoundaryTrace, _PotentialFlow, match_crossings
from fdmr_plugins.fvcom.flux import edge_flux, edge_normals
from scipy.linalg import qr, solve
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import LinearOperator, cg, splu


def matrix(base, field):
    # Do not eliminate explicit zeros. Every modal stiffness has identical sparsity.
    block = base.stiffness * field[base.tri].mean(1)[:, None, None]
    return coo_matrix(
        (block.ravel(), (base.rows, base.cols)), shape=(base.n, base.n)
    ).tocsr()


class Core:
    """One active wet topology. Any dry change returns to the direct reference."""

    def __init__(self, z, c):
        self.z = z
        self.native = _PotentialFlow(z, z.sea)
        self.trace = _BoundaryTrace(z, z.join, z.sea)
        b = self.native
        assert np.all(z.depth > 0)
        self.fixed = np.unique(z.sea)
        self.free = np.setdiff1d(np.arange(len(z.x)), self.fixed)
        self.normal = edge_normals(z, z.join.tolist())
        self.source = np.zeros((len(z.x), len(z.join)))
        self.source[z.join[:, 0], np.arange(len(z.join))] = 0.5
        self.source[z.join[:, 1], np.arange(len(z.join))] = 0.5
        assert self.source[self.fixed].sum() == 0.0
        self.B = self.source[self.free]
        self.matrices = [matrix(b, field) for field in (z.depth, *c.m)]
        self.cores = [v[self.free, :][:, self.free].tocsr() for v in self.matrices]
        for v in self.cores[1:]:
            assert np.array_equal(v.indices, self.cores[0].indices) and np.array_equal(
                v.indptr, self.cores[0].indptr
            )
        self.coeff = np.stack([v.data for v in self.cores[1:]])
        self.temp = self.cores[0].copy()
        self.solve = splu(self.cores[0].tocsc()).solve
        self.pre = LinearOperator(self.temp.shape, matvec=self.solve, dtype=float)
        self.initial = self.solve(self.B)
        self.base_area = self.area(z.depth)
        self.map = self.fraction(self.base_area)
        self.bold = self.initial @ self.map
        self.fixed_impulse = self.join_basis()
        self.nodes = self.nodal_basis(self.initial)
        self.sea_response = -(self.matrices[0][:, self.free] @ self.initial)

    def area(self, h):
        edge = self.trace.edges
        return self.trace.length * (h[edge[:, 0]] + h[edge[:, 1]]) * 0.5

    def fraction(self, area):
        width = area[self.trace.join]
        total = np.bincount(self.z.owner, weights=width)
        assert (total > 0).all()
        return np.eye(len(total))[self.z.owner] * (width / total[self.z.owner])[:, None]

    def ambient(self, u, level):
        q = -edge_flux(self.z, self.normal, u[:, 0], u[:, 1], level)
        return np.bincount(self.z.owner, weights=q)

    def velocity(self, p):
        b = self.native
        phi = np.zeros(b.n)
        phi[self.free] = p
        fields = -np.einsum("ti,tij->tj", phi[b.tri], b.gradient)
        return (
            np.stack(
                [
                    np.bincount(b.tri.ravel(), np.repeat(b.area * v, 3), minlength=b.n)
                    for v in fields.T
                ]
            )
            / b.node_area
        )

    def nodal_basis(self, cols):
        n = len(self.z.x)
        values = np.empty((2 * n, cols.shape[1]))
        for i in range(cols.shape[1]):
            values[:, i] = self.velocity(cols[:, i]).ravel()
        return values

    def boundary(self, coeff, area, rate, sea, h):
        assert coeff.flags.c_contiguous
        return self.trace.recover(coeff, area, rate, sea, h > 0.0)

    def join_basis(self):
        out = []
        old = self.bold
        sea = -(self.matrices[0][:, self.free] @ old)
        for j in range(old.shape[1]):
            vec = self.velocity(old[:, j])
            values = self.boundary(
                vec, self.base_area, self.map[:, j], sea[:, j], self.z.depth
            )
            out.append(values.ravel())
        return np.column_stack(out)

    def instant(self, a):
        self.temp.data[:] = self.cores[0].data + a @ self.coeff
        return self.temp

    def reaction(self, p, a):
        phi = np.zeros(self.native.n)
        phi[self.free] = p
        # Multiplication on all rows enables checking interior residual separately.
        out = self.matrices[0] @ phi
        for weight, op in zip(a, self.matrices[1:], strict=True):
            out += weight * (op @ phi)
        return -out

    def impulse_check(self):
        z = self.z
        n = self.map.shape[1]
        ts = np.arange(n)
        q = np.eye(n)
        data = {
            j: {
                "u": np.zeros(len(z.x)),
                "v": np.zeros(len(z.x)),
                "level": np.zeros(len(z.x)),
            }
            for j in ts
        }
        d = match_crossings(z, z.join.tolist(), z.sea.tolist(), z.cc, data, ts, ts, q)
        pulses = np.column_stack(
            [np.r_[d["data"][j]["u"], d["data"][j]["v"]] for j in ts]
        )
        return float(abs(pulses - self.fixed_impulse).max())

    def lift(self, mode, a, h, flow, reduced=None):
        area = self.area(h)
        rate = self.fraction(area) @ flow
        count = 0
        if mode in ("stale", "scale"):
            u = (self.fixed_impulse @ flow).reshape(2, -1)
            if mode == "scale":
                u *= self.z.depth / h
            return self.bold @ flow, u, rate, count
        if mode in ("boundary", "scaled"):
            p = self.initial @ rate
            u = (self.nodes @ rate).reshape(2, -1)
            sea = self.sea_response @ rate
            if mode == "scaled":
                u *= self.z.depth / h
        elif mode == "iterate":

            def recorder(_):
                nonlocal count
                count += 1

            p, code = cg(
                self.instant(a),
                self.B @ rate,
                M=self.pre,
                rtol=1.0e-11,
                atol=0.0,
                maxiter=60,
                callback=recorder,
            )
            if code:
                raise ArithmeticError(f"CG failed at iteration {code}")
            u = self.velocity(p)
            sea = self.reaction(p, a)
        elif mode.startswith("degree"):
            p, u, sea = reduced.simulate(a, rate)
        else:
            raise ValueError(mode)
        return p, self.boundary(u, area, rate, sea, h), rate, count


class Reduced:
    """Spatial derivatives of join potential responses yield a Galerkin trial space."""

    def __init__(self, core, degree):
        self.degree = degree
        self.fixed = core.fixed
        self.n = core.native.n
        first = core.initial
        columns = [np.ones((len(core.free), 1)), first]
        if degree >= 1:
            derivatives = [-core.solve(v @ first) for v in core.cores[1:]]
            columns.extend(derivatives)
        if degree >= 2:
            for i, op in enumerate(core.cores[1:]):
                for j in range(i, len(derivatives)):
                    q = op @ derivatives[j] + core.cores[j + 1] @ derivatives[i]
                    columns.append(-core.solve(q))
        stack = np.column_stack(columns)
        del columns
        q, r, _ = qr(stack, mode="economic", pivoting=True, check_finite=True)
        sig = abs(np.diag(r))
        rank = int((sig > sig.max() * 1.0e-11).sum())
        self.phi = np.ascontiguousarray(q[:, :rank])
        self.meta = {
            "count": stack.shape[1],
            "rank": rank,
            "threshold": float(sig.max() * 1.0e-11),
        }
        del stack, q, r
        self.inner = np.stack([self.phi.T @ (v @ self.phi) for v in core.cores])
        self.rhs = self.phi.T @ core.B
        self.uv = core.nodal_basis(self.phi)
        self.outward = np.stack(
            [-(v[self.fixed, :][:, core.free] @ self.phi) for v in core.matrices]
        )
        self.meta["bytes"] = sum(
            v.nbytes for v in (self.phi, self.inner, self.rhs, self.uv, self.outward)
        )

    def simulate(self, a, rate):
        weights = np.r_[1.0, a]
        lhs = np.einsum("i,ijk->jk", weights, self.inner)
        coord = solve(lhs, self.rhs @ rate, assume_a="pos")
        potential = self.phi @ coord
        uv = (self.uv @ coord).reshape(2, self.n)
        sea = np.zeros(self.n)
        sea[self.fixed] = np.einsum("i,ijk->jk", weights, self.outward) @ coord
        return potential, uv, sea
