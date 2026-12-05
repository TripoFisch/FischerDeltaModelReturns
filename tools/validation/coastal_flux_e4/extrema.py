"""Analytic stationary-point search for affine u + affine q / affine H.

At fixed H, both velocity and its gradient are affine along the level segment.
Their norms are convex there, so a maximum is attained on the triangle boundary.
On each edge the squared speed/gradient is a polynomial divided by H^2/H^4.
The derivative numerators have degree four/three respectively. Endpoints plus
all real interior roots therefore cover the continuous-triangle maxima.
"""
from __future__ import annotations

import numpy as np


def norm_square_polynomial(p):
    """p=(row, powers0..2, vector components), returns ascending powers0..4."""
    out = np.zeros((len(p), 5))
    for i in range(3):
        for j in range(3):
            out[:, i + j] += np.einsum("ij,ij->i", p[:, i], p[:, j])
    return out


def stationary_points(coefficients):
    """Batched companion roots, with explicit endpoints and no grid sampling."""
    c = np.asarray(coefficients, float)
    if not np.isfinite(c).all():
        raise ValueError("Nonfinite extremum polynomial")
    points = np.zeros((len(c), c.shape[1] + 1))
    points[:, 1] = 1.
    nonzero = c != 0
    degree = np.max(np.where(nonzero, np.arange(c.shape[1]), 0), axis=1)
    for d in range(1, c.shape[1]):
        rows = np.flatnonzero(degree == d)
        if not len(rows):
            continue
        companion = np.zeros((len(rows), d, d))
        companion[:, 0] = -c[rows, d - 1::-1] / c[rows, d, None]
        if d > 1:
            companion[:, np.arange(1, d), np.arange(d - 1)] = 1.
        if not np.isfinite(companion).all():
            raise ValueError("Nonfinite extremum companion matrix")
        roots = np.linalg.eigvals(companion)
        if not np.isfinite(roots).all():
            raise ValueError("Nonfinite extremum roots")
        real = roots.real
        valid = (np.abs(roots.imag) <= 1e-7) & (real >= -1e-10) & (real <= 1 + 1e-10)
        points[rows, 2:2 + d] = np.where(valid, np.clip(real, 0, 1), 0.)
    return points


def derivative_numerator(squared, h0, dh, denominator_power):
    answer = np.zeros_like(squared)
    for k in range(5):
        answer[:, k] = (k - denominator_power) * dh * squared[:, k]
        if k < 4:
            answer[:, k] += (k + 1) * h0 * squared[:, k + 1]
    return answer


def triangle_extrema(h, u, q, gradients):
    """Return continuous speed and Frobenius-gradient maxima per triangle."""
    h, u, q = np.asarray(h), np.asarray(u), np.asarray(q)
    if h.ndim != 2 or h.shape[1] != 3 or np.min(h) < .1 or not all(np.isfinite(x).all() for x in (h, u, q)):
        raise ValueError("Finite affine triangle fields with H>=0.1m required")
    gu = np.einsum("tiv,tij->tvj", u, gradients)
    gq = np.einsum("tiv,tij->tvj", q, gradients)
    gh = np.einsum("ti,tij->tj", h, gradients)
    speed, slope = np.zeros(len(h)), np.zeros(len(h))
    for a, b in ((0, 1), (1, 2), (2, 0)):
        h0, dh = h[:, a], h[:, b] - h[:, a]
        u0, du = u[:, a], u[:, b] - u[:, a]
        q0, dq = q[:, a], q[:, b] - q[:, a]
        p = np.stack([u0 * h0[:, None] + q0,
                      u0 * dh[:, None] + du * h0[:, None] + dq,
                      du * dh[:, None]], axis=1)
        locations = stationary_points(derivative_numerator(norm_square_polynomial(p), h0, dh, 2))
        hh = h0[:, None] + dh[:, None] * locations
        uu = u0[:, None] + du[:, None] * locations[..., None]
        qq = q0[:, None] + dq[:, None] * locations[..., None]
        speed = np.maximum(speed, np.linalg.norm(uu + qq / hh[..., None], axis=-1).max(axis=1))

        n0 = gq * h0[:, None, None] - q0[:, :, None] * gh[:, None, :]
        dn = gq * dh[:, None, None] - dq[:, :, None] * gh[:, None, :]
        p = np.stack([gu * h0[:, None, None]**2 + n0,
                      2 * gu * (h0 * dh)[:, None, None] + dn,
                      gu * dh[:, None, None]**2], axis=1).reshape(len(h), 3, 4)
        coefficients = derivative_numerator(norm_square_polynomial(p), h0, dh, 4)
        # The quartic coefficient cancels algebraically, not approximately.
        locations = stationary_points(coefficients[:, :4])
        hh = h0[:, None] + dh[:, None] * locations
        numerator = n0[:, None] + dn[:, None] * locations[:, :, None, None]
        actual = gu[:, None] + numerator / hh[:, :, None, None]**2
        slope = np.maximum(slope, np.linalg.norm(actual, axis=(2, 3)).max(axis=1))
    return speed, slope
