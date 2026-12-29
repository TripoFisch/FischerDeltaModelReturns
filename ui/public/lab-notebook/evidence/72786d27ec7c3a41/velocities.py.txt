"""Shared-edge velocity adjustments and the isolated cubic transport formula."""

import numpy as np

from pressure_audit import pulse

E = np.asarray([[0, 1], [1, 2], [2, 0]])
U = np.eye(3)
GAUSS, WEIGHTS = np.polynomial.legendre.leggauss(4)
S = np.r_[0.0, 0.5, 1.0, 0.5 * (1.0 + GAUSS)]
W = WEIGHTS / 2
TEST = (
    np.array(
        [[i, j, 20 - i - j] for i in range(1, 20) for j in range(1, 20 - i)], float
    )
    / 20
)
assert len(TEST) == 171
POINTS = np.vstack(
    [U, TEST, *[(1 - S[:, None]) * U[a] + S[:, None] * U[b] for a, b in E]]
)


def key(pair):
    return tuple(sorted(map(int, pair)))


class Field:
    def __init__(self, z, meta, c):
        self.z = z
        self.c = c
        self.xy = np.column_stack((z.x, z.y))
        self.rows = c.rows
        self.apertures = {key(site["mesh"]["nodes"]): site for site in pulse(meta)}
        self.cells = {site["mesh"]["cell"] for site in self.apertures.values()}
        self.nodes = np.unique(list(self.apertures))
        self.incident = np.flatnonzero(np.any(np.isin(z.tri, self.nodes), axis=1))
        self.connected = np.unique(z.tri[self.incident])
        self.edges = {key(pair) for cell in self.incident for pair in z.tri[cell][E]}
        self.filled = {
            key(pair): [] for cell in self.incident for pair in z.tri[cell][E]
        }
        for i, tri in enumerate(z.tri):
            for pair in tri[E]:
                k = key(pair)
                if k in self.filled:
                    self.filled[k].append(i)
        self.targets = z.q[c.rows]
        self.size = len(c.rows)
        self.h = {int(k): z.depth[k] + c.a @ c.m[:, k] for k in self.connected}
        self.u = {int(k): c.ref[:, k].astype(float) for k in self.connected}
        self.norm = np.linalg.norm(c.ref.astype(float), axis=2).max(axis=1)
        self.correction = self.endpoint()

    def endpoint(self):
        # Minimum-norm point displacement, supporting shared endpoints as well.
        conditions = {int(a): [] for a in self.nodes}
        for (a, b), site in self.apertures.items():
            n = np.array(site["mesh"]["normal"])
            m = 0.5 * (self.u[a] + self.u[b]) @ n
            for k in (a, b):
                conditions[k].append((n, m - self.u[k] @ n))
        shifts = {int(k): np.zeros((self.size, 2)) for k in self.connected}
        for k, items in conditions.items():
            matrix = np.stack([v[0] for v in items])
            residual = np.stack([v[1] for v in items])
            shift = np.linalg.lstsq(matrix, residual, rcond=None)[0]
            if not np.allclose(matrix @ shift, residual, rtol=1.0e-9, atol=1.0e-10):
                raise ValueError("conflicting target normals at vertex")
            shifts[k] = shift.T
        return shifts


