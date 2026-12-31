"""A single quadratic flux trace with exact scalar transport on either side of each zero."""

import numpy as np
from graph import frame, lerp
from operators import divide
from receipts import require


def coefficients(f):
    # Point samples in endpoint, endpoint, midpoint order.
    return np.column_stack((f.h * f.n, f.h.mean(1) * f.n.mean(1)))


def trace(g, f, i, F):
    b = frame(g.join, i)
    c = frame(g.receive, i).flip(g.swap)
    require(np.min(b.h) > 0 and np.min(c.h) > 0, "dry opening")
    y, z = coefficients(b), coefficients(c)
    rb = b.ds / f.x.area[g.pair]
    rc = c.ds / f.z.area
    q = (rb[:, None] * y + rc[:, None] * z) / (rb + rc)[:, None]
    total = (rb * f.bay + rc * f.coast) / (rb + rc)
    h = (b.h + c.h) * 0.5
    q += ((F - total) / np.mean(h, axis=1) / b.L)[:, None] * np.column_stack((h, h.mean(1)))
    return b, c, y, z, q


def exchange(b, c, q, F):
    first, last, middle = q.T
    a = 2 * (first + last - 2 * middle)
    d = last - first - a
    # Stable quadratic roots, with a separate linear branch.
    disc = d * d - 4 * a * first
    pivot = -0.5 * (d + np.copysign(np.sqrt(np.maximum(disc, 0)), d))
    r1, r2 = divide(pivot, a), divide(first, pivot)
    r1 = np.where(a == 0, divide(-first, d), r1)
    r2 = np.where(a == 0, 0.0, r2)
    roots = np.where(disc[:, None] > 0, np.column_stack((r1, r2)), 0.0)
    roots = np.sort(roots.clip(0, 1), axis=1)
    sides = np.column_stack((np.zeros(len(q)), roots, np.ones(len(q))))
    volume = np.zeros((len(q), 2))
    salt = np.zeros(len(q))
    temp = np.zeros(len(q))
    for j in range(3):
        span = sides[:, j + 1] - sides[:, j]
        for xi in (-1 / np.sqrt(3), 1 / np.sqrt(3)):
            s = sides[:, j] + 0.5 * (xi + 1) * span
            transfer = 0.5 * span * b.L * ((a * s + d) * s + first)
            out = transfer > 0
            volume[:, 0] += np.maximum(0.0, transfer)
            volume[:, 1] += np.maximum(0.0, -transfer)
            salt += transfer * np.where(out, lerp(b.salt, s), lerp(c.salt, s))
            temp += transfer * np.where(out, lerp(b.temp, s), lerp(c.temp, s))
    error = float(np.max(abs(volume[:, 0] - volume[:, 1] - F)))
    require(
        error < 1e-6 and np.isfinite(salt).all() and np.isfinite(temp).all(),
        "invalid integrated transfer",
    )
    return {
        "split_error": error,
        "gross": float(volume.sum()),
        "two_way": int(np.all(volume > 1e-8, axis=1).sum()),
        "salt": float(salt.sum()),
        "temperature": float(temp.sum()),
    }
