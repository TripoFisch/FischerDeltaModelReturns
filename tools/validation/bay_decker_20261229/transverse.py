"""Two half-depths, three cross-channel columns, two closed transverse loops."""

import lanes
import numpy as np
from fdmr_plugins.salinity import from_conductance
from fdmr_plugins.stratification import density

MODES = ("flat", "pressure", "stable", "straight")
G = 9.80665
RHO = 1000.0


def momentum(previous, rho, depth, width, friction, dt):
    """Advance upper velocity toward the denser side, opposite bed velocity.

    Compare the pressure accelerations at H/4 and 3H/4 below the surface,
    then remove the common acceleration. Layers occupy equal volumes.
    """
    average = 0.5 * (rho[:, :3] + rho[:, 3:])
    contrast = np.diff(average, axis=1)
    forcing = G * depth[:, None] * contrast / (4 * RHO * width / 3)
    return (previous + dt * forcing) / (1 + dt * friction / depth)[:, None]


def ring(rate, path, flow):
    """An edge moves donor water to its neighbor. Each loop closes locally."""
    src = np.array(path)
    dst = np.roll(src, -1)
    rate[:, dst, src] += np.maximum(flow, 0)[:, None]
    rate[:, src, dst] += np.maximum(-flow, 0)[:, None]


class Circulation:
    def __init__(self, mode):
        assert mode in MODES
        self.mode = mode
        self.speed = 0.0
        self.history = []

    def __call__(self, vol, x, dx, width, depth, friction, intensity, dt):
        assert np.array_equal(vol[:, :3], vol[:, 3:])
        rho = density(from_conductance(x))
        if self.mode == "flat":
            rho[:] = RHO
        self.speed = momentum(self.speed, rho, depth, width, friction, dt)
        stable = self.mode == "stable"
        diff = rho[:, 3:] - rho[:, :3]
        n = len(vol)
        rates = np.zeros((n, 6, 6))
        vertical = lanes.VON_KARMAN * friction / 2 * dx * width / 3
        rate = np.repeat(vertical[:, None], 3, axis=1)
        if stable:
            # Reuse the earlier monotone stability sensitivity, never infer it from gauges.
            rise = np.maximum(0.0, G * diff / RHO * depth[:, None] / 2)
            speed2 = friction[:, None] ** 2
            rate *= np.divide(
                speed2, speed2 + rise, out=np.ones_like(rise), where=(speed2 + rise) > 0
            )
        horizontal = 0.15 * friction * depth * (depth / 2) * dx / (width / 3)
        for j in range(3):
            rates[:, j, j + 3] = rates[:, j + 3, j] = rate[:, j]
        for j in (0, 1, 3, 4):
            rates[:, j, j + 1] = rates[:, j + 1, j] = horizontal
        if self.mode != "straight":
            ring(
                rates, [2, 1, 0, 3, 4, 5], lanes.FACTOR * intensity * 0.25 * depth * dx
            )
        for j in (0, 1):
            ring(rates, [j, j + 1, j + 4, j + 3], self.speed[:, j] * depth * 0.5 * dx)
        # Equivalent to an implicit upwind exchange with zero volume divergence.
        system = -rates * dt / vol[:, :, None]
        k = np.arange(6)
        system[:, k, k] = 1 - system.sum(axis=2)
        result = np.linalg.solve(system, x[:, :, None])[:, :, 0]
        if stable:
            a, b = result[:, :3], result[:, 3:]
            change = 0.5 * np.maximum(a - b, 0.0)
            a -= change
            b += change
        gradient = np.diff((rho[:, :3] + rho[:, 3:]) * 0.5, axis=1)
        self.history.append(
            (
                abs(gradient).max(),
                abs(self.speed).max(),
                abs(self.speed).max() * dt / (width / 3),
                (result[:, :3] - result[:, 3:]).max(),
            )
        )
        return result


def summary(rows):
    a = np.array(rows)
    return {
        "peak_density_difference_kgm3": a[:, 0].max(),
        "p95_density_difference_kgm3": np.percentile(a[:, 0], 95),
        "peak_speed_ms": a[:, 1].max(),
        "p95_speed_ms": np.percentile(a[:, 1], 95),
        "peak_displacement_in_strips": a[:, 2].max(),
        "multi_strip_steps": int((a[:, 2] > 1).sum()),
        "peak_top_excess": a[:, 3].max(),
    }
