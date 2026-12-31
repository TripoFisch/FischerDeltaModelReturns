"""Face-normal transport on a fixed physical interval in an immutable issue."""

from dataclasses import dataclass

import numpy as np


def div(a, b, default=0.0):
    return np.divide(a, b, out=np.full_like(b, default, dtype=float), where=b != 0)


def total(case, fields):
    """Group edges with independently known ownership."""
    return fields @ np.eye(len(case.labels))[case.ids]


def sample(x, t):
    return x[..., 0, None] * (1 - t) + x[..., 1, None] * t


def profile(t, kind):
    s = 2 * t - 1
    if kind == "quartic":
        return 7.5 * s**2 * (1 - s**2)
    if kind == "sextic":
        return 13.125 * s**2 * (1 - s**2) ** 2
    return np.zeros_like(t)


def zeros(x):
    a, b = x[..., 0], x[..., 1]
    return np.where(a * b < 0, div(a, a - b), 0.0)


def gauss(cuts, order=8):
    """Intervals split at all original and modified normal zeros."""
    edges = np.sort(
        np.concatenate([np.zeros_like(cuts[..., :1]), cuts, np.ones_like(cuts[..., :1])], axis=-1)
    )
    x, w = np.polynomial.legendre.leggauss(order)
    left = edges[..., :-1, None]
    width = np.diff(edges)[..., None]
    shape = cuts.shape[:-1] + (-1,)
    return (left + 0.5 * (1 + x) * width).reshape(shape), (0.5 * w * width).reshape(shape)


@dataclass
class Candidate:
    name: str
    up: np.ndarray
    down: np.ndarray
    add: np.ndarray
    rejected: np.ndarray

    def evaluate(self, c, t):
        v = sample(c.normal, t)
        f = np.where(v >= 0, self.up[:, c.ids, None], self.down[:, c.ids, None])
        return f * v + self.add[:, c.ids, None] * profile(t, self.name)

    def endpoints(self, c):
        v = c.normal
        return v * np.where(v >= 0, self.up[:, c.ids, None], self.down[:, c.ids, None])

    def support(self, c):
        """Use exact polynomial breakpoints. The sextic has at most six roots."""
        cuts = zeros(c.normal)[..., None]
        peak = np.maximum(
            np.linalg.norm(np.stack([self.endpoints(c), c.tangent]), axis=0).max(2),
            np.linalg.norm(
                np.stack([np.zeros_like(c.tangent[..., 0]), sample(c.tangent, cuts)[..., 0]]),
                axis=0,
            ),
        )
        if self.name not in ("quartic", "sextic"):
            return cuts, peak
        extent = 4 if self.name == "quartic" else 6
        z = np.zeros(cuts.shape[:2] + (extent,))
        poly = np.polynomial.polynomial
        for row, edge in np.ndindex(peak.shape):
            constant = self.add[row, c.ids[edge]]
            coeff = np.zeros(extent + 1)
            v, w = c.normal[row, edge]
            s, t = c.tangent[row, edge]
            coeff[:2] = 0.5 * (v + w), 0.5 * (w - v)
            coeff[2::2] = constant * (
                np.array([7.5, -7.5]) if extent == 4 else np.array([13.125, -26.25, 13.125])
            )
            u = poly.polyroots(coeff)
            real = np.real(u[(abs(np.imag(u)) < 1e-9) & (abs(np.real(u)) < 1.0)])
            z[row, edge, : len(real)] = 0.5 * (1.0 + real)
            tang = 0.5 * np.array([s + t, t - s])
            sq = poly.polyadd(poly.polymul(coeff, coeff), poly.polymul(tang, tang))
            r = poly.polyroots(poly.polyder(sq))
            points = np.real(r[(abs(np.imag(r)) < 1e-8) & (abs(np.real(r)) < 1.0)])
            if len(points):
                peak[row, edge] = max(
                    peak[row, edge], float(np.sqrt(max(0.0, poly.polyval(points, sq).max())))
                )
        return np.concatenate((cuts, z), axis=-1), peak


def controls(c):
    t, w = gauss(zeros(c.normal)[..., None])
    base = sample(c.normal, t)
    weighted = sample(c.depth, t) * c.length[None, :, None] * w
    cross = total(c, weighted.sum(2))
    positive = np.maximum(base, 0.0)
    negative = np.maximum(-base, 0.0)

    def moments(v):
        return total(c, (v * weighted).sum(2)), total(c, (v * v * weighted).sum(2))

    p, ep = moments(positive)
    n, en = moments(negative)
    mid = total(c, c.depth.mean(2) * c.normal.mean(2) * c.length)
    return p, n, ep, en, cross, mid


def candidates(c):
    p, n, ep, en, area, _ = controls(c)
    q = c.target
    need = q - (p - n)
    zero = np.zeros_like(q)
    one = np.ones_like(q)
    good = np.zeros(q.shape, dtype=bool)
    yield Candidate("control", one, one, zero, good)
    ratio = div(q, p - n, 1.0)
    yield Candidate("scale", ratio, ratio, zero, (p == n) & (q != 0))
    for label in ("quartic", "sextic"):
        yield Candidate(label, one, one, div(need, area), area <= 0)
    # Scaling each direction preserves its spatial distribution and the
    # concentration transported within it, even if opposing branches coexist.
    disc = np.hypot(q, 2 * np.sqrt(p * n))
    plus = np.where(q >= 0, div(q + disc, 2 * p, 1.0), div(2 * n, disc - q, 1.0))
    minus = np.where(q <= 0, div(-q + disc, 2 * n, 1.0), div(2 * p, disc + q, 1.0))
    inverse = div(need, div(p * p, ep) + div(n * n, en))
    attempts = [
        ("reciprocal", plus, minus),
        ("least_energy", 1 + inverse * div(p, ep), 1 - inverse * div(n, en)),
    ]
    for name, u, v in attempts:
        bad = (
            ((u <= 0) & (p > 0))
            | ((v <= 0) & (n > 0))
            | ((p == 0) & (q > 0))
            | ((n == 0) & (q < 0))
        )
        bad |= ~(np.isfinite(u) & np.isfinite(v))
        yield Candidate(name, np.where(bad, 1.0, u), np.where(bad, 1.0, v), zero, bad)
