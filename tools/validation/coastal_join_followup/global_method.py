"""One geometry-scaled correction-gradient objective, with unchanged P2 constraints."""
from __future__ import annotations

import numpy as np
from scipy.sparse import coo_matrix

from tools.validation.coastal_flux_e4.method import Correction as EnergyCorrection, basis_gradients, quadrature


class Correction(EnergyCorrection):
    def assemble(self, order):
        energy = super().assemble(order)
        bary, weights = quadrature(order)
        g = self.gradient
        vertices = 4*g[:, :, :, None]*g[:, :, None, :]
        edge_hessians = [4*(g[:, a, :, None]*g[:, b, None, :] + g[:, b, :, None]*g[:, a, None, :])
                         for a, b in ((0, 1), (1, 2), (2, 0))]
        hessian = np.concatenate([vertices, np.stack(edge_hessians, axis=1)], axis=1)
        derivative_q = np.stack([hessian[:, :, 1], -hessian[:, :, 0]], axis=-2)
        grad_basis = basis_gradients(g, bary)
        q_basis = np.stack([grad_basis[..., 1], -grad_basis[..., 0]], axis=-1)
        h = self.reference_depth[self.tri]@bary.T
        dh = np.einsum('ti,tiv->tv', self.reference_depth[self.tri], g)
        derivative_velocity = (derivative_q[:, None]/h[:, :, None, None, None]
            - q_basis[..., None]*dh[:, None, None, None, :]/h[:, :, None, None, None]**2)
        points = self.xy[self.tri]
        ell2 = np.mean(np.sum((np.roll(points, -1, axis=1)-points)**2, axis=2), axis=1)
        local = self.area[:, None, None]*ell2[:, None, None]*np.einsum(
            'q,tq,tqivw,tqjvw->tij', weights, h, derivative_velocity, derivative_velocity)
        rows, cols = np.repeat(self.dofs, 6, axis=1).ravel(), np.tile(self.dofs, (1, 6)).ravel()
        penalty = coo_matrix((local.ravel(), (rows, cols)), shape=(self.dof_n, self.dof_n)).tocsr()
        return energy + penalty
