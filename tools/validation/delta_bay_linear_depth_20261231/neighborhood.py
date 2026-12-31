"""Neighbor-constrained reconstruction. This is a diagnostic, not runtime code."""

from collections import Counter

import numpy as np
from elements import normals
from limiter import Limited, constrained
from recover import require, weights


class Neighborhood(Limited):
    def __init__(self, mesh, keys, method, geo, times):
        super().__init__(mesh, keys, strict=method == "reduce")
        self.geo = geo
        self.times = times
        self.method = method
        self.at = 0
        self.rings = Counter()
        self.unresolved = []
        self.footprint = []
        self.new_flips = 0
        self.delta_flips = 0
        self.max_interior_mean = 0.0
        self.max_net = 0.0
        self.max_fx = 0.0
        self.misses = 0
        self.min_ratio = 1.0
        self.high_ratio = 0.0
        self.clock = 0

    def measurements(self, base, du, depth, case):
        self.q, self.r = normals((base + du).transpose(0, 2, 1)[:, self.tri], self.n)
        self.clock = self.at
        self.depth = depth
        return super().measurements(base, du, depth, case)

    def incident(self, corners):
        edges = np.unique(self.ids[np.r_[corners, self.prev[corners]]])
        return edges[edges >= 0]

    def geo_at(self, high, actual, peak):
        i = int(high[np.argmax(actual[high])])
        cell, corner = divmod(i, 3)
        node = int(self.tri[cell, corner])
        a, b = self.n[cell, corner], self.previous[cell, corner]
        theta = np.arccos(np.clip(-a @ b, -1.0, 1.0))
        return {
            "utc": self.times[self.at],
            "cell": cell,
            "corner": corner,
            "node": node,
            "lat": self.geo["lat"][node],
            "lon": self.geo["lon"][node],
            "depths_m": self.depth[self.at - self.clock, self.tri[cell]].tolist(),
            "angle_deg": float(np.rad2deg(theta)),
            "lengths_m": self.length[cell].tolist(),
            "peak_ratio": float(actual[i] / peak),
            "walls": self.banks[cell].tolist(),
        }

    def attempt(self, v, p, q, first, second, high, peak, active):
        touched, reverse = np.unique(self.slots[active], return_inverse=True)
        if not len(active) or not np.isin(high, touched).all():
            return "fixed_corner"
        ids = self.inside[0][active]
        u, w = first.ravel()[ids] / peak, second.ravel()[ids] / peak
        slope, mean = (u - w) / 2.0, (u + w) / 2.0
        if self.method == "reduce":
            low, high_bound = np.minimum(-slope, 0.0), np.maximum(-slope, 0.0)
        elif self.method == "relax":
            radius = np.where(u * w >= 0, abs(mean), 1.0)
            low, high_bound = -radius - slope, radius - slope
        elif self.method == "total":
            # The complete velocity is a+x, b-x on the left triangle.
            a, b = p.ravel()[ids] / peak, q.ravel()[ids] / peak
            low = np.maximum(np.where(a >= 0, -a, -2.0), np.where(b <= 0, b, -2.0))
            high_bound = np.minimum(np.where(a <= 0, -a, 2.0), np.where(b >= 0, b, 2.0))
        else:
            raise ValueError(self.method)
        influence = np.zeros((len(touched), 2, len(active)))
        for k, row in enumerate(reverse.reshape(len(active), 4)):
            influence[row, :, k] = self.response[active[k]]
        x, status = constrained(v[touched] / peak, influence, low, high_bound)
        if x is None:
            return status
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
        return "Solved"

    def fix(self, wall, before, first, second):
        v = wall.reshape(-1, 2)
        peak = np.linalg.norm(before, axis=2).max()
        actual = np.linalg.norm(v, axis=1)
        high = np.flatnonzero(actual > peak * 1.0000001)
        now = self.at - self.clock
        if not len(high):
            self.states["unneeded"] += 1
        else:
            origin = self.geo_at(high, actual, peak)
            active = self.incident(high)
            for ring in range(3):
                status = self.attempt(
                    v, self.q[now], self.r[now], first, second, high, peak, active
                )
                if status == "Solved":
                    self.rings[ring] += 1
                    break
                if ring == 0:
                    self.footprint.append(origin)
                active = self.incident(np.unique(self.slots[active]))
            self.states[status] += 1
            if status != "Solved":
                self.unresolved.append(origin)
        self.at += 1
        if peak > 0:
            ratio = np.linalg.norm(v, axis=1).max() / peak
            self.high_ratio = max(self.high_ratio, float(ratio))
            self.min_ratio = min(self.min_ratio, float(ratio))

    def reconstruct(self, old, mean, left, right, all_edges, walls_only=False):
        result = super().reconstruct(old, mean, left, right, all_edges, walls_only)
        a, b = normals(result, self.n)
        i, _j = self.inside
        mask = ~self.mask
        dx = (a - left)[:, mask]
        dy = (b - right)[:, mask]
        self.max_interior_mean = max(self.max_interior_mean, float(np.max(abs(dx + dy)) * 0.5))
        for q, r in ((self.q[:, mask], dx), (self.r[:, mask], dy)):
            self.new_flips += int(np.count_nonzero((q * (q + r) < 0) & (abs(q + r) > 1e-9)))
        for q, r in ((left[:, mask], dx), (right[:, mask], dy)):
            self.delta_flips += int(np.count_nonzero((q * (q + r) < 0) & (abs(q + r) > 1e-9)))
        h = self.depth[:, self.tri]
        x, y = weights(h, np.roll(h, -1, axis=2))
        f = (x * (a - left) + y * (b - right)) * self.length
        f[:, self.mask] = 0
        self.max_net = max(self.max_net, float(abs(f.sum(2)).max()))
        self.max_fx = max(self.max_fx, float(abs(f).max()))
        goal = (x * left + y * right) * self.length
        self.misses += int((abs(f) > 0.01 + 2e-6 * abs(goal)).reshape(len(f), -1)[:, i].sum())
        return result

    def summary(self):
        d = super().summary()
        del d["sample_high_vertices"]
        d.update(
            first_ring_failures=self.footprint,
            unresolved=[u["utc"] for u in self.unresolved],
            solved_by_rings={str(k): v for k, v in self.rings.items()},
            total_sign_flips_both_sides=self.new_flips,
            increment_sign_flips_both_sides=self.delta_flips,
            max_interior_mean_speed_change_m_s=self.max_interior_mean,
            max_internal_net_change_m3_s=self.max_net,
            max_interior_transfer_change_m3_s=self.max_fx,
            changed_face_hours_beyond_tolerance=self.misses,
            largest_hourly_peak_ratio=self.high_ratio,
            smallest_hourly_peak_ratio=self.min_ratio,
        )
        return d
