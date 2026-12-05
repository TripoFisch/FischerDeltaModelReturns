"""Independent cubic Bernstein-controls -> Cartesian polynomial point oracle.

No producer derivatives or P3 model imports. Ten evaluated streamfunction
values determine a cubic polynomial; direct Cartesian differentiation supplies
q and dq. This class does not itself admit a candidate for observational scores.
"""
from __future__ import annotations

import math

import numpy as np
from sampler import Sampler

EXPONENTS = np.array([(3, 0, 0), (0, 3, 0), (0, 0, 3), (2, 1, 0), (1, 2, 0),
                      (0, 2, 1), (0, 1, 2), (1, 0, 2), (2, 0, 1), (1, 1, 1)])


def value_matrix(bary):
    factors = np.array([math.factorial(3)/math.prod(math.factorial(int(i)) for i in exponent) for exponent in EXPONENTS])
    return np.prod(np.asarray(bary)[:, None, :]**EXPONENTS[None], axis=2)*factors


def polynomial_matrix(r, s):
    return np.column_stack([np.ones_like(r), r, s, r*r, r*s, s*s, r**3, r*r*s, r*s*s, s**3])


class CubicPolynomial:
    def __init__(self, xy, triangles, edges):
        self.xy, self.tri, edges = np.asarray(xy, float), np.asarray(triangles, int), np.asarray(edges, int)
        canonical = np.array(sorted({tuple(sorted((int(a), int(b)))) for nodes in self.tri
                                     for a, b in [(nodes[0], nodes[1]), (nodes[1], nodes[2]), (nodes[2], nodes[0])]}))
        if not np.array_equal(edges, canonical):
            raise ValueError("Canonical cubic edge layout changed")
        lookup = {tuple(edge): k for k, edge in enumerate(edges)}
        n = len(self.xy)
        self.dof_n = n+2*len(edges)+len(self.tri)
        self.dof = np.empty((len(self.tri), 10), int)
        self.dof[:, :3] = self.tri
        for cell, nodes in enumerate(self.tri):
            for k, (a, b) in enumerate([(0, 1), (1, 2), (2, 0)]):
                first, second = int(nodes[a]), int(nodes[b])
                base = n+2*lookup[tuple(sorted((first, second)))]
                self.dof[cell, 3+2*k:5+2*k] = [base, base+1] if first < second else [base+1, base]
        self.dof[:, 9] = n+2*len(edges)+np.arange(len(self.tri))
        local = self.xy[self.tri[:, 1:]]-self.xy[self.tri[:, :1]]
        self.inverse = np.linalg.inv(local)
        points = EXPONENTS/3
        vandermonde = polynomial_matrix(points[:, 1], points[:, 2])
        # Evaluate Bernstein values, then interpolate a monomial polynomial.
        self.to_polynomial = np.linalg.solve(vandermonde, value_matrix(points))

    def transport(self, psi, cells, bary):
        psi, cells, bary = np.asarray(psi, float), np.asarray(cells, int), np.asarray(bary, float)
        if (psi.shape != (self.dof_n,) or not np.isfinite(psi).all() or cells.ndim != 1
                or np.any(cells < 0) or np.any(cells >= len(self.tri)) or bary.shape != (len(cells), 3)
                or not np.isfinite(bary).all() or np.any(bary < -1e-10)
                or not np.allclose(bary.sum(axis=1), 1, rtol=0, atol=1e-10)):
            raise ValueError("Finite complete cubic coefficients and contained points required")
        local = psi[self.dof[cells]]
        c = (local-local[:, :1]) @ self.to_polynomial.T
        r, s = bary[:, 1], bary[:, 2]
        dr = c[:, 1]+2*c[:, 3]*r+c[:, 4]*s+3*c[:, 6]*r*r+2*c[:, 7]*r*s+c[:, 8]*s*s
        ds = c[:, 2]+c[:, 4]*r+2*c[:, 5]*s+c[:, 7]*r*r+2*c[:, 8]*r*s+3*c[:, 9]*s*s
        drr, drs, dss = 2*c[:, 3]+6*c[:, 6]*r+2*c[:, 7]*s, c[:, 4]+2*c[:, 7]*r+2*c[:, 8]*s, 2*c[:, 5]+2*c[:, 8]*r+6*c[:, 9]*s
        inverse = self.inverse[cells]
        gradient = np.einsum("nij,nj->ni", inverse, np.column_stack([dr, ds]))
        hessian_local = np.stack([np.column_stack([drr, drs]), np.column_stack([drs, dss])], axis=1)
        hessian = inverse @ hessian_local @ inverse.transpose(0, 2, 1)
        q = np.column_stack([gradient[:, 1], -gradient[:, 0]])
        dq = np.stack([hessian[:, 1], -hessian[:, 0]], axis=1)
        return q, dq


class CubicSampler(Sampler):
    def __init__(self, times, xy, triangles, edges, bed, level, base, psi, bubble):
        self.polynomial = CubicPolynomial(xy, triangles, edges)
        self.t, self.tri = np.asarray(times, float), self.polynomial.tri
        self.bed, self.level, self.base = np.asarray(bed, float), np.asarray(level, float), np.asarray(base, complex)
        self.psi, self.bubble = np.asarray(psi, float), np.asarray(bubble, float)
        shape = (len(self.t), len(self.bed))
        if (len(self.t) < 2 or not np.all(np.diff(self.t) == 3600)
                or len(self.bed) != len(self.polynomial.xy) or self.level.shape != shape or self.base.shape != shape
                or self.psi.shape != (len(self.t), self.polynomial.dof_n)
                or self.bubble.shape != (len(self.t)-1, self.polynomial.dof_n)
                or not all(np.isfinite(a).all() for a in [self.t, self.bed, self.level, self.base, self.psi, self.bubble])
                or np.any(self.bed[None]+self.level < .1)):
            raise ValueError("Complete fully wet finite cubic field support required")

    def at(self, time, triangle, weights, view=None):
        cells, bary = np.asarray(triangle, int), np.asarray(weights, float)
        i, a = self.interval(time)
        base = self.base if view is None else np.asarray(view, complex)
        if base.shape != self.base.shape:
            raise ValueError("View must retain exact field support")
        psi = (1-a)*self.psi[i]+a*self.psi[i+1]+4*a*(1-a)*self.bubble[i]
        q, _ = self.polynomial.transport(psi, cells, bary)
        nodes = self.tri[cells]
        h = self.bed+(1-a)*self.level[i]+a*self.level[i+1]
        depth = np.sum(h[nodes]*bary, axis=1)
        velocity = (1-a)*base[i]+a*base[i+1]
        result = np.sum(velocity[nodes]*bary, axis=1)+(q[:, 0]+1j*q[:, 1])/depth
        if not np.isfinite(result).all() or np.any(depth < .1):
            raise ValueError("Candidate cannot censor observation support")
        return result, depth
