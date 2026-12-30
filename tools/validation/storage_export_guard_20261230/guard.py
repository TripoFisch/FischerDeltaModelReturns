"""Fit on physical export knots, independently check all volume extrema."""

import json

import numpy as np
from minimax import matrix
from scipy.optimize import linprog
from survey import ACRE, curve, datasets, exact, methods, performance, serialized


def extremes(bed, cell, z, a):
    knots = np.unique(np.r_[bed, z])
    left = knots[:-1]
    right = knots[1:]
    fixed = exact(bed, cell, (left + right) * 0.5)[0]
    adj = np.interp(knots, z, a)
    cross = (adj[:-1] < fixed) & (adj[1:] > fixed)
    root = (
        left[cross]
        + (right - left)[cross] * (fixed - adj[:-1])[cross] / np.diff(adj)[cross]
    )
    h = np.r_[knots, root]
    return float(np.max(abs(exact(bed, cell, h)[1] - curve(z, a, h)[1])))


def proposal(bed, cell, z, a, with_slope):
    area = len(bed) * cell
    span = np.ptp(z)
    h = np.unique(np.r_[bed, z])
    rank = np.searchsorted(bed, h, side="left") / len(bed)
    upper = np.searchsorted(bed, h, side="right") / len(bed)
    initial = np.interp(h, z, a / area)
    limit = max(max(initial - rank), max(upper - initial))
    eye = np.eye(len(z))
    mat = np.stack([np.interp(h, z, col) for col in eye], axis=1)
    # A half-quantum inset applies only to the interior knots being changed.
    margin = mat[:, 1:-1].sum(axis=1) * 0.000501 * ACRE / area
    M = matrix(z, h) / span
    target = exact(bed, cell, h)[1] / (area * span)
    if with_slope:
        for n in (16, 64, 128):
            grid = np.linspace(z[0], z[-1], n + 1)
            # Put dimensionless level and derivative errors on a shared scale.
            M = np.vstack([M, np.diff(matrix(z, grid), axis=0) * n / (span * 8)])
            target = np.r_[
                target, np.diff(exact(bed, cell, grid)[1]) * n / (area * span * 8)
            ]
    S = np.c_[mat, np.zeros(len(h))]
    lhs = np.r_[
        np.c_[M, -np.ones(len(M))],
        np.c_[-M, -np.ones(len(M))],
        S,
        -S,
        np.c_[-np.diff(eye, axis=0), np.zeros(len(z) - 1)],
    ]
    rhs = np.r_[
        target,
        -target,
        rank + limit - margin,
        limit - upper - margin,
        np.zeros(len(z) - 1),
    ]
    result = linprog(
        np.r_[np.zeros(len(z)), 1.0],
        A_ub=lhs,
        b_ub=rhs,
        bounds=[(a[0] / area, a[0] / area)]
        + [(a[0] / area, a[-1] / area)] * (len(z) - 2)
        + [(a[-1] / area, a[-1] / area), (0.0, None)],
        method="highs",
        options={
            "primal_feasibility_tolerance": 1e-9,
            "dual_feasibility_tolerance": 1e-9,
        },
    )
    if not result.success:
        return None
    return np.maximum.accumulate(result.x[:-1] * area)


def trial(bed, dx):
    _, z0, a0 = next(methods(bed, dx))
    z, a = serialized(z0, a0)

    def assess(x, y):
        r = performance(bed, dx**2, x, y)
        r["exact_peak_m3"] = extremes(bed, dx**2, x, y)
        return r

    base = assess(z, a)
    out = {"baseline": base, "unrounded_baseline": assess(z0, a0)}
    for k in ("volume", "slope"):
        y = proposal(bed, dx**2, z, a, k == "slope")
        if y is None:
            out[k] = {"fallback": ["infeasible"], "guarded": base}
            continue
        j, b = serialized(z, y)
        assert np.array_equal(j, z)
        r = assess(j, b)
        losses = [
            name
            for name in (
                "surface_max",
                "exact_peak_m3",
                "exchanged",
                "typical",
                "worst",
            )
            if r[name] > base[name] + 1.0e-10
        ]
        out[k] = {
            "before_area_rounding": assess(z, y),
            "exported": r,
            "fallback": losses,
            "guarded": base if losses else r,
        }
    return out


if __name__ == "__main__":
    print(
        json.dumps(
            {p.stem: trial(bed, dx) for p, bed, dx in datasets()},
            indent=1,
            allow_nan=False,
        )
    )
