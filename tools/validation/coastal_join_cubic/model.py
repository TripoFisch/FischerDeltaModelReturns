"""C0 cubic Bernstein streamfunction carrying a quadratic conservative flux."""
from __future__ import annotations

import math

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import factorized

from tools.validation.coastal_flux_e3.method import Correction as P1Correction
from tools.validation.coastal_flux_e4.method import quadrature
from tools.validation.coastal_join_constraints.raw_method import RawInputs

EXPONENTS = np.array([(3, 0, 0), (0, 3, 0), (0, 0, 3), (2, 1, 0), (1, 2, 0),
                      (0, 2, 1), (0, 1, 2), (1, 0, 2), (2, 0, 1), (1, 1, 1)])
FACTORS = np.array([6/math.prod(math.factorial(int(x)) for x in a) for a in EXPONENTS])
SAMPLES = np.array([[1., 0., 0.], [0., 1., 0.], [0., 0., 1.], [.5, .5, 0.], [0., .5, .5], [.5, 0., .5]])
CONVERT = np.eye(6)
for k, (a, b) in enumerate(((0, 1), (1, 2), (2, 0)), 3):
    CONVERT[k] = 0
    CONVERT[k, k], CONVERT[k, a], CONVERT[k, b] = 2, -.5, -.5


def basis(bary):
    return np.prod(np.asarray(bary)[..., None, :]**EXPONENTS, axis=-1)*FACTORS


def derivatives(gradient, bary):
    """Paired triangle/point basis derivatives: (...,10,2) and (...,10,2,2)."""
    g, b = np.asarray(gradient), np.asarray(bary)
    shape = np.broadcast_shapes(g.shape[:-2], b.shape[:-1])
    grad, hess = np.zeros((*shape, 10, 2)), np.zeros((*shape, 10, 2, 2))
    for k, alpha in enumerate(EXPONENTS):
        for a in range(3):
            if not alpha[a]:
                continue
            e = alpha.copy()
            e[a] -= 1
            grad[..., k, :] += (FACTORS[k]*alpha[a]*np.prod(b**e, axis=-1))[..., None]*g[..., a, :]
            for c in range(3):
                if not e[c]:
                    continue
                d = e.copy()
                d[c] -= 1
                weight = FACTORS[k]*alpha[a]*e[c]*np.prod(b**d, axis=-1)
                hess[..., k, :, :] += weight[..., None, None]*g[..., a, :, None]*g[..., c, None, :]
    return grad, hess


