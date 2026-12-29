"""Rotating, passive pressure modes on Sturgeon's actual wet triangles."""

from dataclasses import dataclass

import numpy as np
from fdmr_plugins.fvcom.correct import _PotentialFlow
from prism_balance import F38, RHO, G
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu


@dataclass
class Solution:
    eta: np.ndarray
    velocity: np.ndarray
    nodal: np.ndarray
    reaction: np.ndarray
    budget: dict


def local_gradient(field, tri, gradient):
    return np.einsum("ij,ijk->ik", field[tri], gradient)


def distribute(tri, terms, size):
    # Nodal assembly accepts both real and complex arrays.
    flat = np.zeros(size, dtype=terms.dtype)
    np.add.at(flat, tri.ravel(), terms.ravel())
    return flat


def relative(error, reference):
    return float(np.max(abs(error)) / max(float(np.max(abs(reference))), 1.0e-25))


def lengths(xy, edges):
    return np.linalg.norm(xy[edges[:, 1]] - xy[edges[:, 0]], axis=1)


def integrated(c, sea):
    # Recover volume from exactly the P1 stiffness coefficients used by
    # native land masking, then verify all nine entries in each triangle.
    scheme = _PotentialFlow(c, sea)
    grad, area, k = scheme._wet_elements(c.depth)
    metric = grad @ grad.transpose(0, 2, 1)
    trace = metric.trace(axis1=1, axis2=2)
    volume = np.divide(
        k.trace(axis1=1, axis2=2), trace, out=np.zeros_like(trace), where=trace > 0.0
    )
    np.testing.assert_allclose(
        k, volume[:, None, None] * metric, atol=1.0e-12, rtol=1.0e-12
    )
    assert np.all(volume >= 0.0) and np.all((area > 0.0) == (volume > 0.0))
    return scheme, grad, area, volume


