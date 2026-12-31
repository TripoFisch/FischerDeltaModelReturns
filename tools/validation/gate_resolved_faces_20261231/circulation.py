"""Coupled projection of layer transfers on the affected vertex stars only."""

from types import SimpleNamespace

import clarabel
import numpy as np
from acquire import ensure
from scipy import sparse
from scipy.optimize import linprog


def response(t, op):
    # An outward half-edge change creates exactly its negative across the
    # shared primal face. Split each resulting sector divergence equally.
    i = np.flatnonzero(t.shared)
    k = t.next_star[i]
    table = (
        op.r[:, i]
        - op.left[:, k]
        - 0.5 * (op.j[:, i] + op.j[:, k])
        + op.target[:, i]
        - op.target[:, k]
    )
    table = table.tocsr()
    table.eliminate_zeros()
    return table


def support(t, x, table, bad, area, mode):
    # Every impacted star is admitted, including its half edges that do not
    # directly touch the impacted coarse edge. No cells outside these stars.
    col = table[bad].indices
    stars = np.unique(x.tr.node[col])
    if mode == "circulation":
        stars = stars[t.cyclic[stars]]
    i = np.flatnonzero(np.isin(x.tr.node, stars))
    if not len(i):
        return None
    section = x.tr.area[i]
    if mode == "circulation":
        group = np.searchsorted(stars, x.tr.node[i])
        scale = np.bincount(group, section) / np.bincount(group)
        F = sparse.csc_matrix(
            (scale[group], (np.arange(len(i)), group)), shape=(len(i), len(stars))
        )
    else:
        F = sparse.diags(section, format="csc")
    projection = (table[:, i] @ F).tocsr()
    peak = abs(projection).max(axis=1).toarray().ravel()
    e = np.flatnonzero(peak > 1e-9)
    ensure(np.min(area[e], initial=1) > 0, "empty master section")
    if not np.all(np.isin(bad, e)):
        return None
    return SimpleNamespace(
        i=i,
        e=e,
        stars=stars,
        n=F.shape[1],
        F=F,
        H=(sparse.diags(1 / section) @ F).tocsc(),
        T=(sparse.diags(1 / area[e]) @ projection[e]).tocsc(),
    )


def layers(A, count):
    return sparse.kron(sparse.eye(count, format="csc"), A, format="csc")


def requirements(base, ref, current, active, minimum=1e-8):
    # Keep every previously agreeing active direction. Opposed weak values
    # can stay put or improve. The conflict itself must reach the active sign.
    sign = np.sign(ref)
    protected = np.abs(ref) > 0.10
    needed = active & protected
    bound = abs(ref) if minimum is None else minimum
    low = np.where(needed, bound, np.minimum(0.0, sign * current))
    rows = np.flatnonzero(protected.ravel())
    s = sign.ravel()[rows]
    return -sparse.diags(s) @ base[rows], (sign * current - low).ravel()[rows]


def solve(A, q, E, r, P):
    # Quadratic cost is the area weighted squared speed adjustment per layer.
    A = sparse.csc_matrix(A)
    E = sparse.csc_matrix(E)
    settings = clarabel.DefaultSettings()
    settings.verbose = False
    settings.max_threads = 1
    settings.tol_gap_abs = 1e-12
    settings.tol_gap_rel = 1e-12
    settings.tol_feas = 1e-12
    settings.max_iter = 200
    B = sparse.vstack([E, A], format="csc")
    rhs = np.r_[r, q]
    cones = [clarabel.ZeroConeT(len(r)), clarabel.NonnegativeConeT(len(q))]
    solver = clarabel.DefaultSolver(
        sparse.triu(P, format="csc"), np.zeros(B.shape[1]), B, rhs, cones, settings
    )
    solution = solver.solve()
    outcome = str(solution.status)
    if outcome not in ("Solved", "AlmostSolved"):
        return None, outcome
    val = np.asarray(solution.x)
    err = max(abs(E @ val - r).max(initial=0.0), (A @ val - q).max(initial=0.0))
    if err > 1e-10:
        return None, "unverified " + outcome
    return val, outcome


def minimal_relaxation(A, b, E, d, H):
    # Bound the largest necessary depth-mean speed adjustment before choosing
    # the lowest-energy solution. Use an explicit epigraph for the maximum.
    z = sparse.csr_matrix((A.shape[0], 1))
    rows = sparse.vstack([A, H, -H], format="csc")
    extra = sparse.vstack([z, -np.ones((2 * H.shape[0], 1))], format="csc")
    bound = np.r_[b, np.zeros(2 * H.shape[0])]
    balance = sparse.hstack([E, sparse.csc_matrix((E.shape[0], 1))], format="csc")
    result = linprog(
        np.r_[np.zeros(A.shape[1]), 1.0],
        A_ub=sparse.hstack([rows, extra], format="csc"),
        b_ub=bound,
        A_eq=balance,
        b_eq=d,
        bounds=(None, None),
        method="highs-ds",
        options={"dual_feasibility_tolerance": 1e-9, "primal_feasibility_tolerance": 1e-9},
    )
    return max(0.0, float(result.fun)) if result.success else None


