"""Passive rotating barotropic balance on shared discharge faces.

Solve for normal modes with the positive frequency convention exp(i omega t).
Use mass-normalized unknowns for the linear algebra. Recompute local volume
and power residuals from the physical transports before accepting any result.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

G = 9.80665
RHO = 1025.0
F38 = 2 * 7.292115e-5 * np.sin(np.deg2rad(38))
M2 = 2 * np.pi / (12.4206 * 3600)


@dataclass
class Solution:
    level: np.ndarray
    flow: np.ndarray
    velocity: np.ndarray
    budget: dict


def incidence(a, b, n):
    """Positive q flows from patch a to patch b, with -1 outside."""
    j = np.arange(len(a))
    x, y = a >= 0, b >= 0
    return sparse.csc_matrix(
        (
            np.r_[np.ones(x.sum()), -np.ones(y.sum())],
            (np.r_[a[x], b[y]], np.r_[j[x], j[y]]),
        ),
        shape=(n, len(a)),
    )


def skew(adj, axis, section):
    """Collocate kinetic amplitudes and use their exact adjoint.

    A uniform grid contributes one half from each face on an axis. Where
    several openings share a side, normalize their squared weights to one
    quarter in proportion to opening area. A dry side contributes zero.
    """
    transforms = []
    for d in (0, 1):
        op = None
        for side in (1, -1):
            faces = (adj * side).maximum(0.0).tocoo()
            selection = axis[faces.col] == d
            i, j = faces.row[selection], faces.col[selection]
            denom = np.bincount(i, weights=section[j], minlength=adj.shape[0])
            weights = 0.5 * np.sqrt(section[j] / denom[i])
            half = sparse.csc_matrix((weights, (i, j)), shape=adj.shape)
            op = half if op is None else op + half
        transforms.append(op)
    x, y = transforms
    s = y.T @ x
    r = (s - s.T).tocsc()
    assert (r + r.T).nnz == 0
    return r


class Basin:
    def __init__(self, geometry, rotation=F38, speed=0.5, coast="out", manning=0.020):
        self.c = np.array(geometry["cells"], dtype=float)
        self.n = len(self.c)
        self.rotation = float(rotation)
        self.speed = float(speed)
        self.coast = coast
        use = (
            geometry["b"] >= 0
            if coast == "closed"
            else np.ones(len(geometry["a"]), dtype=bool)
        )
        a, b, axis, width, area, length = [
            geometry[k][use] for k in ("a", "b", "axis", "width", "section", "length")
        ]
        self.a, self.b, self.axis = a, b, axis
        self.area = area
        self.width = width
        self.east, self.west = b < 0, a < 0
        self.mass = length / area
        self.depth = area / width
        self.rate = G * manning**2 * self.speed * self.depth ** (-4 / 3)
        self.B = incidence(a, b, self.n)
        self.omega_op = skew(self.B, axis, area)
        self.P = (
            sparse.diags(np.sqrt(G / self.c))
            @ self.B
            @ sparse.diags(self.mass ** (-0.5))
        )
        self.forcing = G * self.west / np.sqrt(self.mass)
        self.estimate = []
        for d in (0, 1):
            # The local velocity is a cross-sectional mean over all open
            # sides parallel to this axis. It is a separate point estimate.
            faces = abs(self.B) @ sparse.diags((axis == d).astype(float))
            norm = faces @ area
            self.estimate.append(sparse.diags(1 / np.where(norm > 0, norm, 1)) @ faces)
        assert np.all(self.c > 0) and np.all(self.area > 0)
        assert self.west.any() and ((coast == "closed") != self.east.any())

    def load(self, w):
        """Surface at the outer end of each east half-cell per exported q."""
        z = np.zeros(len(self.area), dtype=complex)
        if self.coast == "out":
            z[self.east] = 1 / (
                self.width[self.east] * np.sqrt(G * self.depth[self.east])
            )
        elif self.coast == "tail":
            # Reflecting continuation. Each outlet has a 24 km channel of
            # the same depth and width, with the same linear friction.
            v = self.rate[self.east] + 1j * w
            k = np.sqrt(1j * w * v / (G * self.depth[self.east]))
            z[self.east] = v / (G * self.area[self.east] * k * np.tanh(k * 24000.0))
        elif self.coast != "closed":
            raise ValueError(self.coast)
        assert np.min(z.real) >= -1e-13
        return z

    def solve(self, w, force_block=False):
        assert w > 0
        z = self.load(w)
        diag = self.rate + 1j * w + G * z / self.mass
        if self.rotation or force_block:
            block = sparse.bmat(
                [
                    [1j * w * sparse.eye(self.n), self.P],
                    [-self.P.T, sparse.diags(diag) + self.rotation * self.omega_op],
                ],
                format="csc",
            )
            rhs = np.r_[np.zeros(self.n, dtype=complex), self.forcing]
            solution = splu(block, permc_spec="COLAMD").solve(rhs)
            a, b = np.split(solution, [self.n])
        else:
            resolved = self.P @ sparse.diags(1 / diag)
            lhs = 1j * w * sparse.eye(self.n) + resolved @ self.P.T
            a = splu(lhs.tocsc()).solve(-(resolved @ self.forcing))
            b = (self.forcing + self.P.T @ a) / diag
        eta = a / np.sqrt(G * self.c)
        q = b / np.sqrt(self.mass)
        audit = self.balance(w, z, eta, q)
        uv = np.column_stack([op @ q for op in self.estimate])
        return Solution(eta, q, uv, audit)

    def balance(self, w, z, eta, q):
        # Independent checks in m³/s and in momentum divided by density.
        storage = 1j * w * self.c * eta
        divergence = self.B @ q
        net = q[self.west].sum() - q[self.east].sum()
        pressure = G * (self.B.T @ eta + self.west)
        inertia = (1j * w + self.rate) * self.mass * q
        rot = (
            self.rotation
            * np.sqrt(self.mass)
            * (self.omega_op @ (np.sqrt(self.mass) * q))
        )
        east = G * z * q
        power = 0.5 * RHO
        source = power * G * q[self.west].sum().real
        friction = power * np.sum(self.rate * self.mass * abs(q) ** 2)
        exchange = power * np.sum(G * z.real * abs(q) ** 2)
        coriolis = power * np.vdot(q, rot).real

        def relative(delta, scale):
            return float(np.max(abs(delta)) / max(float(np.max(abs(scale))), 1e-20))

        errors = {
            "mass": relative(storage + divergence, abs(storage) + abs(divergence)),
            "domain": relative(storage.sum() - net, abs(storage).sum()),
            "momentum": relative(
                pressure - inertia - rot - east,
                abs(pressure) + abs(inertia) + abs(rot) + abs(east),
            ),
            "power": relative(
                source - friction - exchange, abs(friction) + abs(exchange)
            ),
            "coriolis": relative(coriolis, abs(friction) + abs(exchange)),
        }
        assert np.isfinite(eta).all() and np.isfinite(q).all()
        assert (
            friction >= 0
            and source > 0
            and exchange >= 0
            and max(errors.values()) <= 1e-7
        ), errors
        return {
            "errors": errors,
            "power_W": {
                "mouth": source,
                "dissipated": friction,
                "east": exchange,
                "rotation": coriolis,
            },
            "west_m3_s": abs(q[self.west].sum()),
            "east_m3_s": abs(q[self.east].sum()),
            "storage_m3": abs(np.sum(self.c * eta)),
            "peak_speed_ms": float(np.max(abs(q) / self.area)),
            "peak_surface_m": float(np.max(abs(eta))),
        }


def uniform(n=300, L=30000.0, W=1000.0, H=10.0):
    dx = L / n
    return {
        "a": np.r_[-1, np.arange(n)],
        "b": np.r_[np.arange(n), -1],
        "axis": np.zeros(n + 1, dtype=int),
        "section": np.full(n + 1, W * H),
        "width": np.full(n + 1, W),
        "length": dx * np.r_[0.5, np.ones(n - 1), 0.5],
        "cells": np.full(n, W * dx),
    }


def test_tank():
    n = 300
    x = (np.arange(n) + 0.5) * 100
    w = M2
    b = Basin(uniform(n), rotation=0, coast="closed")
    k = np.sqrt(1j * w * (1j * w + b.rate[0]) / (G * 10))
    analytic = np.cosh(k * (30000.0 - x)) / np.cosh(k * 30000.0)
    p = b.solve(w)
    np.testing.assert_allclose(p.level, analytic, atol=2e-6, rtol=0)
    np.testing.assert_allclose(p.level, b.solve(w, True).level, atol=1e-10, rtol=0)
    a = Basin(uniform(n), rotation=0, speed=0.0, coast="out").solve(w)
    np.testing.assert_allclose(
        a.level, np.exp(-1j * w * x / np.sqrt(G * 10)), atol=2e-6, rtol=0
    )


def test_rotation():
    # A symmetric pair of channels joined across one horizontal face.
    mesh = {
        "a": np.array([-1, -1, 0, 2, 0, 1, 1, 3]),
        "b": np.array([0, 2, 1, 3, 2, 3, -1, -1]),
        "axis": np.array([0, 0, 0, 0, 1, 1, 0, 0]),
        "width": np.full(8, 500.0),
        "length": np.array([250.0, 250.0, 500.0, 500.0, 500.0, 500.0, 250.0, 250.0]),
        "section": np.full(8, 5000.0),
        "cells": np.full(4, 250000.0),
    }
    f = Basin(mesh, F38).solve(M2)
    b = Basin(mesh, -F38).solve(M2)
    np.testing.assert_allclose(f.level[[2, 3, 0, 1]], b.level, atol=1e-10, rtol=0)
    assert not np.allclose(f.level, b.level)
    passive = Basin(mesh, coast="tail").solve(M2)
    assert passive.budget["power_W"]["east"] > 0
