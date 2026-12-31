"""Bound local corner velocity with a common midpoint on every interior face."""

from __future__ import annotations

from collections import Counter

import clarabel
import numpy as np
from elements import Cells, normals
from recover import require
from scipy import sparse


def constrained(speed, influence, lower, upper):
    """Minimum squared slope edit, dimensionless cone per affected corner."""
    count, n = len(speed), len(lower)
    v = np.column_stack((np.ones(count), speed))
    system = np.zeros((count, 3, n))
    system[:, 1:] = -influence
    identity = sparse.eye(n, format="csc")
    matrix = sparse.vstack(
        [identity, -identity, sparse.csc_matrix(system.reshape(3 * count, n))], format="csc"
    )
    rhs = np.r_[upper, -lower, v.ravel()]
    cones = [clarabel.NonnegativeConeT(2 * n)] + [
        clarabel.SecondOrderConeT(3) for _ in range(count)
    ]
    settings = clarabel.DefaultSettings()
    settings.verbose = False
    settings.tol_feas = settings.tol_gap_abs = settings.tol_gap_rel = 1e-9
    solution = clarabel.DefaultSolver(identity, np.zeros(n), matrix, rhs, cones, settings).solve()
    if str(solution.status) not in ("Solved", "AlmostSolved"):
        return None, str(solution.status)
    x = np.asarray(solution.x)
    if not (np.isfinite(x).all() and (x <= upper + 1e-7).all() and (x >= lower - 1e-7).all()):
        return None, "slope"
    gained = speed + np.einsum("rkn,n->rk", influence, x)
    if np.linalg.norm(gained, axis=1).max() > 1.0000001:
        return None, "speed"
    return x, "Solved"


class Limited(Cells):
    """Only interior faces incident to an excessive corner can change slope."""

    def __init__(self, mesh, keys, strict):
        super().__init__(mesh, keys)
        self.strict = strict
        self.states = Counter()
        self.edges_touched = set()
        self.worst = []
        self.max_displacement = 0.0
        self.record = []
        left, right = self.inside
        n = self.tri.size
        self.ids = np.full(n, -1)
        self.ids[left] = self.ids[right] = np.arange(len(left))
        table = np.arange(n).reshape(-1, 3)
        self.prev = np.roll(table, 1, axis=1).ravel()
        nxt = np.roll(table, -1, axis=1).ravel()
        self.slots = np.column_stack((left, nxt[left], right, nxt[right]))
        here = (
            np.stack((self.previous[:, :, 1], -self.previous[:, :, 0]), axis=2)
            / self.det[:, :, None]
        )
        prior = np.stack((-self.n[:, :, 1], self.n[:, :, 0]), axis=2) / self.det[:, :, None]
        current = here.reshape(-1, 2)
        previous = prior.reshape(-1, 2)
        sign = np.where(self.swap, 1.0, -1.0)[:, None]
        self.response = np.stack(
            [
                current[left],
                -previous[nxt[left]],
                current[right] * sign,
                -previous[nxt[right]] * sign,
            ],
            axis=1,
        )

    def fix(self, wall, before, first, second):
        v = wall.reshape(-1, 2)
        peak = np.linalg.norm(before, axis=2).max()
        actual = np.linalg.norm(v, axis=1)
        high = np.flatnonzero(actual > peak * 1.0000001)
        if not len(high):
            self.states["unneeded"] += 1
            return
        if len(self.worst) < 8:
            vertex = int(np.argmax(actual))
            self.worst.append(
                {
                    "cell": vertex // 3,
                    "corner": vertex % 3,
                    "locally_reconstructed_peak_m_s": float(actual[vertex]),
                    "limit_m_s": float(peak),
                }
            )
        active = np.unique(self.ids[np.r_[high, self.prev[high]]])
        active = active[active >= 0]
        touched, reverse = np.unique(self.slots[active], return_inverse=True)
        if not len(active) or not np.isin(high, touched).all():
            self.states["fixed_corner"] += 1
            return
        ids = self.inside[0][active]
        u, w = first.ravel()[ids] / peak, second.ravel()[ids] / peak
        slope = (u - w) / 2.0
        mean = (u + w) / 2.0
        if self.strict:
            low, high_bound = np.minimum(-slope, 0.0), np.maximum(-slope, 0.0)
        else:
            radius = np.where(u * w >= 0, abs(mean), 1.0)
            low, high_bound = -radius - slope, radius - slope
        influence = np.zeros((len(touched), 2, len(active)))
        for k, row in enumerate(reverse.reshape(len(active), 4)):
            influence[row, :, k] = self.response[active[k]]
        x, status = constrained(v[touched] / peak, influence, low, high_bound)
        self.states[status] += 1
        if x is None:
            return
        displacement = peak * np.einsum("rkn,n->rk", influence, x)
        trial = v[touched] + displacement.astype(np.float32)
        require(np.linalg.norm(trial, axis=1).max() <= peak * 1.000001, "bad reconstruction")
        self.max_displacement = max(
            self.max_displacement, float(np.linalg.norm(displacement, axis=1).max())
        )
        self.edges_touched.update(map(int, active))
        self.record.append(
            {
                "faces": len(active),
                "corners": len(touched),
                "max_normal_slope_change_m_s": float(abs(x).max() * peak),
            }
        )
        v[touched] = trial

    def reconstruct(self, old, mean, left, right, all_edges, walls_only=False):
        original = super().reconstruct(old, mean, left, right, all_edges, walls_only)
        if walls_only:
            original = np.ascontiguousarray(original)
            for vals, base, g, h in zip(original, old, left, right, strict=True):
                self.fix(vals, base, g, h)
            p, q = normals(original, self.n)
            drift = abs(0.5 * (p + q) - 0.5 * (left + right)).reshape(len(old), -1)[
                :, self.inside[0]
            ]
            require(drift.max() < 1e-7, "interior face mean changed")
        return original

    def summary(self):
        return {
            "hourly_status": dict(self.states),
            "distinct_adjustable_faces": len(self.edges_touched),
            "max_faces_per_hour": max((s["faces"] for s in self.record), default=0),
            "max_displacement_m_s": self.max_displacement,
            "sample_high_vertices": self.worst,
            "highest_slope_change_m_s": max(
                (s["max_normal_slope_change_m_s"] for s in self.record), default=0.0
            ),
        }
