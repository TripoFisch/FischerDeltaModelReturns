"""Test velocity regularity independently of conservation on the locked patch."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

from audit import Limits
from closure import dot, require

ARMS = ("face", "slope", "both")


class Shear:
    """Two resolution-dependent energy terms, with no fitted observations."""
    def __init__(self, p):
        self.p = p
        limits = Limits(p)
        self.grad = limits.grad
        self.a = np.r_[p.a, p.boundary[:, 0]]
        self.b = np.r_[p.b, p.boundary[:, 1]]
        outside = limits.out
        outer_length = np.linalg.norm(limits.edge, axis=1)
        distance = np.linalg.norm(p.center[outside] - p.xy[p.boundary].mean(axis=1), axis=1)
        self.base = np.r_[p.faces*p.distance, outer_length*distance]
        # An internal face sees the transport difference. Along an outer edge,
        # the carrier continues beyond the patch with zero added transport.
        rows = np.tile(np.arange(len(p.i)), 2)
        tangents = np.vstack((limits.inner, -limits.inner, limits.outer))
        cell = np.r_[p.i, p.j, outside]
        col = np.column_stack((2*cell, 2*cell+1))
        row = np.r_[rows, len(p.i)+np.arange(len(outside))]
        mapping = coo_matrix((tangents.ravel(), (np.repeat(row, 2), col.ravel())),
                             shape=(len(self.base), 2*len(p.cells)))
        self.jump = (mapping @ p.G).tocsr()

    def solve(self, depth, target):
        p = self.p
        h = depth[p.tri].mean(axis=1)
        minimum = depth[p.tri].min(axis=1)
        require(minimum.min() >= .1, "invalid wet mask")
        volume = h*p.area
        grad_h = np.einsum("nk,nka->na", depth[p.tri], self.grad)
        weight = np.repeat(p.area/h, 2)
        W = p.G.T.multiply(weight[None, :]).tocsr()
        lhs = (W @ p.G).tocsc()
        rhs = W @ target.ravel()
        slope = volume * p.area * dot(grad_h, grad_h) / minimum**4
        slope_lhs = (p.G.T.multiply(np.repeat(slope, 2)[None, :]) @ p.G).tocsc()
        lo, hi = depth[self.a], depth[self.b]
        penalty = self.base * .5*(lo+hi) / np.minimum(lo, hi)**2
        jump_lhs = (self.jump.T.multiply(penalty[None, :]) @ self.jump).tocsc()
        operators = (jump_lhs, slope_lhs, jump_lhs+slope_lhs)
        for name, operator in zip(ARMS, operators, strict=True):
            psi = np.zeros(len(p.nodes))
            psi[p.inside] = spsolve(lhs + operator, rhs)
            require(np.isfinite(psi).all(), "singular projection")
            yield name, psi
