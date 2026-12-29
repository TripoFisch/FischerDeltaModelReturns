"""Test a reduced axial density current without introducing a water source."""

from dataclasses import replace

import numpy as np
from fdmr_plugins.salinity import from_conductance
from fdmr_plugins.stratification import density
from sensor import Meter

from transverse import RHO, G


def increment(u0, gradient, depth, velocity, n, dt):
    """Accelerate toward higher density at the surface. Keep friction dissipative."""
    shear = np.sqrt(G) * n * np.hypot(velocity, u0) * depth ** (-1 / 6)
    return (u0 + dt * G * depth * gradient / (4 * RHO)) / (1 + dt * shear / depth)


def correct(q, delta):
    """Same discharge increment at the two ends of each half strip."""
    out = q.copy()
    out[:3] += delta[:, None]
    out[3:] -= delta[:, None]
    return out


class Counterflow(Meter):
    def __init__(self, tr, g, j, mode):
        assert mode in ("uniform", "axial", "separate", "stratified")
        super().__init__(tr, g, "test", "memory")
        self.method, self.j = mode, j
        self.original = self.step
        self.step = self.adjust
        self.u0 = np.zeros(3)
        self.history = []
        self.worst_end = 0.0
        self.worst_div = 0.0
        self.dt = g.dt

    def adjust(self, w):
        j = self.j
        idx, share, _, width, _, _, roughness = self.rows[j]
        old = w.q_end[idx]
        q = w.q_end.copy()
        cells = self.parts[j]
        rho = density(from_conductance(self.tr.c[cells[[0, -1]]]))
        if self.method == "uniform":
            rho[:] = RHO
        dx = self.old.length[j] * (1 - 1 / len(cells))
        assert dx > 0
        area = w.volume[idx] / self.old.length[j]
        if self.method in ("axial", "uniform"):
            depth = area.sum() / width
            flow = old.sum(axis=0).mean() / area.sum()
            gradient = (rho[1] - rho[0]) @ share / dx
        else:
            depth = 2 * area[:3] / (width / 3)
            flow = (old[:3] + old[3:]).mean(1) / (2 * area[:3])
            mean_density = 0.5 * (rho[:, :3] + rho[:, 3:])
            gradient = (mean_density[1] - mean_density[0]) / dx
        self.u0 = increment(self.u0, gradient, depth, flow, roughness, w.dt)
        delta = area[:3] * self.u0
        q[idx] = correct(old, delta)
        self.worst_end = max(self.worst_end, abs(q[idx].sum(0) - old.sum(0)).max())
        self.worst_div = max(self.worst_div, abs(np.diff(q[idx] - old, axis=1)).max())
        assert max(self.worst_div, self.worst_end) < 1e-8
        a, b = q[idx[:3]].sum(0).mean(), q[idx[3:]].sum(0).mean()
        self.history.append((a, b, *self.u0, delta.sum(), np.max(abs(gradient))))
        return self.original(replace(w, q_end=q))

    def diagnostics(self):
        series = np.array(self.history)
        assert np.isfinite(series).all() and self.dt == 300
        count = int(25 * 3600 / self.dt)
        blocks = (
            series[: len(series) // count * count, :2].reshape(-1, count, 2).mean(1)
        )
        return {
            "steps": len(series),
            "opposite_steps": (series[:, 0] * series[:, 1] < 0).sum(),
            "day_blocks": len(blocks),
            "opposite_blocks": (blocks[:, 0] * blocks[:, 1] < 0).sum(),
            "median_mean_upper_m3s": np.median(blocks[:, 0]),
            "median_mean_lower_m3s": np.median(blocks[:, 1]),
            "peak_transferred_m3s": abs(series[:, 5]).max(),
            "peak_added_ms": abs(series[:, 2:5]).max(),
            "peak_density_gradient_kgm4": abs(series[:, 6]).max(),
            "peak_endpoint_error_m3s": self.worst_end,
            "peak_divergence_m3s": self.worst_div,
        }
