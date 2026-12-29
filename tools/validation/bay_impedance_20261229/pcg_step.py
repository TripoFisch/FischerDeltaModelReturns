"""Research-only replacement of the potential arithmetic on fully wet steps."""

from collections import Counter

import numpy as np
from fdmr_plugins.fvcom.correct import _PotentialFlow
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import LinearOperator, cg, splu


class TrialPressure(_PotentialFlow):
    def __init__(self, c, sea):
        super().__init__(c, sea)
        self.base = np.array(c.depth, dtype=float)
        self.full = None
        self.count = Counter()
        self.steps = []
        self.worst = 0.0

    def setup(self):
        if self.base.min() < 0.1:
            return False
        # Each nonzero of the fully wet stiffness is a linear combination
        # of static nodal depths. Precompute that map once for this mesh.
        keys = self.rows.astype(np.int64) * self.n + self.cols
        unique, inv = np.unique(keys, return_inverse=True)
        i, j = divmod(unique, self.n)
        self.matrix = coo_matrix(
            (np.ones(len(i)), (i, j)), shape=(self.n, self.n)
        ).tocsr()
        assert np.array_equal(self.matrix.indices, j)
        vals = np.repeat(self.stiffness.ravel() / 3.0, 3)
        loc = np.repeat(self.tri, 9, axis=0).ravel()
        self.coefficients = coo_matrix(
            (vals, (np.repeat(inv, 3), loc)), shape=(len(i), self.n)
        ).tocsr()
        self.matrix.data[:] = self.coefficients @ self.base
        graph = self.matrix.copy()
        graph.eliminate_zeros()
        _, ids = connected_components(graph, directed=False)
        fixed = np.unique(self.sea)
        if not np.all(np.isin(ids, ids[fixed])):
            return False
        self.free = np.setdiff1d(np.arange(self.n), fixed)
        if not len(self.free):
            return False
        k = self.matrix[self.free, :][:, self.free]
        self.factors = splu(k.tocsc())
        self.pre = LinearOperator(k.shape, matvec=self.factors.solve, dtype=float)
        return True

    def solve(self, depth, join, inflow):
        if depth.min() < 0.1:
            self.count["dry_or_shallow"] += 1
            return super().solve(depth, join, inflow)
        if self.full is None:
            try:
                self.full = self.setup()
            except (RuntimeError, ArithmeticError):
                self.full = False
        if not self.full:
            self.count["unsupported_base"] += 1
            return super().solve(depth, join, inflow)
        self.matrix.data[:] = self.coefficients @ depth
        rhs = np.bincount(join.ravel(), np.repeat(0.5 * inflow, 2), minlength=self.n)
        f = self.free
        it = 0

        def clock(_):
            nonlocal it
            it += 1

        step = self.matrix[f, :][:, f]
        p, status = cg(
            step, rhs[f], M=self.pre, rtol=1.0e-11, atol=0.0, maxiter=60, callback=clock
        )
        err = np.linalg.norm(step @ p - rhs[f]) / max(np.linalg.norm(rhs[f]), 1.0e-12)
        if status or not np.isfinite(err) or err > 1.0e-7:
            self.count["convergence"] += 1
            return super().solve(depth, join, inflow)
        self.worst = max(self.worst, float(err))
        self.steps.append(it)
        self.count["iterative"] += 1
        phi = np.zeros(self.n)
        phi[f] = p
        cell = -np.einsum("ti,tij->tj", phi[self.tri], self.gradient)
        uv = (
            np.stack(
                [
                    np.bincount(
                        self.tri.ravel(), np.repeat(v * self.area, 3), minlength=self.n
                    )
                    for v in cell.T
                ]
            )
            / self.node_area
        )
        return uv, rhs - self.matrix @ phi
