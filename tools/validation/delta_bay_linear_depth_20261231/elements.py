"""Compare independent vector representations on the *same* triangle grid."""

from collections import defaultdict

import numpy as np
from recover import require, weights


def normals(u, n):
    """Normal velocity at the first and second endpoint of each edge."""
    return (u * n).sum(-1), (np.roll(u, -1, axis=2) * n).sum(-1)


def linear_energy(area, h, v):
    """Degree-three triangle quadrature, integrating h |u|² with lumped wet nodal depths."""
    h = np.maximum(h, 0.0)
    sh, sv = h.sum(2), v.sum(2)
    centroid = sh / 3 * np.square(sv / 3).sum(-1)
    edges = ((sh[:, :, None] + 2 * h) / 5 * np.square((sv[:, :, None, :] + 2 * v) / 5).sum(-1)).sum(
        2
    )
    return ((25 * edges - 27 * centroid) * area).sum(1) / 96


def bubble_energy(area, h, v, bubbles):
    """Product quadrature on a triangle. Degree 9 before the affine Jacobian."""
    z, w = np.polynomial.legendre.leggauss(6)
    h = np.maximum(h, 0.0)
    total = np.zeros(len(h))
    sampled = np.zeros(len(h))
    for a, x in zip((z + 1) / 2, w / 2, strict=True):
        for b, y in zip((z + 1) / 2, w / 2, strict=True):
            l = np.array([a, (1 - a) * b, (1 - a) * (1 - b)])
            r = np.roll(l, -1)
            phi = 16 * l * r * (l - r) ** 2
            u = np.einsum("btij,i->btj", v, l) + np.einsum("btij,i->btj", bubbles, phi)
            square = np.square(u).sum(-1)
            total += x * y * (1 - a) * (square * area * (h @ l)).sum(1)
            sampled = np.maximum(sampled, np.sqrt(square.max(1)))
    return total, sampled


