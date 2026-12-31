"""Tangential lifting of a shared normal profile, bounded throughout a triangle."""

from collections import Counter
from functools import lru_cache

import numpy as np
from control_volumes import Halves, basis, profile_delta, roots, speeds
from limiter import constrained
from recover import require


@lru_cache(None)
def coefficients(n):
    """Bernstein control coefficients of the linear, cubic and quartic barycentric bases."""
    a = np.asarray([[i, j, n - i - j] for i in range(n + 1) for j in range(n + 1 - i)], float)
    b = np.roll(a, -1, axis=1)
    scale = n * (n - 1) * (n - 2)
    c = 4 * a * b * (a - b) / scale
    d = (
        16
        * a
        * b
        * ((a - 1) * (a - 2) + (b - 1) * (b - 2) - 2 * (a - 1) * (b - 1))
        / (scale * (n - 3))
    )
    f = 27 * np.prod(a, axis=1) / scale
    return a / n, c, d, f


def lift(v, p, q, tangent, limit, interior, ports=None):
    """Dimensionless cone for each Bernstein coefficient. No fitting to current observations."""
    active = np.flatnonzero(np.any((p != 0) | (q != 0), axis=1))
    for n in (8, 16, 32):
        a, b, c, r = coefficients(n)
        start = a @ v + b @ p + c @ q
        norm = np.linalg.norm(start, axis=1).max()
        if norm <= limit:
            return n, None, p, q, np.zeros(2)
        matrix = [g[:, k, None] * tangent[k] for k in active for g in (b, c)]
        if ports:
            matrix.extend(
                (b[:, k] - c[:, k] * ratio)[:, None] * normal for k, ratio, normal in ports
            )
        if interior:
            matrix.extend(r[:, None] * x for x in np.eye(2))
        if not matrix or not limit:
            continue
        # No nonzero contribution can be made at the original vertices.
        directions = np.stack(matrix, axis=2)
        use = np.any(directions != 0, axis=(1, 2))
        x, status = constrained(
            start[use] / limit, directions[use], -4 * np.ones(len(matrix)), 4 * np.ones(len(matrix))
        )
        if x is None:
            continue
        x = (x * limit).astype(np.float32)
        cubic = p.copy()
        quart = q.copy()
        for j, k in enumerate(active):
            cubic[k] += x[2 * j] * tangent[k]
            quart[k] += x[2 * j + 1] * tangent[k]
        if ports:
            for j, (k, ratio, normal) in enumerate(ports):
                term = x[2 * len(active) + j] * normal
                cubic[k] += term
                quart[k] -= ratio * term
        extra = x[-2:] if interior else np.zeros(2)
        return n, status, cubic, quart, extra
    return 32, "failed", p, q, np.zeros(2)


def energy(area, d, v, p, q, extra):
    z, w = np.polynomial.legendre.leggauss(6)
    result = np.zeros(len(d))
    sampled = np.zeros(len(d))
    for a, x in zip((z + 1) / 2, w / 2, strict=True):
        for b, y in zip((z + 1) / 2, w / 2, strict=True):
            l = np.array([a, (1 - a) * b, (1 - a) * (1 - b)])
            r = np.roll(l, -1)
            s = 4 * l * r * (l - r)
            t = 16 * l * r * (l - r) ** 2
            velocity = (
                np.einsum("btij,i->btj", v, l)
                + np.einsum("btij,i->btj", q, t)
                + np.einsum("btij,i->btj", p, s)
                + 27 * np.prod(l) * extra
            )
            square = np.square(velocity).sum(-1)
            result += x * y * (1 - a) * (square * area * (d @ l)).sum(1)
            sampled = np.maximum(sampled, np.sqrt(square.max(1)))
    return result, sampled