class Correction(P1Correction):
    def __init__(self, xy, tri, reference_depth, join, open_edges, order=16):
        super().__init__(xy, tri, reference_depth, join, open_edges)
        self.vertex_n = self.n
        ne, nt = len(self.edges), len(self.tri)
        self.dof_n = self.n+2*ne+nt
        lookup = {tuple(e): k for k, e in enumerate(self.edges)}
        self.dofs = np.empty((nt, 10), int)
        self.dofs[:, :3] = self.tri
        for cell, nodes in enumerate(self.tri):
            for k, (a, b) in enumerate(((0, 1), (1, 2), (2, 0))):
                edge = lookup[tuple(sorted((int(nodes[a]), int(nodes[b]))))]
                pair = self.n+2*edge+np.array([0, 1])
                self.dofs[cell, 3+2*k:5+2*k] = pair if nodes[a] < nodes[b] else pair[::-1]
        self.dofs[:, 9] = self.n+2*ne+np.arange(nt)
        vp = self.prolongation.tocoo()
        rows, cols, data = vp.row.tolist(), vp.col.tolist(), vp.data.tolist()
        vp = vp.tocsr()
        count = vp.shape[1]
        joins, land = set(self.join.tolist()), set(self.land.tolist())
        for edge, (a, b) in enumerate(self.edges):
            if edge in joins or edge in land:
                common = .5*(vp.getrow(a)+vp.getrow(b))
                for side in (0, 1):
                    rows.extend([self.n+2*edge+side]*len(common.indices))
                    cols.extend(common.indices)
                    data.extend(common.data)
                if edge in joins:
                    rows.extend([self.n+2*edge, self.n+2*edge+1])
                    cols.extend([count, count])
                    data.extend([1., -1.])
                    count += 1
            else:
                rows.extend([self.n+2*edge, self.n+2*edge+1])
                cols.extend([count, count+1])
                data.extend([1., 1.])
                count += 2
        rows.extend(self.n+2*ne+np.arange(nt))
        cols.extend(count+np.arange(nt))
        data.extend(np.ones(nt))
        self.prolongation = sparse.coo_matrix((data, (rows, cols)), shape=(self.dof_n, count+nt)).tocsr()
        self.reference_depth = np.asarray(reference_depth, float)
        self.stiffness = self.assemble(order)
        self.solve_reduced = factorized((self.prolongation.T@self.stiffness@self.prolongation).tocsc())

    def assemble(self, order):
        bary, weight = quadrature(order)
        # Batch triangles to avoid allocating all Hessians at 256 quadrature points.
        matrices = []
        for first in range(0, len(self.tri), 64):
            ids = slice(first, first+64)
            grad, _ = derivatives(self.gradient[ids, None], bary[None])
            h = self.reference_depth[self.tri[ids]]@bary.T
            matrices.append(self.area[ids, None, None]*np.einsum('p,tp,tpiv,tpjv->tij', weight, 1/h, grad, grad))
        local = np.concatenate(matrices)
        rows, cols = np.repeat(self.dofs, 10, axis=1).ravel(), np.tile(self.dofs, (1, 10)).ravel()
        return sparse.coo_matrix((local.ravel(), (rows, cols)), shape=(self.dof_n, self.dof_n)).tocsr()

    def correction_energy(self, psi, order=16):
        """Positive quadrature energy; subtract local gauges before gradients."""
        bary, weight = quadrature(order)
        total = 0.
        for first in range(0, len(self.tri), 64):
            ids = slice(first, first+64)
            grad, _ = derivatives(self.gradient[ids, None], bary[None])
            local = np.asarray(psi)[self.dofs[ids]]
            physical = np.einsum('ti,tpiv->tpv', local-local[:, :1], grad)
            h = self.reference_depth[self.tri[ids]]@bary.T
            total += float(np.sum(self.area[ids, None]*weight[None]*np.sum(physical**2, axis=-1)/h))
        if not np.isfinite(total) or total < 0:
            raise ValueError('Finite nonnegative energy required for dimensional scaling')
        return total

    def solve(self, join_added_outflow, join_first_moment):
        value, first = np.asarray(join_added_outflow), np.asarray(join_first_moment)
        if value.shape != self.join.shape or first.shape != value.shape or not np.isfinite([value, first]).all():
            raise ValueError('Finite join moments required')
        prescribed = np.r_[value, np.zeros(len(self.land))]*self.fixed_sign
        moment = np.r_[first, np.zeros(len(self.land))]*self.fixed_sign
        lift = np.zeros(self.dof_n)
        for parent, child, edge, sign in self.tree:
            lift[child] = lift[parent]+sign*prescribed[edge]
        a, b = self.edges[self.fixed].T
        if np.max(np.abs(lift[b]-lift[a]-prescribed), initial=0) > 1e-8:
            raise ValueError('Incompatible boundary cycle')
        common = .5*(lift[a]+lift[b])-moment
        lift[self.n+2*self.fixed] = common
        lift[self.n+2*self.fixed+1] = common
        return lift+self.prolongation@self.solve_reduced(-self.prolongation.T@(self.stiffness@lift))

    def transport(self, psi, cells, bary):
        cells, bary = np.asarray(cells, int), np.asarray(bary)
        grad, hess = derivatives(self.gradient[cells], bary)
        local = np.asarray(psi)[self.dofs[cells]]
        local = local-local[..., :1]
        g = np.einsum('...i,...iv->...v', local, grad)
        gg = np.einsum('...i,...ivw->...vw', local, hess)
        return np.stack([g[..., 1], -g[..., 0]], axis=-1), np.stack([gg[..., 1, :], -gg[..., 0, :]], axis=-2)

    def point_velocity(self, psi, depth, velocity, cells, bary):
        nodes = self.tri[cells]
        h = np.sum(depth[nodes]*bary, axis=-1)
        if not np.isfinite(h).all() or np.min(h) < .1:
            raise ValueError('Finite wet H required')
        return np.sum(velocity[nodes]*bary[..., None], axis=-2)+self.transport(psi, cells, bary)[0]/h[..., None]


class Inputs(RawInputs):
    def __init__(self, root):
        super().__init__(root)
        m = self.model
        self.model = Correction(m.xy, m.tri, self.bed, m.edges[m.join], m.edges[m.open])