def local(t, x, table, bad, area, mode, q, bulk, full, direct, o, minimum=1e-8, maximize=False):
    p = support(t, x, table, bad, area, mode)
    if p is None:
        return None, {"status": "insufficient independent support"}
    count = len(x.sigma)
    i, e = p.i, p.e
    info = {"stars": len(p.stars), "traces": len(i), "faces": len(e), "degrees": p.n * count}
    H = layers(p.H, count)
    T = layers(p.T, count)
    mean = sparse.kron(x.sigma[None, :], sparse.eye(p.n, format="csc"), format="csc")
    s = x.tr.area[i]
    lo = ((x.lo[:, i] - q[:, i]) / s).ravel()
    hi = ((x.hi[:, i] - q[:, i]) / s).ravel()
    inequalities = [H, -H]
    bounds = [hi, -lo]
    ref = direct[:, e] / area[e]
    before = full[:, e] / area[e]
    active = (
        np.broadcast_to(np.isin(e, bad), (count, len(e)))
        & (before * ref < 0)
        & (abs(before) > 0.10)
    )
    A, b = requirements(T, ref, before, active, minimum)
    inequalities.append(A)
    bounds.append(b)
    fixed = layers(p.T[o.gate[e]], count)
    equalities = [fixed]
    if mode == "free_mean":
        inequalities.extend([p.H @ mean, -p.H @ mean])
        bounds.extend([(x.tr.hi[i] - bulk[i]) / s, (bulk[i] - x.tr.lo[i]) / s])
        B, u = requirements(p.T @ mean, x.sigma @ ref, x.sigma @ before, np.zeros(len(e), bool))
        inequalities.append(B)
        bounds.append(u)
    else:
        equalities.append(mean)
    A = sparse.vstack(inequalities, format="csc")
    b = np.concatenate(bounds)
    E = sparse.vstack(equalities, format="csc")
    d = np.zeros(E.shape[0])
    if maximize:
        # Find the largest common signed lower bound on all affected layers.
        # All other signs, individual layer limits and bulk limits stay fixed.
        ensure(minimum == 0, "speed maximum must start at zero")
        extra = np.zeros(len(b))
        touched = active.ravel()[np.flatnonzero((abs(ref) > 0.10).ravel())]
        extra[2 * len(hi) : 2 * len(hi) + len(touched)] = touched
        ensure(touched.any(), "no specified objective")
        L = sparse.hstack([A, sparse.csc_matrix(extra[:, None])], format="csc")
        R = sparse.hstack([E, sparse.csc_matrix((E.shape[0], 1))], format="csc")
        optimum = linprog(
            np.r_[np.zeros(A.shape[1]), -1.0],
            A_ub=L,
            b_ub=b,
            A_eq=R,
            b_eq=d,
            bounds=(None, None),
            method="highs-ds",
            options={"dual_feasibility_tolerance": 1e-9, "primal_feasibility_tolerance": 1e-9},
        )
        if not optimum.success:
            return None, dict(info, status="unresolved supremum")
        info["largest_signed_lower_bound_m_s"] = float(-optimum.fun)
        val = optimum.x[:-1]
        ensure(
            max(
                abs(E @ val - d).max(initial=0.0),
                (A @ val + extra * optimum.x[-1] - b).max(initial=0.0),
            )
            < 1e-8,
            "linear limit mismatch",
        )
        change = np.asarray(p.F @ val.reshape(count, p.n).T).T
        modified = q.copy()
        modified[:, i] += change
        return modified, dict(info, status="attained bound")
    if mode == "free_mean":
        minimum = minimal_relaxation(A, b, E, d, p.H @ mean)
        info["required_mean_m_s"] = minimum
        if minimum is None:
            return None, dict(info, status="no adjustable mean solution")
        A = sparse.vstack([A, p.H @ mean, -p.H @ mean], format="csc")
        b = np.r_[b, np.full(2 * len(i), minimum + 1e-8)]
    area_weight = s / np.mean(s)
    P = H.T @ sparse.diags(np.repeat(x.sigma, len(i)) * np.tile(area_weight, count)) @ H
    val, status = solve(A, b, E, d, P)
    info["status"] = status
    if val is None:
        return None, info
    change = np.asarray(p.F @ val.reshape(count, p.n).T).T
    modified = q.copy()
    modified[:, i] += change
    info["max_increment_m_s"] = float(np.max(abs(change) / s))
    info["max_mean_increment_m_s"] = float(np.max(abs(x.sigma @ change) / s))
    info["max_mean_increment_m3_s"] = float(np.max(abs(x.sigma @ change)))
    return modified, info