class Cells:
    def __init__(self, mesh, keys):
        self.tri = tri = mesh.tri
        xy = np.column_stack((mesh.x, mesh.y))[tri]
        diff = np.roll(xy, -1, axis=1) - xy
        area = 0.5 * (diff[:, 0, 0] * diff[:, 1, 1] - diff[:, 0, 1] * diff[:, 1, 0])
        require(np.all(abs(area) > 0), "degenerate mesh")
        self.area = abs(area)
        self.length = L = np.linalg.norm(diff, axis=-1)
        self.n = n = (
            np.stack((diff[:, :, 1], -diff[:, :, 0]), axis=-1)
            * np.sign(area)[:, None, None]
            / L[:, :, None]
        )
        self.previous = previous = np.roll(n, 1, axis=1)
        self.det = n[:, :, 0] * previous[:, :, 1] - n[:, :, 1] * previous[:, :, 0]
        require(np.all(abs(self.det) > 1e-12), "singular corner")
        owners = defaultdict(list)
        for t, row in enumerate(tri):
            for i, k in enumerate(row):
                owners[tuple(sorted((k, row[(i + 1) % 3])))].append(3 * t + i)
        require({len(v) for v in owners.values()} == {1, 2}, "non-manifold edge")
        outside = np.asarray([v[0] for v in owners.values() if len(v) == 1], int)
        left, right = np.asarray([v for v in owners.values() if len(v) == 2], int).T
        self.inside = left, right
        self.ext = outside
        self.mask = np.zeros(L.shape, bool)
        self.mask.ravel()[outside] = True
        self.associated = self.mask.any(axis=1)
        self.exposure = L.ravel()[outside]
        self.boundary_triangles = self.tri.ravel()[outside]
        other = np.roll(self.tri, -1, axis=1).ravel()
        self.boundary_end = other[outside]
        self.swap = self.tri.ravel()[left] != self.tri.ravel()[right]
        loc = {e: i for i, e in enumerate(outside)}
        external = set(loc)
        self.edges = {}
        for k in keys:
            edge = [owners[tuple(sorted(e))][0] for e in mesh.edges[k]]
            self.edges[k] = np.array([loc[q] for q in edge])
            external.difference_update(edge)
        self.wall = np.array([loc[q] for q in sorted(external)])
        self.banks = np.zeros(L.shape, bool)
        self.banks.ravel()[sorted(external)] = True
        self.eligible = int((self.mask | np.roll(self.mask, 1, axis=1)).sum())

    def reconstruct(self, old, mean, left, right, all_edges, walls_only=False):
        """Recover the two independent normal constraints of a cell at each vertex."""
        dx = mean - left
        dy = mean - right
        if not all_edges:
            active = self.banks if walls_only else self.mask
            dx = dx * active
            dy = dy * active
        dy = np.roll(dy, 1, axis=2)
        correction = (
            np.stack(
                (
                    dx * self.previous[:, :, 1] - dy * self.n[:, :, 1],
                    dy * self.n[:, :, 0] - dx * self.previous[:, :, 0],
                ),
                axis=-1,
            )
            / self.det[:, :, None]
        )
        # Estimate the effect of a distinct float32 transport coefficient representation.
        return old + correction.astype(np.float32)

    def faces(self, pair):
        return [x.reshape(len(x), -1)[:, self.ext] for x in pair]

    def internal(self, adjusted, old):
        i, j = self.inside
        v, w = [q.reshape(len(q), -1) for q in adjusted]
        jump = max(
            abs(v[:, i] + np.where(self.swap, w[:, j], v[:, j])).max(),
            abs(w[:, i] + np.where(self.swap, v[:, j], w[:, j])).max(),
        )
        changed = max(
            abs((x - y).reshape(len(x), -1)[:, i]).max() for x, y in zip(adjusted, old, strict=True)
        )
        return float(jump), float(changed)

    def measurements(self, base, du, depth, case):
        """All velocities are [time, component, node]. Later values only validate a candidate."""
        v = du.transpose(0, 2, 1)[:, self.tri]
        old = base.transpose(0, 2, 1)[:, self.tri]
        h = depth[:, self.tri]
        original = normals(v, self.n)
        u, w = self.faces(original)
        slope = np.zeros_like(u)
        jump = internal = limit = 0.0
        start = linear_energy(self.area, h, v)
        energy = start.copy()
        extra = np.zeros_like(energy)
        representation = v
        a, b = depth[:, self.boundary_triangles], depth[:, self.boundary_end]
        x, y = weights(a, b)
        length = self.exposure
        if case in ("local", "rt", "hybrid"):
            aim = 0 if case == "hybrid" else (original[0] + original[1]) / 2
            representation = self.reconstruct(v, aim, *original, case == "rt", case == "hybrid")
            energy = linear_energy(self.area, h, representation)
            effective = normals(representation, self.n)
            jump, internal = self.internal(effective, original)
            u, w = self.faces(effective)
        if case == "limit":
            limit = float(abs(u - w).max() / 2)
            u = w = (u + w) / 2
        lo = np.where(
            a > 0, 0.0, np.divide(a, a - b, out=np.zeros_like(a), where=(a <= 0) & (b > 0))
        )
        hi = np.where(
            b > 0, 1.0, np.divide(a, a - b, out=np.zeros_like(a), where=(b <= 0) & (a > 0))
        )
        weight = hi - lo

        def basis(t):
            return 16 * t * (1 - t) * (1 - 2 * t) ** 2

        z, q = np.polynomial.legendre.leggauss(8)
        terms = [
            (lo + weight * (xi + 1) * 0.5, weight * qi * 0.5) for xi, qi in zip(z, q, strict=True)
        ]
        area = sum((a * (1 - t) + b * t) * d * basis(t) for t, d in terms)
        desired = (u + w) * np.maximum(a + b, 0) * 0.25
        if case in ("bubble", "hybrid"):
            slope = np.divide(
                desired - x * u - y * w, area, out=np.zeros_like(area), where=area > 0
            ).astype(np.float32)
            if case == "hybrid":
                slope[:, self.wall] = 0.0
            c = np.zeros((len(h), 3 * len(self.tri)))
            c[:, self.ext] = slope
            keep = self.associated
            active = c.reshape(h.shape)[:, keep, :, None] * self.n[keep]
            corrected, extra = bubble_energy(
                self.area[keep], h[:, keep], representation[:, keep], active
            )
            energy += corrected - linear_energy(
                self.area[keep], h[:, keep], representation[:, keep]
            )
            l = representation.reshape((len(h), -1, 2))[:, self.ext]
            r = np.roll(representation, -1, axis=2).reshape((len(h), -1, 2))[:, self.ext]
            e = slope[:, :, None] * self.n.reshape(-1, 2)[self.ext]
            for t in (0.125, 0.5 - 0.5 / np.sqrt(2.0), 0.25, 0.75, 0.5 + 0.5 / np.sqrt(2.0), 0.875):
                speed = np.linalg.norm((1 - t) * l + t * r + basis(t) * e, axis=2).max(1)
                extra = np.maximum(extra, speed)
        exact = x * u + y * w + slope * area
        speed = np.linalg.norm(representation, axis=-1)
        maximum = np.maximum(speed.max((1, 2)), extra)
        absolute = np.square(old + representation).sum(-1)
        critical = (absolute >= 9.81 * h) & (np.square(old).sum(-1) < 9.81 * h)
        lost = (speed > 0) & (h <= 0)
        through = np.zeros_like(u)
        peak = np.maximum(abs(u), abs(w))
        for t, d in terms:
            water = a * (1 - t) + b * t
            velocity = u * (1 - t) + w * t + slope * basis(t)
            through += abs(velocity) * water * d
            peak = np.maximum(peak, abs(velocity))
        wet = (x + y) > 0
        worst = peak * wet
        stats = {
            "peak_m_s": float(maximum.max()),
            "critical": int(critical.sum()),
            "dry": int(lost.sum()),
            "normal_limit_jump_m_s": limit,
            "maximum_interior_jump_m_s": jump,
            "maximum_interior_change_m_s": internal,
            "wall_speed_m_s": float(worst[:, self.wall].max()),
            "max_pointwise_throughput_m3_s": float((through * length)[:, self.wall].sum(1).max()),
        }
        return desired * length, exact * length, stats, start, energy
