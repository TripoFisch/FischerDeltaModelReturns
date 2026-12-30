"""Minimax integration for an offline area table. No observed target series."""

import json

import numpy as np
from scipy.optimize import linprog
from survey import curve, datasets, exact, methods, performance, serialized


def matrix(z, h):
    length = np.diff(z)
    dist = np.clip(h[:, None] - z[None, :-1], 0.0, length)
    right = dist**2 / (2 * length)
    left = dist - right
    out = np.zeros((len(h), len(z)))
    out[:, :-1] += left
    out[:, 1:] += right
    return out


def fit(bed, dx):
    cell = dx**2
    (_, z, a), (_, x, center), _ = list(methods(bed, dx))
    assert np.array_equal(z, x)
    area = a[-1]
    z0 = z[0]
    span = z[-1] - z0
    h = np.unique(np.r_[z, bed])
    # Between consecutive surveyed elevations the exact volume is linear.
    # The constraints here are on knots. An off-grid check remains necessary.
    v = matrix(z, h) / span
    t = exact(bed, cell, h)[1] / (span * area)
    base = a / area
    assert np.max(abs(v @ base - curve(z, a, h)[1] / (span * area))) < 1e-12
    dev = center / area - base
    gap = t - v @ base
    weight = np.column_stack([v @ dev, -np.ones_like(t)])
    res = linprog(
        [0.0, 1.0],
        A_ub=np.r_[weight, weight * [-1.0, 1.0]],
        b_ub=np.r_[gap, -gap],
        bounds=[(0.0, 1.0), (0.0, None)],
        method="highs",
    )
    assert res.success
    fraction = float(res.x[0])
    blend = base + fraction * dev
    lo = np.searchsorted(bed, h, side="left") / len(bed)
    hi = np.searchsorted(bed, h, side="right") / len(bed)
    measured = np.interp(h, z, base)
    ceiling = max(np.max(measured - lo), np.max(hi - measured))
    # Demand the same area bound immediately before and after every jump.
    index = np.minimum(np.searchsorted(z, h, side="right") - 1, len(z) - 2)
    u = (h - z[index]) / (z[index + 1] - z[index])
    m = np.zeros_like(v)
    i = np.arange(len(h))
    m[i, index] = 1.0 - u
    m[i, index + 1] = u
    vfull = np.c_[v, -np.ones_like(t)]
    sfull = np.c_[m, np.zeros_like(t)]
    ordering = np.c_[-np.diff(np.eye(len(z)), axis=0), np.zeros(len(z) - 1)]
    lhs = np.r_[vfull, np.c_[-v, -np.ones_like(t)], sfull, -sfull, ordering]
    rhs = np.r_[t, -t, lo + ceiling, ceiling - hi, np.zeros(len(z) - 1)]
    sol = linprog(
        np.r_[np.zeros(len(z)), 1.0],
        A_ub=lhs,
        b_ub=rhs,
        bounds=[(0.0, 0.0)] + [(0.0, 1.0)] * (len(z) - 2) + [(1.0, 1.0), (0.0, None)],
        method="highs",
        options={
            "primal_feasibility_tolerance": 1e-9,
            "dual_feasibility_tolerance": 1e-9,
        },
    )
    assert sol.success
    model = np.maximum.accumulate(np.clip(sol.x[:-1], 0, 1))
    assert np.max(abs(v @ model - t)) <= sol.fun + 1e-8
    tables = {"baseline": a, "blend": blend * area, "minimax": model * area}
    rows = {"fraction": fraction, "bound_m3": sol.fun * span * area}
    for mode in ("raw", "serialized"):
        rows[mode] = {}
        for key, y in tables.items():
            args = (z, y) if mode == "raw" else serialized(z, y)
            rows[mode][key] = performance(bed, cell, *args)
    return rows


def run():
    out = {p.stem: fit(bed, dx) for p, bed, dx in datasets()}
    comparison = {}
    for mode in ("raw", "serialized"):
        comparison[mode] = {}
        for k in ["baseline", "blend", "minimax"]:
            vals = [r[mode][k] for r in out.values()]
            losses = {
                j: [
                    name
                    for name, r in out.items()
                    if r[mode][k][j] > r[mode]["baseline"][j] + 1e-10
                ]
                for j in ("typical", "worst", "surface_max", "exchanged")
            }
            comparison[mode][k] = {
                "typical": float(np.median([r["typical"] for r in vals])),
                "typical_swing": float(np.median([r["exchanged"] for r in vals])),
                "worst": max(r["worst"] for r in vals),
                "losses": losses,
            }
    return {"summary": comparison, "sites": out}


if __name__ == "__main__":
    print(json.dumps(run(), indent=1, allow_nan=False))
