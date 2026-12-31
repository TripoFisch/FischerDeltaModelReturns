"""Conservative discharge correction for historical water-age fields.

Every frame uses its actual wet area. A small Galerkin space can reuse
previous pressure solutions while the domain stays wet. A fresh solve
provides each new profile and handles changes in wet connectivity.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from .correct import _BoundaryTrace, _PotentialFlow
from .mesh import Coarse


class HistoricalOutflow:
    """A pressure library for one mesh, owned by one historical replay."""

    def __init__(self, coarse: Coarse, join: Sequence[Sequence[int]], sea: Sequence[Sequence[int]]):
        self.depth = np.asarray(coarse.depth, dtype=float)
        self.join = np.asarray(join, dtype=int)
        self.potential = _PotentialFlow(coarse, sea)
        self.trace = _BoundaryTrace(coarse, join, sea)
        self.library = _PressureLibrary(self.potential, self.join, self.depth)

    def velocity(self, level: np.ndarray, discharge: float) -> np.ndarray:
        """Velocity increment in m/s. Positive discharge enters through the join."""
        if discharge == 0:
            return np.zeros((2, len(self.depth)))
        depth = self.depth + level
        a, b = self.trace.edges.T
        area = self.trace.length * np.maximum((depth[a] + depth[b]) / 2, 0.)
        crossing = area[self.trace.join]
        if crossing.sum() <= 0:
            raise ValueError("nonzero historical outflow at a dry crossing")
        shares = crossing / crossing.sum()

        uv, reaction = self.library.unit_flow(depth, shares)
        # Averaging triangle gradients at nodes loses flux through the
        # openings and can drive water across land. Restore all wet faces.
        return self.trace.recover(uv * discharge, area, shares * discharge,
                                  reaction * discharge, depth > 0)


class _PressureLibrary:
    """Project the unit-flow problem onto a bounded set of past solutions.

    See the registered Bay exchange trials of 31 December 2026 for the
    range, energy and reaction gates. No forecasts or observations enter
    this approximation. Only the mesh, unit source shares and levels do.
    """

    capacity = 12
    tolerance = 0.005

    def __init__(self, potential, join, depth):
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        from scipy.sparse.linalg import factorized

        self.flow, self.join = potential, join
        p = potential
        self.sea = np.unique(p.sea)
        self.free = np.setdiff1d(np.arange(p.n), self.sea)
        self.basis = np.empty((p.n, 0))
        self.solve = None
        if not np.all(depth > 0) or not len(self.free):
            return
        self.reference = depth[p.tri].mean(axis=1)
        local = p.stiffness * self.reference[:, None, None]
        self.k0 = coo_matrix((local.ravel(), (p.rows, p.cols)), shape=(p.n, p.n)).tocsr()
        self.k0.eliminate_zeros()
        _, component = connected_components(self.k0, directed=False)
        if np.all(np.isin(component, component[self.sea])):
            try:
                self.solve = factorized(self.k0[self.free][:, self.free].tocsc())
            except RuntimeError:
                # A singular reference cannot certify any projected field.
                # The direct solver will still check each actual wet graph.
                self.solve = None

    def unit_flow(self, depth, shares):
        if self.solve is None or np.any(depth <= 0):
            return self.flow.solve(depth, self.join, shares)
        h = depth[self.flow.tri].mean(axis=1)
        ratio = h / self.reference
        # Bound the condition number relative to the still-water problem.
        if ratio.min() < 0.25 or ratio.max() > 4.:
            return self.flow.solve(depth, self.join, shares)
        if self.basis.shape[1]:
            solution = self._project(h, ratio.min(), shares)
            if solution is not None:
                return solution
        uv, reaction, pressure = self.flow.solve_with_pressure(depth, self.join, shares)
        self._remember(pressure)
        return uv, reaction

    def _remember(self, pressure):
        """Twice orthogonalize in the reference energy metric."""
        if self.basis.shape[1] >= self.capacity:
            return
        v = pressure.copy()
        for _ in range(2):
            v -= self.basis @ (self.basis.T @ (self.k0 @ v))
        energy = v @ (self.k0 @ v)
        if energy <= 1e-13 * (pressure @ (self.k0 @ pressure)):
            return
        self.basis = np.column_stack((self.basis, v / np.sqrt(energy)))
        # The reduced stiffness is a depth-weighted sum of these small
        # per-triangle matrices, reusable until another profile is added.
        p = self.flow
        g = np.einsum("tik,tij->tjk", self.basis[p.tri], p.gradient)
        energy = np.einsum("tik,til,t->tkl", g, g, p.area)
        self.energy = np.ascontiguousarray(energy.reshape(len(p.tri), -1))

    def _project(self, h, minimum_ratio, shares):
        p = self.flow
        size = self.basis.shape[1]
        rhs = np.bincount(self.join.ravel(), np.repeat(shares / 2, 2), minlength=p.n)
        matrix = (h @ self.energy).reshape(size, size)
        try:
            pressure = self.basis @ np.linalg.solve(matrix, self.basis.T @ rhs)
        except np.linalg.LinAlgError:
            return None
        gradient = np.einsum("ti,tij->tj", pressure[p.tri], p.gradient)
        local = np.einsum("tj,tij,t->ti", gradient, p.gradient, p.area * h)
        residual = rhs - np.bincount(p.tri.ravel(), local.ravel(), minlength=p.n)
        ocean = residual[self.sea]
        if np.any(ocean < -1e-12) or abs(ocean.sum() - 1.) > 0.02:
            return None

        # K >= minimum_ratio * K0 on the free nodes. The residual's dual
        # energy bounds squared pressure error, while projected energy is
        # a lower bound for that of the full solution.
        defect = residual[self.free]
        projected = rhs @ pressure
        bound = defect @ self.solve(defect)
        if not (projected > 0 and 0 <= bound <= self.tolerance**2 * minimum_ratio * projected):
            return None

        reaction = np.zeros(p.n)
        reaction[self.sea] = ocean / ocean.sum()
        return p.nodal_velocity(-gradient, p.area, p.node_area), reaction