class NativeWave:
    def __init__(
        self, c, edges, rotation=F38, speed=0.5, potential=False, closed=False
    ):
        self.c = c
        self.inner = np.array(edges["delta"], dtype=int)
        self.outer = np.array(edges["open"], dtype=int)
        self.scheme, grad, area, volume = integrated(c, self.outer)
        self.size = len(c.x)
        wet = c.depth > 0.0
        counts = wet[c.tri].sum(axis=1)
        code = (counts >= 2) & (area > 0.0)
        self.suppressed = counts < 2
        self.index = np.flatnonzero(code)
        self.tri = c.tri[code]
        self.grad = grad[code]
        self.area = area[code]
        self.volume = volume[code]
        self.xy = self.scheme.xy
        self.positive = wet
        tri_wet = wet[self.tri]
        self.lump = self.area / tri_wet.sum(axis=1)
        self.cap = distribute(self.tri, self.lump[:, None] * tri_wet, self.size)
        self.weight = np.bincount(
            self.tri.ravel(), weights=np.repeat(self.area, 3), minlength=self.size
        )
        assert abs(self.cap.sum() - self.area.sum()) < 1.0e-5
        self.depth = self.volume / self.area
        self.f = np.where(counts[code] == 3, float(rotation), 0.0)
        self.rate = G * 0.02**2 * speed * self.depth ** (-4.0 / 3.0)
        self.potential = potential
        if potential:
            self.rate[:] = G
            self.f[:] = 0.0
        assert self.rate.min() >= 0.0
        ocean = self.outer[c.depth[self.outer].mean(axis=1) > 0.0]
        self.ocean = ocean
        fixed = np.unique(ocean)
        self.fixed = fixed[wet[fixed]]
        assert self.fixed.size
        self.ocean_length = lengths(self.xy, ocean)
        self.ocean_depth = np.average(
            c.depth[ocean].mean(axis=1), weights=self.ocean_length
        )
        widths = lengths(self.xy, self.inner)
        h = np.maximum(0.0, c.depth[self.inner].mean(axis=1))
        assert widths @ h > 0.0
        shares = wet[self.inner].astype(float)
        shares /= np.maximum(shares.sum(axis=1, keepdims=True), 1.0)
        self.source = np.bincount(
            self.inner.ravel(),
            (shares * (widths * h)[:, None]).ravel(),
            minlength=self.size,
        ) / (widths @ h)
        self.leak = np.bincount(
            self.inner.ravel(),
            (shares * (widths * np.sqrt(G * h))[:, None]).ravel(),
            minlength=self.size,
        )
        assert abs(self.source.sum() - 1.0) < 1.0e-12
        if potential or closed:
            self.leak[:] = 0.0
        i, j = np.repeat(self.tri, 3, axis=1).ravel(), np.tile(self.tri, (1, 3)).ravel()
        self.row, self.col = i, j
        flag = (wet[i] & wet[j]).astype(float)
        graph = coo_matrix((flag, (i, j)), shape=(self.size, self.size)).tocsr()
        graph.eliminate_zeros()
        _, component = connected_components(graph, directed=False)
        self.live = wet & np.isin(component, component[self.fixed]) & (self.cap > 0.0)
        assert (self.source[~self.live] == 0.0).all() and self.live[self.fixed].all()
        self.free = np.setdiff1d(np.flatnonzero(self.live), self.fixed)
        self.ux = self.grad[:, :, 0]
        self.uy = self.grad[:, :, 1]
        self.metric = self.grad @ self.grad.transpose(0, 2, 1)
        self.skew = (
            self.ux[:, :, None] * self.uy[:, None, :]
            - self.uy[:, :, None] * self.ux[:, None, :]
        )

    def assembly(self, w):
        d = self.rate + 1j * w
        factor = self.volume * G / (d * d + self.f**2)
        blocks = factor[:, None, None] * (
            d[:, None, None] * self.metric + self.f[:, None, None] * self.skew
        )
        k = coo_matrix(
            (blocks.ravel(), (self.row, self.col)), shape=(self.size, self.size)
        ).tocsc()
        return k + diags(self.leak + 1j * w * self.cap)

    def nodal_velocity(self, velocity):
        uv = np.zeros((self.size, 2), dtype=velocity.dtype)
        for i in (0, 1):
            terms = np.repeat((velocity[:, i] * self.area)[:, None], 3, axis=1)
            uv[:, i] = distribute(self.tri, terms, self.size) / np.maximum(
                self.weight, 1.0e-20
            )
        uv[~self.live] = 0.0
        return uv

    def solve(self, w, level=1.0, source=0.0, field=None):
        assert w >= 0.0 and (w > 0.0 or self.rate.min() > 0.0)
        matrix = self.assembly(w)
        imposed = np.zeros(self.size, complex)
        imposed[self.fixed] = level if field is None else field
        forcing = self.source * source
        rhs = forcing - matrix @ imposed
        free = self.free
        restricted = matrix[free, :][:, free].tocsc()
        imposed[free] = splu(restricted, permc_spec="COLAMD").solve(rhs[free])
        residual = matrix @ imposed - forcing
        reaction = np.zeros(self.size, complex)
        reaction[self.fixed] = residual[self.fixed]
        # Analytical inversion in the two momentum components. Restrict
        # partially wet triangles to a single velocity along the wet edge.
        gx, gy = local_gradient(imposed, self.tri, self.grad).T
        diag = self.rate + 1j * w
        gain = -G / (diag**2 + self.f**2)
        ux = gain * (diag * gx + self.f * gy)
        uy = gain * (diag * gy - self.f * gx)
        velocity = np.column_stack([ux, uy])
        budget = self.audit(w, imposed, velocity, reaction, forcing)
        return Solution(
            imposed, velocity, self.nodal_velocity(velocity), reaction, budget
        )

    def audit(self, w, eta, velocity, reaction, forcing):
        assert np.isfinite(eta).all() and np.isfinite(velocity).all()
        pressure = G * local_gradient(eta, self.tri, self.grad)
        inertial = (1j * w + self.rate[:, None]) * velocity
        rotation = self.f[:, None] * np.column_stack([-velocity[:, 1], velocity[:, 0]])
        # Independent weak divergence assembled from velocity, bypassing K.
        terms = -np.einsum("ijk,ik->ij", self.grad, self.volume[:, None] * velocity)
        flux = distribute(self.tri, terms, self.size)
        storage = 1j * w * self.cap * eta
        east = self.leak * eta
        boundary = forcing + reaction
        error = storage + flux + east - boundary
        scale = abs(storage) + abs(flux) + abs(east) + abs(boundary)
        factor = RHO * (0.5 if w > 0.0 else 1.0)
        supply = factor * G * np.vdot(eta, boundary).real
        export = factor * G * np.vdot(eta, east).real
        dissipation = factor * (
            (self.rate * self.volume) @ np.sum(abs(velocity) ** 2, axis=1)
        )
        apparent = factor * np.vdot(velocity, self.volume[:, None] * rotation).real
        residuals = {
            "continuity": relative(error, scale),
            "domain": relative(
                storage.sum() + east.sum() - boundary.sum(),
                (abs(storage) + abs(east) + abs(boundary)).sum(),
            ),
            "momentum": relative(
                pressure + inertial + rotation,
                abs(pressure) + abs(inertial) + abs(rotation),
            ),
            "power": relative(
                supply - dissipation - export,
                max(abs(supply), abs(dissipation) + abs(export), 1.0e-18),
            ),
            "rotation": relative(
                apparent, max(abs(supply), abs(dissipation) + abs(export), 1.0e-18)
            ),
        }
        if self.rate.max() == 0.0 and self.leak.max() == 0.0:
            # A completely lossless closed standing wave has no net work.
            residuals["power"] = relative(
                supply, factor * G * (abs(eta) * abs(boundary)).sum()
            )
        assert max(residuals.values()) < 1.0e-7, residuals
        assert supply >= -1.0e-6 and export >= 0.0 and dissipation >= 0.0
        return {
            "frequency": float(w),
            "real_power_w": {
                "in": float(supply),
                "loss": float(dissipation),
                "export": float(export),
                "rotation": float(apparent),
            },
            "peak_volume_m3s": {
                "west": float(abs(reaction.sum())),
                "east": float(abs(east.sum())),
                "source": float(abs(forcing.sum())),
                "storage": float(abs(storage.sum())),
            },
            "velocity_max_ms": float(
                np.max(np.sqrt(np.sum(abs(velocity) ** 2, axis=1)))
            ),
            "errors": residuals,
        }
