"""Constrained common-discharge solve and independent checks of cut bottlenecks."""

from types import SimpleNamespace

import clarabel
import numpy as np
from operators import common, forcing
from receipts import require
from scipy import sparse
from scipy.sparse.csgraph import connected_components


class Rejected(ValueError):
    def __init__(self, status, certificate=None):
        super().__init__(status)
        self.certificate = certificate


def model(g, f, limbs):
    F0, k = common(g, f, "protected")
    b = forcing(g, f, F0)
    x, z = f.x, f.z
    peak = 1.01 * max(abs(f.speed).max(), abs(f.coast_speed).max())

    def absolute(vel, area):
        limit = area * peak
        return np.where(vel > 0.1, 0.0, -limit), np.where(vel < -0.1, 0.0, limit)

    lo, hi = absolute(f.speed, x.area)
    lo2, hi2 = absolute(f.coast_speed, z.area)
    lo[g.pair] = np.maximum(lo[g.pair], lo2)
    hi[g.pair] = np.minimum(hi[g.pair], hi2)
    if limbs:
        lo[g.pair] = np.where(z.q[:, 1] == 0, 0.0, lo[g.pair])
        hi[g.pair] = np.where(x.q[g.pair, 0] == 0, 0.0, hi[g.pair])
    prior = x.net.copy()
    prior[g.pair] = F0
    upper, lower = hi - prior, lo - prior
    require(np.all((upper >= lower) & np.isfinite(upper) & np.isfinite(lower)), "invalid bound")
    lower[k == 0] = 0.0
    upper[k == 0] = 0.0
    return SimpleNamespace(b=b, lo=lower, hi=upper, k=k, F0=F0)


def check_cut(g, m, cells):
    """Verify sums independently of solver status or dual accuracy."""
    chosen = np.zeros(g.count)
    chosen[cells] = 1
    e = g.B.T @ chosen
    lo = float(e @ np.where(e > 0, m.lo, m.hi))
    hi = float(e @ np.where(e > 0, m.hi, m.lo))
    target = float(m.b @ chosen)
    deficit = max(lo - target, target - hi)
    if deficit <= 1e-6:
        return None
    return {
        "cells": len(cells),
        "ids": sorted(map(int, cells[:8])),
        "edges": int(np.count_nonzero(e)),
        "required": target,
        "lo": lo,
        "hi": hi,
        "shortfall": deficit,
    }


def dual_cut(g, m, p):
    """Discover tight cuts, then verify the original signed equations directly."""
    best = None
    for orient in (-1, 1):
        order = np.argsort(orient * p)
        pos = np.r_[order.argsort(), g.count]
        owner = pos[g.owners]
        neighbor = pos[np.where(g.neighbors >= 0, g.neighbors, g.count)]
        left, right = np.minimum(owner, neighbor), np.maximum(owner, neighbor)
        for sign in (1, -1):
            change = np.where((owner < neighbor) == (sign == 1), m.hi, m.lo)
            transport = np.where(owner < neighbor, change, -change)
            capacity = np.cumsum(
                (
                    np.bincount(left, transport, minlength=g.count + 1)
                    - np.bincount(right, transport, minlength=g.count + 1)
                )[:-1]
            )
            margin = sign * (np.cumsum(m.b[order]) - capacity)
            if np.max(margin) > 1e-5:
                hit = check_cut(g, m, order[: np.argmax(margin) + 1])
                if hit and (not best or hit["shortfall"] > best["shortfall"]):
                    best = hit
    return best


def project(g, m, extra=None):
    fixed = m.lo == m.hi
    change = np.where(fixed, m.lo, 0.0)
    b = m.b - g.B @ change
    free = ~fixed
    U = g.B[:, free]
    n, group = connected_components(U @ U.T, directed=False)
    outlet = np.bincount(group[g.ocean.owner], weights=free[g.open], minlength=n)
    net = np.bincount(group, weights=b, minlength=n)
    deficit = np.where(outlet == 0, abs(net), 0.0)
    if deficit.max() > 1e-6:
        cert = check_cut(g, m, np.flatnonzero(group == np.argmax(deficit)))
        raise Rejected("closed component", cert)
    # Only components carrying boundary loads can lower the objective away from zero.
    seen = np.bincount(group, weights=abs(b), minlength=n) > 0
    if extra is not None:
        seen[group[g.bay.count :]] = True
    rows = seen[group]
    edges = free & rows[g.owners]
    scale = np.sqrt(m.k[edges])
    count = len(scale)
    A = (g.B[rows, :][:, edges] @ sparse.diags(scale)).tocsc()
    I = sparse.eye(count, format="csc")
    C = sparse.vstack((A, I, -I), format="csc")
    rhs = np.r_[b[rows], m.hi[edges] / scale, -m.lo[edges] / scale]
    cfg = clarabel.DefaultSettings()
    cfg.verbose = False
    cfg.max_threads = 1
    cfg.tol_gap_abs = cfg.tol_gap_rel = cfg.tol_feas = 1e-10
    cones = [clarabel.ZeroConeT(A.shape[0]), clarabel.NonnegativeConeT(2 * count)]
    if extra is not None:
        block, target, limits = extra(edges, scale, change)
        C = sparse.vstack((C, block), format="csc")
        rhs = np.r_[rhs, target]
        cones.extend(clarabel.SecondOrderConeT(n) for n in limits)
    answer = clarabel.DefaultSolver(I, np.zeros(count), C, rhs, cones, cfg).solve()
    status = str(answer.status)
    if status not in ("Solved", "AlmostSolved"):
        p = np.zeros(g.count)
        p[rows] = np.asarray(answer.z[: A.shape[0]])
        raise Rejected(status, dual_cut(g, m, p) if extra is None else None)
    change[edges] = np.asarray(answer.x) * scale
    # Remove machine roundoff only; validate the full system again afterwards.
    rounded = np.clip(change, m.lo, m.hi)
    if np.max(abs(change - rounded)) > 1e-6:
        raise Rejected("bound residual")
    if np.max(abs(g.B @ rounded - m.b)) > 1e-6:
        raise Rejected("cell residual")
    return rounded, status


def constrained(g, f, limbs):
    m = model(g, f, limbs)
    step, status = project(g, m)
    F = m.F0 + step[g.pair]
    F[abs(F) < 1e-8] = 0.0
    step[g.pair] = F - f.bay
    return F, step, status