class Bernstein(Halves):
    def __init__(self, *args, interior, ports=False):
        super().__init__(*args, independent=True)
        self.interior = interior
        self.ports = ports
        self.open_actions = []
        self.extra_reversals = 0
        self.eligible_ports = np.zeros(self.mask.shape, dtype=bool)
        outside = "delta" if "delta" in self.edges else "open"
        self.eligible_ports.ravel()[self.ext[self.edges[outside]]] = True
        self.events = Counter()
        self.maximum_control = 0.0
        self.max_projection = 0.0
        self.max_flux = 0.0
        self.extra_peak = 0.0
        self.tangent_peak = 0.0
        self.nfailed = 0
        self.samples = []
        self.examples = []

    def refine(self, out, base, d, new, x, y, quart, cub, here, there):
        m, e, stats, ref, material = out
        flowing = self.mask & ~self.banks
        exposed = np.flatnonzero(np.any(flowing, axis=1))
        keep = np.unique(np.r_[exposed, here // 3, there // 3])
        ct = d[:, keep]
        require(np.all(ct > 0), "partly wet lifted triangle")
        mask = flowing[keep]
        vertices = new[:, keep]
        total = base.transpose(0, 2, 1)[:, self.tri[keep]] + vertices
        c0 = (
            profile_delta(
                ct, np.roll(ct, -1, axis=2), 0.5 * (x - y)[:, keep], 0.5 * (y - x)[:, keep]
            )
            * mask
        )

        def lifted(c):
            return c[:, :, :, None] * self.n[keep]

        area = self.area[keep]
        start, _ = speeds(area, ct, vertices, lifted(c0), lifted(np.zeros_like(c0)))
        p0 = lifted(cub[:, keep])
        q0 = lifted(c0 + quart[:, keep])
        p, q = p0.copy(), q0.copy()
        extra = np.zeros(p.shape[:2] + (2,))
        tang = np.stack((-self.n[keep, :, 1], self.n[keep, :, 0]), axis=2)
        peak = np.linalg.norm(self.ref, axis=-1).max((1, 2))
        f, g, h, _ = coefficients(8)
        controls = (
            np.einsum("ji,btik->btjk", f, vertices)
            + np.einsum("ji,btik->btjk", g, p)
            + np.einsum("ji,btik->btjk", h, q)
        )
        bound = np.linalg.norm(controls, axis=-1).max(2)
        limits = peak * 1.009998
        # A lower bound on the gravity wave speed suffices throughout a fully wet triangle.
        courant = (np.linalg.norm(total - vertices, axis=-1).max(2) + bound) / np.sqrt(
            9.81 * ct.min(2)
        )
        adjust = np.nonzero(bound > limits[:, None])
        self.events["unmodified"] += int(bound.size - len(adjust[0]))
        for i, j in zip(*adjust, strict=True):
            degree, status, c3, c4, h0 = lift(
                vertices[i, j], p[i, j], q[i, j], tang[j], limits[i], self.interior
            )
            if status == "failed" and self.ports:
                options = []
                for k in np.flatnonzero(self.eligible_ports[keep[j]]):
                    a, b = ct[i, j, k], ct[i, j, (k + 1) % 3]
                    options.append((k, (a - b) / (4 * (a + b)), self.n[keep[j], k]))
                if options:
                    degree, state, c3, c4, h0 = lift(
                        vertices[i, j], p[i, j], q[i, j], tang[j], limits[i], False, options
                    )
                    status = "open" if state == "Solved" else state
                    for k, _, normal in options:
                        h, g = self.q[i, keep[j], k], self.r[i, keep[j], k]

                        def count(s, z, k=k, normal=normal, h=h, g=g):
                            u, v = s[k] @ normal, z[k] @ normal
                            return len(
                                roots(
                                    [
                                        h,
                                        g - h + 4 * u + 16 * v,
                                        -12 * u - 80 * v,
                                        8 * u + 128 * v,
                                        -64 * v,
                                    ]
                                )
                            )

                        n0, n1 = count(p[i, j], q[i, j]), count(c3, c4)
                        self.extra_reversals += max(n1 - n0, 0)
                        self.open_actions.append(
                            {
                                "cell": int(keep[j]),
                                "utc": self.times[self.clock + i],
                                "status": status,
                                "edge": int(k),
                                "before": int(n0),
                                "after": int(n1),
                                "cubic_normal_m_s": float(c3[k] @ normal),
                                "quartic_normal_m_s": float(c4[k] @ normal),
                            }
                        )
            p[i, j], q[i, j], extra[i, j] = c3, c4, h0
            self.events[f"{status or 'elevated'}_{degree}"] += 1
            f, g, h, r = coefficients(degree)
            w = f @ vertices[i, j] + g @ c3 + h @ c4 + r[:, None] * h0
            bound[i, j] = np.linalg.norm(w, axis=1).max()
            courant[i, j] = (
                np.linalg.norm(total[i, j] - vertices[i, j], axis=-1).max() + bound[i, j]
            ) / np.sqrt(9.81 * ct[i, j].min())
            if status == "failed" or bound[i, j] > 1.01 * peak[i]:
                self.nfailed += 1
                if len(self.examples) < 4:
                    self.examples.append(
                        {
                            "cell": int(keep[j]),
                            "utc": self.times[self.clock + i],
                            "ratio": float(bound[i, j] / peak[i]),
                        }
                    )
        self.extra_peak = max(self.extra_peak, float(abs(extra).max()))
        change = np.linalg.norm(p - p0, axis=-1) + np.linalg.norm(q - q0, axis=-1)
        self.tangent_peak = max(self.tangent_peak, float(change.max()))
        # The signs and transfer errors of the original normal profile remain valid
        # only if the stored lift has negligible normal component at both orders.
        z = abs(np.sum((p - p0) * self.n[keep], axis=-1)) + abs(
            np.sum((q - q0) * self.n[keep], axis=-1)
        )
        if self.ports:
            unaffected = ~self.eligible_ports[keep]
            self.max_projection = max(self.max_projection, float(z[:, unaffected].max()))
            residual = np.zeros_like(z)
            nodes, mass = np.polynomial.legendre.leggauss(5)
            du = np.sum((p - p0) * self.n[keep], axis=-1)
            dv = np.sum((q - q0) * self.n[keep], axis=-1)
            for t, w in zip((nodes + 1) / 2, mass / 2, strict=True):
                s, r = basis(t)
                residual += w * ((1 - t) * ct + t * np.roll(ct, -1, axis=2)) * (s * du + r * dv)
            amount = abs(residual * self.length[keep])
            self.max_flux = max(self.max_flux, float(amount.sum((1, 2)).max()))
        else:
            self.max_projection = max(self.max_projection, float(z.max()))
            self.max_flux = max(
                self.max_flux, float((z * self.length[keep] * ct.max(2)[:, :, None]).max())
            )
        self.maximum_control = max(self.maximum_control, float(bound.max()))
        self.worst_froude = max(self.worst_froude, float(courant.max()))
        self.max_clock = max(
            self.max_clock,
            float(
                np.divide(
                    bound, peak[:, None], out=np.zeros_like(bound), where=peak[:, None] > 0
                ).max()
            ),
        )
        end, sampled = energy(area, ct, vertices, p, q, extra)
        material += end - start
        self.max_speed = max(self.max_speed, float(sampled.max()))
        stats["peak_m_s"] = max(stats["peak_m_s"], self.max_speed)
        return m, e, stats, ref, material

    def summary(self):
        d = super().summary()
        d.update(
            hull_status=dict(self.events),
            failed_triangles=self.nfailed,
            failure_examples=self.examples,
            global_control_bound_m_s=self.maximum_control,
            max_lift_normal_m_s=self.max_projection,
            max_lift_transfer_bound_m3_s=self.max_flux,
            max_interior_term_m_s=self.extra_peak,
            max_tangential_coefficients_m_s=self.tangent_peak,
        )
        if self.ports:
            d.update(open_faces=self.open_actions, added_open_reversals=self.extra_reversals)
        return d
