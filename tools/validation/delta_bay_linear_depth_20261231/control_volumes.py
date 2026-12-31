"""Control-volume tests on each half of every interior face."""

import itertools

import numpy as np
from elements import normals
from neighborhood import Neighborhood
from profile_transfer import profile_delta
from recover import require, weights


def basis(t):
    return 4 * t * (1 - t) * (1 - 2 * t), 16 * t * (1 - t) * (1 - 2 * t) ** 2


def moments(a, b, alpha, beta):
    """Wet segment integrals of the original linear slope change and two smooth terms."""
    result = []
    nodes, mass = np.polynomial.legendre.leggauss(4)
    for start in (0.0, 0.5):
        linear = cubic = quartic = 0.0
        for t, w in zip(start + (1 + nodes) / 4, mass / 4, strict=True):
            depth = (1 - t) * a + t * b
            u, v = basis(t)
            linear = linear + w * depth * ((1 - t) * alpha + t * beta)
            cubic = cubic + w * depth * u
            quartic = quartic + w * depth * v
        result.append((linear, cubic, quartic))
    return result


def fit(m):
    (r, s, t), (u, v, w) = m
    den = s * w - t * v
    require(np.min(abs(den)) > 1e-15, "singular segment fit")
    return ((u * t - r * w) / den).astype(np.float32), ((r * v - u * s) / den).astype(np.float32)


def speeds(length, d, vector, profile, cubics):
    """Exact energy on the wet triangles, including both interior and exterior terms."""
    z, w = np.polynomial.legendre.leggauss(6)
    total = np.zeros(len(d))
    sampled = np.zeros(len(d))
    for a, x in zip((z + 1) / 2, w / 2, strict=True):
        for b, y in zip((z + 1) / 2, w / 2, strict=True):
            l = np.array([a, (1 - a) * b, (1 - a) * (1 - b)])
            r = np.roll(l, -1)
            s = 4 * l * r * (l - r)
            t = 16 * l * r * (l - r) ** 2
            velocity = (
                np.einsum("btij,i->btj", vector, l)
                + np.einsum("btij,i->btj", profile, t)
                + np.einsum("btij,i->btj", cubics, s)
            )
            square = np.square(velocity).sum(-1)
            total += x * y * (1 - a) * (square * length * (d @ l)).sum(1)
            sampled = np.maximum(sampled, np.sqrt(square.max(1)))
    return total, sampled


def roots(coef):
    points = np.polynomial.polynomial.polyroots(coef)
    return sorted(float(z.real) for z in points if abs(z.imag) < 1e-9 and 0 < z.real < 1)


def counterflow(h, g, p, r, a, b, c, s, length):
    """Compare previous and proposed velocity by partitioning at every real root."""
    prior = [h, g - h]
    now = [p, r - p + 4 * s + 16 * c, -12 * s - 80 * c, 8 * s + 128 * c, -64 * c]
    earlier, later = roots(prior), roots(now)
    bins = sorted({0.0, 1.0, *earlier, *later})
    distance = loss = gain = 0.0
    k = np.polynomial.polynomial
    m = k.polyint(k.polymul(prior, [a, b - a]))
    n = k.polyint(k.polymul(now, [a, b - a]))
    for u, v in itertools.pairwise(bins):
        t = (u + v) / 2
        if k.polyval(t, prior) * k.polyval(t, now) < 0:
            distance += v - u
            loss += abs(k.polyval(v, m) - k.polyval(u, m))
            gain += abs(k.polyval(v, n) - k.polyval(u, n))
    return {
        "before": len(earlier),
        "after": len(later),
        "length_m": float(distance * length),
        "displaced_m3_s": float(loss * length),
        "opposing_m3_s": float(gain * length),
    }