class Triangle:
    def __init__(self, f, i, method):
        self.i = int(i)
        self.f = f
        self.method = method
        self.vertices = f.z.tri[i]
        self.xy = f.xy[self.vertices]
        self.grad = np.linalg.inv(np.vstack((self.xy.T, np.ones(3))))[:, :2]
        self.rot = np.column_stack((self.grad[:, 1], -self.grad[:, 0]))
        self.depth = np.column_stack([f.h[k] for k in self.vertices])
        assert np.isfinite(self.depth).all()
        self.usable = self.depth.min(axis=1) >= 0.1
        h = self.depth.copy()
        h[~self.usable] = 1.0
        self.h = h
        self.u = np.stack([f.u[k] for k in self.vertices], axis=1)
        self.keys = [key(self.vertices[e]) for e in E]
        self.width = np.linalg.norm(self.xy[E[:, 1]] - self.xy[E[:, 0]], axis=1)
        self.normals = []
        self.hash = []
        for j, (a, b) in enumerate(E):
            delta = self.xy[b] - self.xy[a]
            n = np.array([delta[1], -delta[0]]) / self.width[j]
            if n @ (self.xy[a] - self.xy.mean(0)) < 0:
                n = -n
            self.normals.append(n)
            self.hash.append(f.apertures.get(self.keys[j]))
        if method == "local":
            self.local()
        else:
            self.continuous()

    def local(self):
        self.linear = np.zeros_like(self.u)
        self.quad = np.zeros((len(self.u), 3, 3, 2))
        self.ledger = np.zeros(len(self.u))
        for j, (a, b) in enumerate(E):
            site = self.hash[j]
            if site is None:
                continue
            n = self.normals[j]
            assert np.allclose(n, site["mesh"]["normal"])
            u0 = self.u[:, a] @ n
            du = self.u[:, b] @ n - u0
            h0 = self.h[:, a]
            dh = self.h[:, b] - h0
            mean = -du * dh / 12.0
            aa = (u0 + 0.5 * du) * (h0 + 0.5 * dh) - u0 * h0 - mean
            bb = du * dh / 3.0
            self.ledger += mean * self.width[j]
            scale = self.rot[b] @ n
            v = 3 - a - b
            height = (self.xy[a] - self.xy[v]) @ n
            self.linear[:, a] += (
                aa[:, None] * self.rot[b] / scale
                + mean[:, None] * (self.xy[a] - self.xy[v]) / height
            )
            self.linear[:, b] += (
                aa[:, None] * self.rot[a] / scale
                + mean[:, None] * (self.xy[b] - self.xy[v]) / height
            )
            self.quad[:, a, b] += bb[:, None] * self.rot[b] / scale
            self.quad[:, b, a] += bb[:, None] * self.rot[b] / scale
            self.quad[:, b, b] += bb[:, None] * self.rot[a] / scale

    def continuous(self):
        self.linear = np.stack([self.f.correction[k] for k in self.vertices], axis=1)
        self.two = np.zeros_like(self.linear)
        self.four = np.zeros_like(self.linear)
        self.ledger = np.zeros(len(self.u))
        for j, (a, b) in enumerate(E):
            n = self.normals[j]
            ha, hb = self.h[:, a], self.h[:, b]
            ua = self.linear[:, a] @ n
            ub = self.linear[:, b] @ n
            ha_avg = 0.5 * (ha + hb)
            mean = ((2 * ha + hb) * ua + (ha + 2 * hb) * ub) / 6.0
            if self.hash[j] is not None:
                self.ledger += mean * self.width[j]
                continue
            if self.method == "quadratic":
                c2 = -6.0 * mean / ha_avg
                c4 = np.zeros(len(c2))
            elif self.method == "quartic":
                c2 = -2.0 * (ua + ub)
                c4 = -30.0 * mean / ha_avg - 5.0 * c2
            else:
                raise ValueError(self.method)
            self.two[:, j] = c2[:, None] * n
            self.four[:, j] = c4[:, None] * n

    def sample(self, w, derivative=False):
        # Shared sample positions or a single moving point at each time.
        moving = w.ndim == 3

        def blend(v):
            if moving:
                return np.einsum("tpk,tkj->tpj", w, v)
            return np.einsum("pk,tkj->tpj", w, v)

        original = blend(self.u)
        change = blend(self.linear)
        if derivative:
            assert not moving
            slope = np.einsum("tkd,kr->tdr", self.linear, self.grad)[:, None]
            slope = np.broadcast_to(slope, (*change.shape, 2)).copy()
        if self.method == "local":
            # Conservative edge redistribution evaluated as a quadratic depth transport.
            if moving:
                q = np.einsum("tpi,tijd->tpjd", w, self.quad)
                change += np.einsum("tpjd,tpj->tpd", q, w)
            else:
                q = np.einsum("pi,tijd->tpjd", w, self.quad)
                change += np.einsum("tpjd,pj->tpd", q, w)
            depth = blend(self.h[:, :, None])
            change /= depth
            if derivative:
                slope += 2.0 * np.einsum("tpjd,jr->tpdr", q, self.grad)
                grad_h = self.h @ self.grad
                slope = (
                    slope - change[:, :, :, None] * grad_h[:, None, None, :]
                ) / depth[:, :, :, None]
        else:
            cols = w[..., E[:, 0]] * w[..., E[:, 1]]
            diff = w[..., E[:, 0]] - w[..., E[:, 1]]
            formula = "tpk,tkd->tpd" if moving else "pk,tkd->tpd"
            change += np.einsum(formula, cols, self.two)
            change += np.einsum(formula, cols * diff**2, self.four)
            if derivative:
                a, b = E.T
                d2 = w[:, a, None] * self.grad[b] + w[:, b, None] * self.grad[a]
                d4 = d2 * diff[:, :, None] ** 2 + 2.0 * (cols * diff)[:, :, None] * (
                    self.grad[a] - self.grad[b]
                )
                slope += np.einsum("pkr,tkd->tpdr", d2, self.two) + np.einsum(
                    "pkr,tkd->tpdr", d4, self.four
                )
        if derivative:
            g = np.einsum("tkd,kr->tdr", self.u, self.grad)
            return original, original + change, g, slope + g[:, None]
        return original + change

    def launch(self, j, style):
        site = self.hash[j]
        info = site["mesh"]
        n = self.normals[j]
        h = self.h[:, E[j]].mean(1)
        point = np.array(site["point"])
        original = info["setback"]
        edge = point + original * n
        if style == "center":
            edge = self.xy[E[j]].mean(0)
        if style == "mean":
            h = np.full(self.f.size, info["depth"])
        speed = abs(self.f.targets[:, site["index"]]) / (h * self.width[j])
        step = np.clip(7.5 * speed, 0.001, original)
        if style == "axis":
            step[:] = original
        xy = edge - step[:, None] * n
        owners = np.argmin(
            np.linalg.norm(xy[:, None, :] - self.f.z.cc[None, :, :], axis=2), axis=1
        )
        w = (
            np.column_stack((xy, np.ones(len(xy))))
            @ np.linalg.inv(np.vstack((self.xy.T, np.ones(3)))).T
        )
        usable = self.usable & (w.min(1) > 1.0e-10) & (owners == site["index"])
        velocity = self.sample(w[:, None, :])[:, 0] @ n
        return velocity, usable
