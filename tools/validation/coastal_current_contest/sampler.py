"""Independent P2 point oracle; no candidate admission or model fitting.

Fit the six local quadratic polynomial coefficients in triangle coordinates.
This deliberately does not import the producer's P2 basis/transport functions.
All coefficient arrays are the explicitly decoded f32-hi plus f32-lo values.
"""
from __future__ import annotations

from itertools import pairwise

import numpy as np


class Sampler:
    def __init__(self, times, xy, triangles, edges, bed, level, base, psi, bubble):
        self.t, self.xy = np.asarray(times, float), np.asarray(xy, float)
        self.tri, edges = np.asarray(triangles, int), np.asarray(edges, int)
        self.bed, self.level, self.base = np.asarray(bed, float), np.asarray(level, float), np.asarray(base, complex)
        self.psi, self.bubble = np.asarray(psi, float), np.asarray(bubble, float)
        canonical = np.array(sorted({tuple(sorted((int(a), int(b)))) for tri in self.tri
                                     for a, b in [(tri[0], tri[1]), (tri[1], tri[2]), (tri[2], tri[0])]}))
        if not np.array_equal(edges, canonical):
            raise ValueError("Canonical sorted midpoint-edge layout changed")
        by_edge = {tuple(edge): k for k, edge in enumerate(edges)}
        local_edges = np.array([[by_edge[tuple(sorted((int(tri[a]), int(tri[b]))))]
                                 for a, b in [(0, 1), (1, 2), (2, 0)]] for tri in self.tri])
        self.dof = np.column_stack([self.tri, len(self.bed)+local_edges])
        shape = (len(self.t), len(self.bed))
        if (len(self.t) < 2 or not np.all(np.diff(self.t) == 3600) or self.xy.shape != (len(self.bed), 2)
                or self.base.shape != shape or self.level.shape != shape
                or self.psi.shape != (len(self.t), len(self.bed)+len(edges))
                or self.bubble.shape != (len(self.t)-1, len(self.bed)+len(edges))
                or not all(np.isfinite(a).all() for a in [self.t, self.xy, self.bed, self.level, self.base, self.psi, self.bubble])
                or np.any(self.bed[None, :]+self.level < .1)):
            raise ValueError("Complete finite fully wet coefficient/base support required")
        local = self.xy[self.tri[:, 1:]]-self.xy[self.tri[:, :1]]
        self.cartesian_inverse = np.linalg.inv(local)
        locations = np.array([[0, 0], [1, 0], [0, 1], [.5, 0], [.5, .5], [0, .5]])
        r, s = locations.T
        self.polynomial_inverse = np.linalg.inv(np.column_stack([np.ones(6), r, s, r*r, r*s, s*s]))

    def interval(self, time):
        if not np.isfinite(time) or not self.t[0] <= time <= self.t[-1]:
            raise ValueError("No endpoint hold or unsupported time")
        index = min(int(np.searchsorted(self.t, time, side="right")-1), len(self.t)-2)
        return index, float((time-self.t[index])/(self.t[index+1]-self.t[index]))

    def at(self, time, triangle, weights, view=None):
        ids, weights = np.asarray(triangle, int), np.asarray(weights, float)
        if (ids.ndim != 1 or weights.shape != (len(ids), 3) or np.any(ids < 0) or np.any(ids >= len(self.tri))
                or not np.isfinite(weights).all() or np.any(weights < -1e-10)
                or not np.allclose(weights.sum(axis=1), 1, rtol=0, atol=1e-10)):
            raise ValueError("Contained physical observation coordinates required")
        i, a = self.interval(time)
        base = self.base if view is None else np.asarray(view, complex)
        if base.shape != self.base.shape:
            raise ValueError("View must retain exact field clock/layout")
        vector = (1-a)*base[i]+a*base[i+1]
        h = self.bed+(1-a)*self.level[i]+a*self.level[i+1]
        psi = (1-a)*self.psi[i]+a*self.psi[i+1]+4*a*(1-a)*self.bubble[i]
        local = psi[self.dof[ids]]
        coefficients = (local-local[:, :1]) @ self.polynomial_inverse.T
        r, s = weights[:, 1], weights[:, 2]
        derivative = np.column_stack([coefficients[:, 1]+2*coefficients[:, 3]*r+coefficients[:, 4]*s,
                                      coefficients[:, 2]+coefficients[:, 4]*r+2*coefficients[:, 5]*s])
        gradient = np.einsum("cij,cj->ci", self.cartesian_inverse[ids], derivative)
        transport = gradient[:, 1]-1j*gradient[:, 0]
        nodes = self.tri[ids]
        depth = np.sum(h[nodes]*weights, axis=1)
        result = np.sum(vector[nodes]*weights, axis=1)+transport/depth
        if not np.isfinite(result).all() or np.any(depth < .1):
            raise ValueError("Candidate cannot censor observation support")
        return result, depth

    def mean(self, start, end, triangles, weights, view=None):
        if not start < end:
            raise ValueError("Positive duration required")
        self.interval(start)
        self.interval(end)
        cuts = np.r_[start, self.t[(self.t > start) & (self.t < end)], end]
        points, factors = np.polynomial.legendre.leggauss(8)
        total = np.zeros(len(triangles), complex)
        for lo, hi in pairwise(cuts):
            for t, weight in zip((lo+hi)/2+(hi-lo)*points/2, factors, strict=True):
                total += self.at(t, triangles, weights, view)[0]*(hi-lo)*weight/2
        return total/(end-start)
