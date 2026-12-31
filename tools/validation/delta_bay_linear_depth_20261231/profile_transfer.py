"""Interior correction with zero midpoint and the original integrated mass transfer."""

import numpy as np
from elements import bubble_energy, normals
from neighborhood import Neighborhood
from recover import require, weights


def profile_delta(a, b, left, right):
    """Fully wet symmetric quartic integral is 4(a+b)/15, area has the edge length factor."""
    x, y = weights(a, b)
    return (-(x * left + y * right) * 15.0 / (4 * (a + b))).astype(np.float32)


class Profile(Neighborhood):
    def __init__(self, *args):
        super().__init__(*args)
        self.calls = []
        self.sign_changes = []
        self.after_max = 0.0
        self.after_net = 0.0
        self.max_speed = 0.0
        self.max_endpoint = 0.0
        self.worst_froude = 0.0
        self.internal_wet = 0
        self.samples = 0
        self.new_turns = 0
        self.worst_coeff = 0.0

    def fix(self, wall, before, first, second):
        n = len(self.record)
        super().fix(wall, before, first, second)
        self.calls.append(len(self.record) > n)

    def reconstruct(self, old, mean, left, right, all_edges, walls_only=False):
        self.ref = old
        self.endpoints = (left, right)
        self.recovered = u = super().reconstruct(old, mean, left, right, all_edges, walls_only)
        return u

    def measurements(self, base, du, depth, case):
        out = super().measurements(base, du, depth, case)
        if case != "hybrid":
            return out
        m, e, stats, ref, energy = out
        new = self.recovered
        left, right = self.endpoints
        x, y = normals(new, self.n)
        u, v = x - left, y - right
        i, j = self.inside

        def flat(a):
            return a.reshape(len(new), -1)

        # Include any interior change larger than velocity storage noise.
        changed = np.nonzero((abs(flat(u)[:, i]) > 1e-9) | (abs(flat(v)[:, i]) > 1e-9))
        if not len(changed[0]):
            return out
        row, face = changed
        here, there = i[face], j[face]
        pick = (row, here)
        alpha, beta = flat(u)[pick], flat(v)[pick]
        d = depth[:, self.tri]
        dn = np.roll(d, -1, axis=2)
        a, b = flat(d)[pick], flat(dn)[pick]
        require(np.all(np.minimum(a, b) > 0), "dry internal slope")
        coeff = profile_delta(a, b, alpha, beta)
        self.worst_coeff = max(self.worst_coeff, float(abs(coeff).max()))
        self.internal_wet += len(face)
        self.max_endpoint = max(self.max_endpoint, float(abs(np.r_[alpha, beta]).max()))
        h, g = flat(self.q)[pick], flat(self.r)[pick]
        p, r = h + alpha, g + beta
        self.new_turns += int(((h * g >= 0) & (p * r < 0)).sum())
        for z in np.flatnonzero((p * h < 0) | (r * g < 0)):
            self.sign_changes.append(
                {
                    "utc": self.times[self.clock + row[z]],
                    "cell": int(here[z] // 3),
                    "neighbor": int(there[z] // 3),
                    "nodes": [
                        int(self.tri.ravel()[here[z]]),
                        int(np.roll(self.tri, -1, axis=1).ravel()[here[z]]),
                    ],
                    "length_m": float(self.length.ravel()[here[z]]),
                    "depth_m": [float(a[z]), float(b[z])],
                    "before_m_s": [float(h[z]), float(g[z])],
                    "after_m_s": [float(p[z]), float(r[z])],
                    "normal_adjustment_m_s": float(coeff[z]),
                    "new_reversal": bool(h[z] * g[z] >= 0 and p[z] * r[z] < 0),
                }
            )
        q = np.zeros_like(u)
        flat(q)[pick] = coeff
        flat(q)[row, there] = -coeff
        # Verify integrated residuals separately on both sides using quadrature.
        residual = np.zeros_like(h)
        tau, quadrature = np.polynomial.legendre.leggauss(5)
        for t, w in zip((1 + tau) / 2, quadrature / 2, strict=True):
            basis = 16 * t * (1 - t) * (1 - 2 * t) ** 2
            residual += w * ((1 - t) * a + t * b) * ((1 - t) * alpha + t * beta + coeff * basis)
        self.after_max = max(self.after_max, float(abs(residual * self.length.ravel()[here]).max()))
        wx, wy = weights(d, dn)
        changes = (u * wx + v * wy + (4.0 / 15) * (d + dn) * q) * self.length
        changes[:, self.mask] = 0.0
        self.after_net = max(self.after_net, float(abs(changes.sum(2)).max()))
        self.after_max = max(self.after_max, float(abs(changes).max()))
        # Compare energy on the few affected elements, retaining any exterior open profile.
        keep = np.unique(np.r_[here // 3, there // 3])
        ct = d[:, keep]
        require(np.all(ct > 0), "partly wet triangle")
        mask = self.mask[keep] & ~self.banks[keep]

        def lifted(c):
            return c[:, :, :, None] * self.n[keep]

        # Exterior profile fits the original midpoint volume.
        c0 = (
            profile_delta(
                ct, np.roll(ct, -1, axis=2), 0.5 * (x - y)[:, keep], 0.5 * (y - x)[:, keep]
            )
            * mask
        )
        c1 = c0 + q[:, keep]
        area = self.area[keep]
        vertices = new[:, keep]
        start, _ = bubble_energy(area, ct, vertices, lifted(c0))
        end, speed = bubble_energy(area, ct, vertices, lifted(c1))
        energy += end - start
        vv = base.transpose(0, 2, 1)[:, self.tri[keep]] + vertices
        # Convex hull bounds for linear part and each bubble <= 1 in magnitude.
        envelope = np.linalg.norm(vv, axis=-1).max(2) + np.abs(c1).sum(2)
        self.worst_froude = max(
            self.worst_froude, float(np.max(envelope / np.sqrt(9.81 * ct.min(2))))
        )
        for t in np.linspace(0, 1, 129):
            z = 16 * t * (1 - t) * (1 - 2 * t) ** 2
            velocity = (1 - t) * vertices + t * np.roll(vertices, -1, axis=2) + z * lifted(c1)
            speed = np.maximum(speed, np.linalg.norm(velocity, axis=-1).max((1, 2)))
            original = (1 - t) * h + t * g
            trial = (1 - t) * p + t * r + z * coeff
            self.samples += int(((original * trial < 0) & (abs(trial) > 1e-9)).sum())
        self.max_speed = max(self.max_speed, float(speed.max()))
        stats["peak_m_s"] = max(stats["peak_m_s"], self.max_speed)
        return m, e, stats, ref, energy

    def summary(self):
        d = super().summary()
        d.update(
            sign_changes=self.sign_changes,
            internal_faces_adjusted_hours=self.internal_wet,
            maximum_added_profile_m_s=self.worst_coeff,
            max_adjusted_transfer_m3_s=self.after_max,
            max_adjusted_net_m3_s=self.after_net,
            highest_adjusted_froude_bound=self.worst_froude,
            new_endpoint_reversals=self.new_turns,
            flipped_samples_on_129_points=self.samples,
            post_peak_sample_m_s=self.max_speed,
            max_adjusted_endpoint_m_s=self.max_endpoint,
        )
        return d
