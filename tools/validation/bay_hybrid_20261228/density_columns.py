"""Density-sensitive vertical exchange and three phase-response hypotheses."""

from unittest.mock import patch
import sys
import numpy as np
from dataclasses import replace
import lanes
from fdmr_plugins.salinity import from_conductance
from fdmr_plugins.stratification import density
import vertical_current as vc

MODES = ("stable", "overturn", "both", "delayed", "upper", "banks", "oscillate")
MIX = ("stable", "both", "delayed", "oscillate")
ADJUST = ("overturn", "both", "delayed", "oscillate")


def solve(v, x, dx, width, depth, friction, intensity, dt, mode):
    assert np.max(abs(v[:, :3] - v[:, 3:])) < 1.0e-8
    rates = np.zeros((len(v), 6, 6))
    flux = lanes.VON_KARMAN * friction / 2 * dx * width / 3
    rate = np.repeat(flux[:, None], 3, axis=1)
    if mode in MIX:
        rho = density(from_conductance(x))
        rise = np.maximum(
            0.0, 9.80665 * (rho[:, 3:] - rho[:, :3]) / 1000.0 * depth[:, None] / 2
        )
        speed = friction[:, None] ** 2
        rate *= np.divide(
            speed, speed + rise, out=np.ones_like(rise), where=(speed + rise) > 0
        )
    for j in range(3):
        rates[:, j, j + 3] = rates[:, j + 3, j] = rate[:, j]
    horiz = 0.15 * friction * depth * (depth / 2) * dx / (width / 3)
    for j in (0, 1, 3, 4):
        rates[:, j, j + 1] = rates[:, j + 1, j] = horiz
    ring = np.array([2, 1, 0, 3, 4, 5])
    nxt = np.roll(ring, -1)
    loop = lanes.FACTOR * intensity * 0.25 * depth * dx
    rates[:, nxt, ring] += np.maximum(loop, 0)[:, None]
    rates[:, ring, nxt] += np.maximum(-loop, 0)[:, None]
    system = -rates * dt / v[:, :, None]
    k = np.arange(6)
    system[:, k, k] = 1 - system.sum(axis=2)
    result = np.linalg.solve(system, x[:, :, None])[:, :, 0]
    if mode in ADJUST:
        a, b = result[:, :3], result[:, 3:]
        change = 0.5 * np.maximum(a - b, 0.0)
        a -= change
        b += change
    return result


class Phase(vc.Adjust):
    def __init__(self, tr, g, mode):
        assert mode in MODES
        self.variant = mode
        super().__init__(
            tr,
            g,
            "delay" if mode in ("upper", "banks", "oscillate", "delayed") else "memory",
        )

    def lag(self, w):
        if self.variant == "delayed":
            return super().lag(w)
        q = w.q_end.copy()
        for j, (idx, area, k, width, _, __, n) in self.rows.items():
            tot = q[idx].sum(0)
            mid = tot.mean()
            section = w.volume[idx].sum() / self.old.length[j]
            depth = section / width
            alpha = vc.response(mid / section, depth, n, w.dt)
            if self.flow is None:
                self.flow = mid
            self.flow += alpha * (mid - self.flow)
            lag = self.flow - mid
            if self.variant == "upper":
                add = k[:3] * lag
                delta = np.r_[add, -add]
            elif self.variant == "banks":
                delta = k * lag
                delta[[1, 4]] -= delta.sum() * np.array([0.5, 0.5])
            else:
                # Differential core/bed deficit vanishes for an impulsive
                # uniform acceleration; the steady profile is recovered
                # when the depth-mean flow ceases changing.
                add = 0.5 * (k[:3] - k[3:]) * lag
                delta = np.r_[add, -add]
            q[idx] += delta[:, None]
            top, bottom = q[idx[:3]].sum(0).mean(), q[idx[3:]].sum(0).mean()
            err = max(
                abs(q[idx].sum(0) - tot).max(),
                abs(np.diff(w.q_end[idx] - q[idx], axis=1)).max(),
            )
            assert err < 1.0e-8
            self.ledger.append((mid, top, bottom, depth, alpha, err))
        return self.direct(replace(w, q_end=q))


if __name__ == "__main__":
    from functools import partial

    for arm in sys.argv[2:]:
        with (
            patch.object(vc, "Adjust", Phase),
            patch.object(lanes, "circulation", partial(solve, mode=arm)),
        ):
            vc.trial(sys.argv[1], arm)
