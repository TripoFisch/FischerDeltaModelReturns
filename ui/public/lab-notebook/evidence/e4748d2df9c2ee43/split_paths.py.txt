"""Nonnegative multi-path experiments. Only the frozen prefix enters the inverse."""

from __future__ import annotations

import sys
from itertools import combinations

import numpy as np
from arrival_cases import (
    BEYOND,
    HOUR,
    close,
    controls,
    evaluate,
    package,
    paired,
    routed,
)
from receipts import compress, save, short

SPEEDS = (2.0, 1.0, 0.5)
FIXED = np.array([0.25, 0.50, 0.25])
SIDE = np.array([0.0, 0.75, 0.25])


def fit(X, y):
    """Quadratic least-squares estimate on all faces of the simplex."""
    energy = np.sum(X * X)
    if len(y) < 24 or energy <= 1.0e-12:
        return FIXED.copy(), True
    weight = 0.10 * energy
    H = X.T @ X + weight * np.eye(3)
    c = X.T @ y + weight * FIXED
    best = None
    for size in (1, 2, 3):
        for index in combinations(range(3), size):
            pos = list(index)
            arr = H[np.ix_(pos, pos)]
            K = np.block(
                [[arr, np.ones((size, 1))], [np.ones((1, size)), np.zeros((1, 1))]]
            )
            z = np.linalg.solve(K, np.r_[c[pos], 1.0])[:-1]
            if min(z) < -1.0e-12:
                continue
            w = np.zeros(3)
            w[pos] = np.maximum(0.0, z)
            w /= w.sum()
            cost = np.sum((X @ w - y) ** 2) + weight * np.sum((w - FIXED) ** 2)
            if best is None or cost < best[0]:
                best = (cost, w)
    if best is None:
        raise ArithmeticError("No feasible path mixture")
    return best[1], False


def estimate(p, arr):
    sl = slice(p.cutoff - 95, p.cutoff + 1)
    panel = np.column_stack([v.a[sl] for v in arr] + [p.y[sl]])
    changes = panel[6:] - panel[:-6]
    changes = changes[np.isfinite(changes).all(axis=1)]
    coef, default = fit(changes[:, :3], changes[:, 3])
    return coef, {"changes": len(changes), "fallback": default}


def mixture(arr, w):
    if np.min(w) < 0 or abs(sum(w) - 1) > 1.0e-12 or len(w) != len(arr):
        raise ValueError("Invalid fractions")
    if any(
        not np.array_equal(arr[0].incoming, x.incoming, equal_nan=True) for x in arr
    ):
        raise ValueError("Mismatched feeder records")
    a, s = (
        sum(v * getattr(z, attribute) for z, v in zip(arr, w, strict=True) if v > 0)
        for attribute in ("a", "storage")
    )
    return close(a, arr[0].incoming, s)


def parallel(p):
    arr = [
        routed(p, {k: d / (HOUR * c) for k, d in p.route["dist_m"].items()})
        for c in SPEEDS
    ]
    base = controls(p, arr[1])
    result = {m: base[m] for m in ("hold", "anchor")}
    w, stats = estimate(p, arr)
    for name, coef in (("three", FIXED), ("side", SIDE), ("inverse", w)):
        path = mixture(arr, coef)
        a, y = paired(p, path)
        q = path.a[BEYOND:] + (y[-1] - a[-1])
        info = {"weights": coef.tolist(), **stats} if name == "inverse" else None
        result[name] = package(p, path, q, info)
    return result


if __name__ == "__main__":
    out = compress(evaluate(sys.argv[1], parallel))
    save(out, sys.argv[2])
    short(out)
    inv = [
        z["methods"]["inverse"]["details"]
        for s in out["rows"].values()
        for z in s.values()
        if "methods" in z
    ]
    print("Available inverses", sum(not s["fallback"] for s in inv), "of", len(inv))
