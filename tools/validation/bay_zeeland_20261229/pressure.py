"""Implicit θ integration of storage, staggered momentum and submerged gates."""

from functools import lru_cache

import numpy as np
from barrier import CASES, Opening
from geometry import SHARE, W
from scipy import sparse
from scipy.sparse.linalg import splu

from coastmesh import load
from effective import EFFECTIVE

G = 9.81
TOL = 1.0e-10


def head_law(grid, kind):
    spec = {
        "effective": EFFECTIVE,
        "geometry": CASES["geometry"],
        "current": Opening(),
    }[kind]
    portal = grid.arm
    share = grid.aperture / grid.aperture.sum()
    if kind == "current":
        width = spec.width * share
    else:
        width = W[portal] * share / SHARE[portal]
    base = spec.area * share
    cap = spec.cap if spec.cap is not None else 100.0 - 7.5
    assert (
        abs(width.sum() - spec.width) < 1.0e-8 and abs(base.sum() - spec.area) < 1.0e-8
    )
    return base, width, cap, spec.gain


class Step:
    def __init__(self, fields, dt, theta=0.6):
        self.fields = fields
        self.dt = dt
        self.theta = theta
        g = fields.grid
        # Use the largest stage derivative as the storage preconditioner.
        self.reference = fields.maximum if fields.cut else g.storage
        self.scale = 1.0 / (1.0 + theta * dt * fields.drag)
        self.slope = theta * dt * G * g.area / g.dx
        d = g.incidence
        self.d = d.tocsr()
        self.p = g.portals
        c = theta * dt * self.slope * self.scale
        operator = (
            sparse.diags(self.reference, format="csc") + d @ sparse.diags(c) @ d.T
        )
        self.solve = splu(
            operator, permc_spec="MMD_AT_PLUS_A", diag_pivot_thresh=0.0
        ).solve
        n = len(self.p)
        boundary = np.zeros((len(g.storage), n))
        boundary[self.p, np.arange(n)] = theta * dt
        self.green = self.solve(boundary)
        self.response = self.green[self.p]
        assert np.allclose(self.response, self.response.T, atol=1.0e-15)
        self.diag = np.diag_indices(n)

    def gates(self, free, law, sea, guess):
        # Invert G = C A sqrt(2 g |H|) sgn(H), H = sea - inside.
        # Unlike the direct form, the inverse is differentiable at slack tide.
        base, width, cap, coef = law
        q = guess.copy()
        for _ in range(24):
            inside = free + self.response @ q
            high = np.maximum(sea, inside)
            area = base + width * np.minimum(cap, high)
            assert area.min() > 0.0
            r = 1.0 / (2 * G * (coef * area) ** 2)
            loss = r * q * abs(q)
            error = (inside - sea) + loss
            if abs(error).max() < TOL:
                assert np.all(base / width + np.minimum(inside, sea) > 0.0)
                return q, float(abs(error).max())
            varying = (inside > sea) & (high < cap)
            factor = 1.0 - 2 * loss * width / area * varying
            jacobian = factor[:, None] * self.response
            jacobian[self.diag] += 2.0 * r * abs(q)
            q -= np.linalg.solve(jacobian, error)
        raise RuntimeError(f"inverse gate law did not converge {abs(error).max()} m")

    def advance(self, z, flux, inflow, increment, volume, sea, law, open_gate):
        g = self.fields.grid
        theta = self.theta
        weighted = self.scale * (flux + self.slope * (z[g.a] - z[g.b]))
        rhs = -self.dt * (self.d @ weighted)
        rhs[self.p] += self.dt * (1.0 - theta) * inflow
        release = inflow
        free = rhs
        if self.fields.cut:
            correction = (
                self.fields.volume(z + increment) - volume - self.reference * increment
            )
            free = rhs - correction
        for it in range(1, 61):
            dz = self.solve(free)
            if open_gate:
                release, err = self.gates(z[self.p] + dz[self.p], law, sea, release)
                dz += self.green @ release
            else:
                release = np.zeros_like(release)
                err = 0.0
            level = z + dz
            water = self.fields.volume(level)
            if not self.fields.cut:
                break
            next_corr = water - volume - self.reference * dz
            if abs(next_corr - correction).sum() < 0.15:
                break
            correction = next_corr
            free = rhs - correction
        else:
            raise RuntimeError(
                f"stage-volume iteration failed at min {level.min()} max {level.max()}"
            )
        middle = weighted + theta * self.scale * self.slope * (dz[g.a] - dz[g.b])
        out = flux + (middle - flux) / theta
        # Reconstruct all face discharges independently for the storage check.
        budget = (
            water - volume + self.dt * (self.d @ (flux * (1.0 - theta) + out * theta))
        )
        budget[self.p] -= self.dt * (inflow * (1.0 - theta) + release * theta)
        defect = np.abs(budget).sum()
        if not defect < 1.0:
            raise RuntimeError(f"volume residual {defect} m3")
        if self.fields.cut and (level.min() <= -self.fields.cut or water.min() <= 0.0):
            raise RuntimeError(f"dried active cell at {level.min()} m")
        return level, out, release, dz, water, budget.sum(), defect, err, it


@lru_cache(maxsize=3)
def operator(dx, cut, dt):
    return Step(load(dx, cut), dt)
