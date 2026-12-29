"""Continuous and divergence-free transmission of a section correction.

The field is a transport, m²/s. All corrections have zero edge integral.
Unit j requests normal +1 at the smaller aperture node and -1 at the other.
"""

import numpy as np
from velocities import E

N = 6
POLY = ((0, 0), (1, 0), (0, 1), (2, 0), (1, 1), (0, 2), (3, 0), (2, 1), (1, 2), (0, 3))
INT = np.eye(3)
OTHER = 3 - E.sum(1)


def p(xy, dx=0, dy=0):
    x, y = xy
    return np.array(
        [
            (
                x ** (i - dx)
                * y ** (j - dy)
                * (i if dx == 1 else i * (i - 1) if dx == 2 else 1)
                * (j if dy == 1 else j * (j - 1) if dy == 2 else 1)
            )
            if i >= dx and j >= dy
            else 0.0
            for i, j in POLY
        ]
    )


def local(xy):
    return np.stack([p(xy), p(xy, 1), p(xy, 0, 1)])


def grad(m):
    return np.stack((-m[..., 1], m[..., 0]), axis=-1)


def curl(g):
    return np.stack((g[..., 1], -g[..., 0]), axis=-1)


def macro(tri, vertex):
    # Coordinates are local and isotropically scaled. Divide the scalar
    # potential by the same length so that its gradients are unchanged.
    origin = tri.mean(0)
    span = np.linalg.norm(tri[E[:, 0]] - tri[E[:, 1]], axis=1).max()
    v = (tri - origin) / span
    g = grad(vertex)
    a = []
    b = []

    def place(j, x):
        return np.outer(np.eye(3)[j], x).ravel()

    for j, (r, s) in enumerate(E):
        for k in (r, s):
            for h, m in enumerate(local(v[k])):
                a.append(place(j, m))
                b.append(np.zeros(N) if not h else g[k, :, h - 1])
        # Boundary subtriangle j lies against outer edge E[j].
        point = (v[r] + v[s]) * 0.5
        normal = curl(v[s] - v[r])
        a.append(place(j, normal @ local(point)[1:]))
        b.append((g[r] + g[s]) @ normal * 0.5)
    for j in (1, 2):
        for coeff in local(np.zeros(2)):
            a.append(place(j, coeff) - place(0, coeff))
            b.append(np.zeros(N))
    for j in range(3):
        # The spoke from vertex j is shared by patches j and j-1. Values
        # and gradients already agree at its two ends.
        test = curl(v[j]) @ local(0.5 * v[j])[1:]
        a.append(place(j, test) - place((j - 1) % 3, test))
        b.append(np.zeros(N))
    a, b = np.asarray(a), np.asarray(b)
    assert a.shape == (30, 30)
    coefficients = np.linalg.solve(a, b)
    return (
        coefficients.reshape(3, 10, N),
        v,
        span,
        float(np.linalg.cond(a)),
        float(abs(a @ coefficients - b).max()),
    )


def nodes(field, shore):
    rows = {int(i): [] for i in field.nodes}
    for edge, adjacent in field.filled.items():
        if len(adjacent) != 1:
            continue
        site = field.apertures.get(edge)
        if site is None and not shore:
            continue
        vector = field.xy[edge[1]] - field.xy[edge[0]]
        n = curl(vector) / np.linalg.norm(vector)
        if site is not None:
            n = np.asarray(site["mesh"]["normal"])
        for j, i in enumerate(edge):
            if i in rows:
                value = np.zeros(N)
                if site is not None:
                    value[site["index"] - 25] = 1.0 - 2 * j
                rows[i].append((n, value))
    zero = {int(i): np.zeros((N, 2)) for i in field.connected}
    condition = 0.0
    unsupported = []
    for node, terms in rows.items():
        normals, targets = map(np.stack, zip(*terms, strict=True))
        vec = np.linalg.lstsq(normals, targets, rcond=1.0e-10)[0]
        if np.max(abs(normals @ vec - targets)) > 1.0e-9:
            # Collinear continuation of a shoreline cannot support two
            # different normal values at one shared point.
            keep = np.any(targets != 0.0, axis=1)
            vec = np.linalg.lstsq(normals[keep], targets[keep], rcond=1.0e-10)[0]
            unsupported.append(node)
        else:
            condition = max(condition, float(np.linalg.cond(normals)))
        zero[node] = vec.T
    return zero, {
        "max_condition": condition,
        "unavailable_nodes": unsupported,
        "max_vector_ratio": float(
            max(np.linalg.norm(v, axis=1).max() for v in zero.values())
        ),
    }


