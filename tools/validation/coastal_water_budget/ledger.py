"""Exact interval budget of the published P1 carrier, not an ocean truth budget."""
from __future__ import annotations

import numpy as np

from tools.validation.coastal_flux_e3.method import elements, topology


class Ledger:
    def __init__(self, xy, triangles):
        self.xy = np.asarray(xy, dtype=float)
        self.tri = np.asarray(triangles, dtype=int)
        self.area, self.gradient = elements(self.xy, self.tri)
        self.edges, self.owners, self.signs = topology(self.xy, self.tri)
        a, b = self.edges.T
        self.normal = np.column_stack((self.xy[b, 1] - self.xy[a, 1],
                                       self.xy[a, 0] - self.xy[b, 0]))
        self.owner = np.array([c for owners in self.owners for c in owners])
        self.edge = np.repeat(np.arange(len(self.edges)), [len(o) for o in self.owners])
        self.sign = np.array([s for signs in self.signs for s in signs])
        self.boundary = np.array([k for k, o in enumerate(self.owners) if len(o) == 1])
        self.outsign = np.array([self.signs[k][0] for k in self.boundary])

    def fields(self, depth, velocity):
        h, u = np.asarray(depth, float), np.asarray(velocity, float)
        if (h.shape != (len(self.xy),) or u.shape != self.xy.shape or
                not np.isfinite(h).all() or not np.isfinite(u).all() or np.min(h) < .1):
            raise ValueError("Fully wet finite P1 fields are required")
        return h, u

    def edge_flux(self, depth, velocity):
        h, u = self.fields(depth, velocity)
        a, b = self.edges.T
        # Two-point Gauss exactly integrates the quadratic spatial product.
        answer = np.zeros(len(a))
        for fraction in ((1 - 1 / np.sqrt(3)) / 2, (1 + 1 / np.sqrt(3)) / 2):
            hh = (1 - fraction) * h[a] + fraction * h[b]
            uu = (1 - fraction) * u[a] + fraction * u[b]
            answer += .5 * hh * np.sum(uu * self.normal, axis=1)
        return answer

    def cell_outflow(self, edge_flux):
        return np.bincount(self.owner, weights=np.asarray(edge_flux)[self.edge] * self.sign,
                           minlength=len(self.tri))

    def cartesian_outflow(self, depth, velocity):
        h, u = self.fields(depth, velocity)
        grad_h = np.einsum("ti,tij->tj", h[self.tri], self.gradient)
        grad_u = np.einsum("tiv,tij->tvj", u[self.tri], self.gradient)
        mean_div = (h[self.tri].mean(axis=1) * np.trace(grad_u, axis1=1, axis2=2)
                    + np.sum(u[self.tri].mean(axis=1) * grad_h, axis=1))
        return self.area * mean_div

    def interval(self, depth0, velocity0, depth1, velocity1, seconds):
        if not np.isfinite(seconds) or seconds <= 0:
            raise ValueError("Positive finite interval is required")
        h0, u0 = self.fields(depth0, velocity0)
        h1, u1 = self.fields(depth1, velocity1)
        hm, um = (h0 + h1) / 2, (u0 + u1) / 2
        samples = [(h0, u0, 1), (hm, um, 4), (h1, u1, 1)]
        edge = sum(w * self.edge_flux(h, u) for h, u, w in samples) * seconds / 6
        cell_flux = self.cell_outflow(edge)
        product_rule = sum(w * self.cartesian_outflow(h, u) for h, u, w in samples) * seconds / 6
        storage = self.area * (h1 - h0)[self.tri].mean(axis=1)
        residual = storage + cell_flux
        return {"edge_outflow_m3": edge, "storage_change_m3": storage,
                "cell_outflow_m3": cell_flux, "residual_m3": residual,
                "mean_residual_m_s": residual / self.area / seconds,
                "cartesian_check_error_m3": cell_flux - product_rule,
                "global_internal_cancellation_m3": float(cell_flux.sum() -
                    np.sum(edge[self.boundary] * self.outsign))}