class Halves(Neighborhood):
    def __init__(self, *args, independent):
        super().__init__(*args)
        self.independent = independent
        self.sign_changes = []
        self.after_max = 0.0
        self.max_speed = 0.0
        self.worst_froude = 0.0
        self.internal_wet = 0
        self.total_halves = 0
        self.reverse_halves = 0
        self.exceed = 0
        self.turns = 0
        self.shortened = 0
        self.max_loss = 0.0
        self.max_gain = 0.0
        self.max_gap = 0.0
        self.total_gap = 0.0
        self.max_jump = 0.0
        self.coef_max = 0.0
        self.max_clock = 0.0

    def reconstruct(self, old, mean, left, right, all_edges, walls_only=False):
        self.ref = old
        self.endpoints = (left, right)
        self.recovered = u = super().reconstruct(old, mean, left, right, all_edges, walls_only)
        return u

    def measurements(self, base, du, depth, case):
        out = super().measurements(base, du, depth, case)
        if case != "hybrid":
            return out
        _m, _e, _stats, _ref, _energy = out
        new = self.recovered
        left, right = self.endpoints
        x, y = normals(new, self.n)
        u, v = x - left, y - right
        i, j = self.inside

        def flat(a):
            return a.reshape(len(new), -1)

        # Support mask follows actual edits and is common to both neighbors.
        row, face = np.nonzero((abs(flat(u)[:, i]) > 1e-9) | (abs(flat(v)[:, i]) > 1e-9))
        d = depth[:, self.tri]
        dn = np.roll(d, -1, axis=2)
        here, there = i[face], j[face]
        pick = (row, here)
        alpha, beta = flat(u)[pick], flat(v)[pick]
        a, b = flat(d)[pick], flat(dn)[pick]
        require(np.all(np.minimum(a, b) > 0), "dry internal slope")
        segments = moments(a, b, alpha, beta)
        coeff = profile_delta(a, b, alpha, beta)
        cubic = np.zeros_like(coeff)
        if self.independent and len(face):
            cubic, coeff = fit(segments)
        # Compare both halves of all original interior faces. Partial wet support
        # is triangular on an exposed shoreline or a linear trapezoid otherwise.
        for k, (z0, z1) in enumerate(((d, 0.5 * (d + dn)), (0.5 * (d + dn), dn))):
            wx, wy = weights(z0, z1)
            if k == 0:
                wx, wy = 0.5 * wx + 0.25 * wy, 0.25 * wy
            else:
                wx, wy = 0.25 * wx, 0.25 * wx + 0.5 * wy
            goal = (wx * self.q + wy * self.r) * self.length
            error = (wx * u + wy * v) * self.length
            _, p3, p4 = segments[k]
            flat(error)[pick] += (p3 * cubic + p4 * coeff) * self.length.ravel()[here]
            changed = flat(error)[:, i]
            old = flat(goal)[:, i]
            beyond = 0.01 + 2e-6 * abs(old)
            self.total_halves += int(old.size)
            self.exceed += int((abs(changed) > beyond).sum())
            self.reverse_halves += int(
                ((old * (old + changed) < 0) & (abs(changed) > beyond)).sum()
            )
            self.after_max = max(self.after_max, float(abs(changed).max()))
        if not len(face):
            return self.refine(
                out, base, d, new, x, y, np.zeros(u.shape), np.zeros(u.shape), here, there
            )
        self.internal_wet += len(face)
        self.coef_max = max(self.coef_max, float(np.max(np.abs(np.r_[coeff, cubic]))))
        h, g = flat(self.q)[pick], flat(self.r)[pick]
        p, r = h + alpha, g + beta
        for z, part in enumerate(face):
            rec = counterflow(
                h[z],
                g[z],
                p[z],
                r[z],
                a[z],
                b[z],
                float(coeff[z]),
                float(cubic[z]),
                self.length.ravel()[here[z]],
            )
            self.max_loss = max(self.max_loss, rec["displaced_m3_s"])
            self.max_gain = max(self.max_gain, rec["opposing_m3_s"])
            self.max_gap = max(self.max_gap, rec["length_m"])
            self.total_gap += rec["length_m"]
            self.turns += int(rec["after"] > rec["before"])
            self.shortened += int(rec["after"] < rec["before"])
            if rec["before"] != rec["after"]:
                self.sign_changes.append(
                    dict(
                        utc=self.times[self.clock + row[z]],
                        cell=int(here[z] // 3),
                        neighbor=int(there[z] // 3),
                        before_m_s=[float(h[z]), float(g[z])],
                        after_m_s=[float(p[z]), float(r[z])],
                        **rec,
                    )
                )
        # Both cell orientations see one shared normal profile.
        quart = np.zeros(u.shape)
        cub = np.zeros(u.shape)
        quart.reshape(len(new), -1)[pick] = coeff
        quart.reshape(len(new), -1)[row, there] = -coeff
        cub.reshape(len(new), -1)[pick] = cubic
        cub.reshape(len(new), -1)[row, there] = np.where(self.swap[face], cubic, -cubic)
        for t in np.linspace(0, 1, 17):
            s, z = basis(t)
            o = np.where(self.swap[face], 1 - t, t)
            s2, z2 = basis(o)
            jump = (
                (1 - t) * flat(x)[pick]
                + t * flat(y)[pick]
                + s * cubic
                + z * coeff
                + (1 - o) * flat(x)[row, there]
                + o * flat(y)[row, there]
                + s2 * flat(cub)[row, there]
                + z2 * flat(quart)[row, there]
            )
            self.max_jump = max(self.max_jump, float(abs(jump).max()))
        return self.refine(out, base, d, new, x, y, quart, cub, here, there)

    def refine(self, out, base, d, new, x, y, quart, cub, here, there):
        if not len(here):
            return out
        m, e, stats, ref, energy = out
        keep = np.unique(np.r_[here // 3, there // 3])
        ct = d[:, keep]
        require(np.all(ct > 0), "partly wet triangle")
        mask = self.mask[keep] & ~self.banks[keep]

        def lifted(c):
            return c[:, :, :, None] * self.n[keep]

        c0 = (
            profile_delta(
                ct, np.roll(ct, -1, axis=2), 0.5 * (x - y)[:, keep], 0.5 * (y - x)[:, keep]
            )
            * mask
        )
        c1 = c0 + quart[:, keep]
        c2 = cub[:, keep]
        area = self.area[keep]
        vertices = new[:, keep]
        start, _ = speeds(area, ct, vertices, lifted(c0), lifted(np.zeros_like(c0)))
        end, speed = speeds(area, ct, vertices, lifted(c1), lifted(c2))
        energy += end - start
        vv = base.transpose(0, 2, 1)[:, self.tri[keep]] + vertices
        envelope = np.linalg.norm(vv, axis=-1).max(2) + (np.abs(c1) + np.abs(c2)).sum(2)
        self.worst_froude = max(
            self.worst_froude, float(np.max(envelope / np.sqrt(9.81 * ct.min(2))))
        )
        for t in np.linspace(0, 1, 129):
            s, z = basis(t)
            velocity = (
                (1 - t) * vertices
                + t * np.roll(vertices, -1, axis=2)
                + z * lifted(c1)
                + s * lifted(c2)
            )
            speed = np.maximum(speed, np.linalg.norm(velocity, axis=-1).max((1, 2)))
        peak = np.linalg.norm(self.ref, axis=-1).max((1, 2))
        self.max_clock = max(
            self.max_clock,
            float(np.divide(speed, peak, out=np.zeros_like(peak), where=peak > 0).max()),
        )
        self.max_speed = max(self.max_speed, float(speed.max()))
        stats["peak_m_s"] = max(stats["peak_m_s"], self.max_speed)
        return m, e, stats, ref, energy

    def summary(self):
        d = super().summary()
        d.update(
            changed_reversals=self.sign_changes,
            internal_faces_adjusted_hours=self.internal_wet,
            maximum_added_profile_m_s=self.coef_max,
            max_half_residual_m3_s=self.after_max,
            highest_adjusted_froude_bound=self.worst_froude,
            added_reversals=self.turns,
            lost_reversals=self.shortened,
            nominal_half_faces=self.total_halves,
            failures=self.exceed,
            half_reversals_above_tolerance=self.reverse_halves,
            max_counter_length_m=self.max_gap,
            maximum_lost_transfer_m3_s=self.max_loss,
            maximum_opposing_transfer_m3_s=self.max_gain,
            summed_opposition_m_hours=self.total_gap,
            max_jump_smooth_m_s=self.max_jump,
            post_peak_sample_m_s=self.max_speed,
            max_affected_hour_ratio=self.max_clock,
        )
        return d
