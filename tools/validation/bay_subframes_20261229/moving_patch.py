"""Patch preconditioners for the actual partly submerged pressure equations.

The still-water inverse is a preconditioner only. The current right-hand
side, stiffness, active nodes, reactions and projection follow the direct
pressure implementation. Any rejected iteration returns to that solver.
"""

import numpy as np
from fdmr_plugins.fvcom.correct import _PotentialFlow
from pcg_step import TrialPressure
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import LinearOperator, cg, splu

PATCHES = ("restrict", "add", "compose")


class TidePatch(TrialPressure):
    def __init__(self, z, sea, kind):
        super().__init__(z, sea)
        assert kind in PATCHES
        self.kind = kind
        self.diagnostics = []

    def preconditioner(self, depth, wet, free, a, report):
        # Restrict the SPD inverse by zero extension and matching gather.
        # A wet node that was a still-water ocean node is ineligible.
        m = np.searchsorted(self.free, free)
        if m.max() >= len(self.free) or not np.array_equal(self.free[m], free):
            raise ArithmeticError("changed open faces")

        def apply(r):
            full = np.zeros(len(self.free))
            full[m] = r
            return self.factors.solve(full)[m]

        if self.kind == "restrict":
            return LinearOperator(a.shape, matvec=apply, dtype=float)
        flagged = depth < 0.5 * self.base
        flagged[self.tri[~wet[self.tri].all(axis=1)]] = True
        ix = np.flatnonzero(flagged[free])
        report["patch"] = len(ix)
        if not ix.size:
            return LinearOperator(a.shape, matvec=apply, dtype=float)
        coupling = a[ix, :].tocsr()
        direct = splu(coupling[:, ix].tocsc()).solve

        def patch(r):
            out = np.zeros_like(r)
            out[ix] = direct(r[ix])
            return out

        def action(r):
            first = patch(r)
            if self.kind == "add":
                return first + apply(r)
            ambient = apply(r - a @ first)
            # B + (I - B A) M (I - A B) preserves symmetry for CG.
            ambient[ix] -= direct(coupling @ ambient)
            return first + ambient

        return LinearOperator(a.shape, matvec=action, dtype=float)

    def solve(self, depth, join, inflow):
        if depth.min() >= 0.1:
            return super().solve(depth, join, inflow)
        info = {"minimum": float(depth.min()), "it": 0}
        self.diagnostics.append(info)

        def fallback(reason):
            info["fallback"] = reason
            self.count[reason] += 1
            return _PotentialFlow.solve(self, depth, join, inflow)

        if self.full is None:
            try:
                self.full = self.setup()
            except (RuntimeError, ArithmeticError):
                self.full = False
        if not self.full:
            return fallback("unsupported base")
        wet = depth > 0.0
        info["dry"] = int((~wet).sum())
        shares = wet[join].astype(float)
        shares /= np.maximum(shares.sum(axis=1, keepdims=True), 1.0)
        rhs = np.bincount(
            join.ravel(), (shares * inflow[:, None]).ravel(), minlength=self.n
        )
        if wet.all():
            gradient, area, node_area = self.gradient, self.area, self.node_area
            local = self.stiffness * depth[self.tri].mean(axis=1)[:, None, None]
        else:
            gradient, area, local = self._wet_elements(depth)
            node_area = np.bincount(
                self.tri.ravel(), np.repeat(area, 3), minlength=self.n
            )
        k = coo_matrix(
            (local.ravel(), (self.rows, self.cols)), shape=(self.n, self.n)
        ).tocsr()
        k.eliminate_zeros()
        _, ids = connected_components(k, directed=False)
        fixed = np.unique(self.sea[depth[self.sea].mean(axis=1) > 0])
        fixed = fixed[wet[fixed]]
        drains = np.isin(ids, ids[fixed])
        if np.any((shares * abs(inflow[:, None]) > 0) & ~drains[join]):
            return fallback("closed component")
        f = np.setdiff1d(np.flatnonzero(wet & drains), fixed)
        if not len(f):
            return fallback("empty")
        a = k[f, :][:, f].tocsr()

        def count(_):
            info["it"] += 1

        try:
            m = self.preconditioner(depth, wet, f, a, info)
            p, status = cg(
                a, rhs[f], M=m, rtol=1.0e-11, atol=0.0, maxiter=60, callback=count
            )
        except (RuntimeError, ArithmeticError):
            return fallback("inverse")
        err = float(
            np.linalg.norm(a @ p - rhs[f]) / max(np.linalg.norm(rhs[f]), 1.0e-12)
        )
        if not np.isfinite(err):
            return fallback("nonfinite")
        info["trial_residual"] = err
        if status or err > 1.0e-7:
            return fallback("stalled")
        self.worst = max(self.worst, err)
        self.count["shallow"] += 1
        phi = np.zeros(self.n)
        phi[f] = p
        velocity = -np.einsum("ti,tij->tj", phi[self.tri], gradient)
        uv = np.stack(
            [
                np.bincount(self.tri.ravel(), np.repeat(v * area, 3), minlength=self.n)
                for v in velocity.T
            ]
        ) / np.where(node_area > 0, node_area, 1.0)
        uv[:, ~wet] = 0
        return uv, rhs - k @ phi
