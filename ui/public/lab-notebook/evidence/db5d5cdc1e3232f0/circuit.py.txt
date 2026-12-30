"""Linear momentum and storage perturbations without duplicating the baseline tide."""

from dataclasses import dataclass

import numpy as np
from components import OMEGA
from scipy.sparse import csr_matrix, diags
from scipy.sparse.linalg import spsolve

G = 9.80665


def impedance(length, area, radius, n, mean_abs, loss=0.0):
    """Metres of head per cubic metre per second, for exp(+i omega t)."""
    friction = length * n**2 / (area**2 * radius ** (4 / 3))
    minor = loss / (2 * G * area**2)
    return 2 * mean_abs * (friction + minor) + 1j * OMEGA * length / (G * area)


def uniform_radius(area, width):
    return area / (width + 2 * area / width)


def parallel(first, second):
    return 1 / (1 / first + 1 / second)


def as_pair(z):
    return [float(np.real(z)), float(np.imag(z))]


@dataclass
class Water:
    length: float
    area: float
    width: float
    radius: float
    roughness: float
    flow: float

    def impedance(self):
        return impedance(self.length, self.area, self.radius, self.roughness, self.flow)


def alternatives(s, paths, n, loss, trial):
    """Scale only geometry. The steady friction split is for linearization, not an observed flow."""
    legs = [paths[k] for k in ("approach", "east", "west")]
    L, A, W = [
        np.array([v[key] for v in legs], float)
        for key in ("length_m", "area_m2", "width_m")
    ]
    volume = s.area * s.length
    surface = s.width * s.length
    scale_a = volume / (A @ L)
    scale_w = surface / (W @ L)
    relative = s.radius / uniform_radius(s.area, s.width)
    stats = {"volume_factor": scale_a, "surface_factor": scale_w}
    if trial == "length":
        total = L[0] + np.average(L[1:], weights=A[1:])
        a = volume / total
        width = surface / total
        z = impedance(
            total, a, relative * uniform_radius(a, width), s.roughness, s.flow
        )
        return z, {**stats, "single_length_m": total}
    if trial == "immobile":
        if min(scale_a, scale_w) < 1:
            raise ValueError("More active volume or surface than available")
    else:
        A *= scale_a
        W *= scale_w
        assert abs(A @ L - volume) < 1e-7 and abs(W @ L - surface) < 1e-7
    rho = relative * uniform_radius(A, W)
    approach = impedance(L[0], A[0], rho[0], s.roughness, s.flow)
    # Equal steady head loss gives flow weights proportional to inverse
    # square roots of the nonlinear resistance coefficients.
    coef = impedance(L[1:], A[1:], rho[1:], n, 0.5, loss).real
    weight = 1 / np.sqrt(coef)
    fraction = weight / weight.sum()
    arms = impedance(L[1:], A[1:], rho[1:], n, s.flow * fraction, loss)
    both = parallel(*arms)
    fractions = both / arms
    if abs(fractions.sum() - 1) > 1.0e-11 or (arms.real <= 0).any():
        raise ValueError("Flow balance or dissipation failure")
    stats.update(
        area_m2=A.tolist(),
        width_m=W.tolist(),
        radius_m=rho.tolist(),
        n_arms=n,
        loss=loss,
        active_volume_fraction=(L @ A) / volume,
        active_area_fraction=(L @ W) / surface,
        approach=as_pair(approach),
        arms=[as_pair(z) for z in arms],
        east_fraction=as_pair(fractions[0]),
        west_fraction=as_pair(fractions[1]),
    )
    return approach + both, stats


class Response:
    """Remove target's series impedance while keeping its storage at its ends."""

    def __init__(self, x):
        k = list(x["codes"]).index(172)
        self.target = k
        self.q0 = x["q0"].item()
        self.site = Water(
            x["length"][k],
            x["area"][k],
            x["width"][k],
            x["area"][k] / x["perimeter"][k],
            x["n"][k],
            x["abs_flow"][k],
        )
        self.z0 = self.site.impedance()
        self.start, self.end = x["start"], x["end"]
        self.cap = x["width"] * x["length"]
        edges = len(self.cap)
        nodes = len(x["boundary"])
        self.free = ~x["boundary"].astype(bool)
        incidence = csr_matrix(
            (
                np.r_[np.ones(edges), -np.ones(edges)],
                (np.r_[self.start, self.end], np.tile(np.arange(edges), 2)),
            ),
            shape=(nodes, edges),
        )
        self.B = incidence
        self.c = np.asarray(abs(incidence) @ (self.cap * 0.5))
        z = impedance(
            x["length"], x["area"], x["area"] / x["perimeter"], x["n"], x["abs_flow"]
        )
        assert (z.real >= 0).all() and abs(z[k] - self.z0) < 1e-15
        self.y = 1 / z
        self.y[k] = 0.0
        # Unit extra discharge from start to end forces equal and opposite
        # incremental demands at the remaining network's two ports.
        operator = incidence @ diags(self.y) @ incidence.T + diags(1j * OMEGA * self.c)
        b = incidence[:, k].toarray().ravel()
        self.head = np.zeros(nodes, complex)
        free = self.free & (self.c > 0)
        self.head[free] = spsolve(operator[free][:, free].tocsc(), -b[free])
        self.load = -(b @ self.head)
        if self.load.real < -1.0e-13 or not np.isfinite(self.head).all():
            raise ValueError("Remaining network not passive")
        self.q = self.y * (incidence.T @ self.head)
        self.q[k] = 1.0
        self.residual = float(
            abs((incidence @ self.q + 1j * OMEGA * self.c * self.head)[free]).max()
        )
        if self.residual > 1e-9:
            raise ValueError("Continuity failed")
        self.incident = [list(x["codes"]).index(c) for c in (25, 26, 27, 30, 173)]
        assert all(
            {self.start[k], self.end[k]} & {self.start[j], self.end[j]}
            for j in self.incident
        )
        self.low = min(x["n"][self.incident])
        self.high = max(x["n"][self.incident])

    def apply(self, new, mode):
        load = 0 if mode == "fixed" else self.load
        delta = (self.z0 - new) * self.q0 / (new + load)
        if abs((new + load) * delta - (self.z0 - new) * self.q0) > 1e-12:
            raise ValueError("Head continuity failed")
        q = self.q * delta
        h = self.head * delta
        if mode == "fixed":
            h[:] = 0
            q[:] = 0
            q[self.target] = delta
        return q, h

    def station(self, q, h, k, fraction):
        # The pi circuit stores half a section's surface at either end.
        up, down = h[self.start[k]], h[self.end[k]]
        left = q[k] + 0.5j * OMEGA * self.cap[k] * up
        right = q[k] - 0.5j * OMEGA * self.cap[k] * down
        return (1 - fraction) * left + fraction * right, (
            1 - fraction
        ) * up + fraction * down