class Lift:
    def __init__(self, t, vertex):
        self.t = t
        self.vertices = np.stack([vertex[i] for i in t.vertices])
        self.coef, self.local, self.span, self.condition, self.error = macro(
            t.xy, self.vertices
        )
        self.short = np.zeros((3, N, 2))
        self.nodal = np.zeros((3, N, 2))
        self.own = []
        for j, (a, b) in enumerate(E):
            r, s = t.vertices[a], t.vertices[b]
            n = t.normals[j]
            if t.hash[j] is not None:
                index = t.hash[j]["index"] - 25
                sign = 1.0 if r < s else -1.0
                factor = np.dot(curl(t.grad[b]), n)
                self.short[j, index, 0] = sign / factor
                self.own.append(j)
            # A mean-zero bubble cancels the linearly interpolated flux.
            strength = -3.0 * ((self.vertices[a] + self.vertices[b]) @ n)
            self.nodal[j] = strength[:, None] * n
        assert len(self.own) <= 1

    def sample(self, w, mode, piece=None):
        # Returns [points, apertures, component].
        if mode == "macro":
            j = (
                np.argmin(w[:, OTHER], axis=1)
                if piece is None
                else np.full(len(w), piece, int)
            )
            result = np.zeros((len(w), N, 2))
            for k in range(3):
                mask = j == k
                if mask.any():
                    blocks = np.stack([local(pos)[1:] for pos in w[mask] @ self.local])
                    result[mask] = curl((blocks @ self.coef[k]).transpose(0, 2, 1))
            return result
        if mode == "quadratic":
            out = np.zeros((len(w), N, 2))
            for j in self.own:
                a, b = E[j]
                derivative = (
                    w[:, a, None] * self.t.grad[b] + w[:, b, None] * self.t.grad[a]
                )
                out += curl(derivative)[:, None, :] * self.short[j, None, :, 0, None]
            return out
        assert mode == "continuous"
        u = w[:, E[:, 0]] * w[:, E[:, 1]]
        return np.einsum("ki,ind->knd", w, self.vertices) + np.einsum(
            "ki,ind->knd", u, self.nodal
        )

    def internal_jump(self):
        peak = 0.0
        x = np.linspace(0.0, 1.0, 19)
        for j in range(3):
            w = (1 - x)[:, None] * INT[j] + x[:, None] / 3.0
            a = self.sample(w, "macro", j)
            b = self.sample(w, "macro", (j - 1) % 3)
            peak = max(peak, float(abs(a - b).max()))
        return peak

    def divergence(self, mode):
        if mode == "quadratic":
            return 0.0
        if mode == "continuous":
            g = self.t.grad
            div = np.einsum("ind,id->n", self.vertices, g)
            out = np.tile(div, (3, 1))
            for j, (a, b) in enumerate(E):
                out[a] += self.nodal[j] @ g[b]
                out[b] += self.nodal[j] @ g[a]
            return float(abs(out).max())
        # Evaluate the derivative of the implemented polynomial in physical
        # coordinates by centred differences, independently of its curl form.
        peak = 0.0
        for j, (a, b) in enumerate(E):
            w = np.array(
                [
                    INT[a] * 0.2 + INT[b] * 0.3 + 0.5 / 3.0,
                    INT[a] * 0.4 + INT[b] * 0.41 + 0.19 / 3.0,
                ]
            )
            div = np.zeros((len(w), N))
            step = self.span * 1.0e-5
            for k in range(2):
                shift = step * self.t.grad[:, k]
                div += (
                    self.sample(w + shift, "macro", j)
                    - self.sample(w - shift, "macro", j)
                )[:, :, k] / (2.0 * step)
            peak = max(peak, float(abs(div).max()))
        return peak
