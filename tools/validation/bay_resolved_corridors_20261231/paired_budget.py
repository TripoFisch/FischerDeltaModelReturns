"""Paired local pressure-volume changes, with both grids' open contacts fixed."""

from types import SimpleNamespace

import clarabel
import numpy as np
from acquire import ensure
from dual import flux, split
from local_lift import allowed
from scipy import sparse


def antisymmetric(env):
    """Integrated change for an opposite pair of half-sector budget changes."""
    t = env.t
    piece = split(env.s, t)
    j = piece.sector
    normal = env.o.n[piece.edge] * (piece.length / t.sector[j])[:, None]
    weight = np.einsum("ij,ij->i", piece.point - t.points[j], normal)
    coeff = np.where(piece.positive, weight, -weight)
    return sparse.csr_matrix((coeff, (piece.edge, j)), shape=env.operator.j.shape)


def maxabs(x):
    return float(np.max(abs(x), initial=0.0))


def sparse_rows(x):
    q = x.tocsr()
    q.eliminate_zeros()
    return np.flatnonzero(np.diff(q.indptr))


def span(env, tr, b, raw, area, ref):
    t = env.t
    active = np.zeros(len(t.degree), bool)
    active[tr.node[b.bad]] = True
    use = active[tr.node]
    i = tr.i[use]
    ensure(len(i) > 0, "unnecessary optimization on unmodified field")
    j = t.next_star[i]
    sectors = np.unique(np.r_[i, j])
    ids = np.arange(len(i))
    right = sparse.csr_matrix(
        (np.ones(len(i)), (np.searchsorted(sectors, i), ids)), shape=(len(sectors), len(i))
    )
    left = sparse.csr_matrix(
        (-np.ones(len(i)), (np.searchsorted(sectors, j), ids)), shape=right.shape
    )
    net = right + left
    diag = (left - right) * 0.5
    op = env.operator
    R, L, J, T = [v[:, sectors] for v in (op.r, op.left, op.j, op.target)]
    res = R @ right + L @ left + J @ diag + T @ net
    extra = J + env.anti[:, sectors]
    edges = np.union1d(sparse_rows(res), sparse_rows(extra))
    F = res[edges]
    X = extra[edges]
    coast = env.o.degree[edges] == 1
    H = env.o.B[:, edges]
    wet = sparse_rows(H)
    lo, hi = b.lo[use], b.hi[use]
    base = np.clip(0.0, lo, hi)
    initial = flux(op, raw)
    current = initial[edges]
    bounded = current + F @ base
    A = area[edges]
    ensure(np.min(A) > 0, "unsupported retained face")
    # Never enlarge a deviation from the direct source that the original
    # bounded transport already kept small. Never introduce a sign conflict.
    direct = ref[edges]
    lower, upper = allowed(direct, A)
    al = np.minimum(lower + direct, bounded) - current
    ah = np.maximum(upper + direct, bounded) - current
    return SimpleNamespace(
        i=i,
        j=j,
        use=use,
        sectors=sectors,
        edges=edges,
        wet=wet,
        coast=coast,
        initial=initial,
        current=current,
        F=F,
        X=X,
        H=H[wet],
        net=net,
        diag=diag,
        lo=lo,
        hi=hi,
        base=base,
        al=al,
        ah=ah,
        bounded=bounded,
        jl=b.jl[sectors],
        jh=b.jh[sectors],
        ja=b.ja[sectors],
        sa=t.sector[sectors],
        outer_area=A,
        inner_area=tr.area[use],
        wet_area=env.area[wet],
    )


def variables(q, split_sector):
    count = len(q.i)
    m = len(q.sectors)
    R = sparse.eye(count, format="csr")
    J = q.diag
    F = q.F
    T = q.net
    Z = sparse.csr_matrix(T.shape)
    scale = q.inner_area
    if split_sector:
        I = sparse.eye(m)
        R = sparse.hstack([R, sparse.csr_matrix((count, m))], format="csr")
        J = sparse.hstack([q.diag, I], format="csr")
        F = sparse.hstack([q.F, q.X], format="csr")
        T = sparse.hstack([q.net, sparse.csr_matrix((m, m))], format="csr")
        Z = sparse.hstack([Z, I], format="csr")
        scale = np.r_[scale, q.ja]
    return SimpleNamespace(R=R, J=J, F=F, T=T, Z=Z, B=q.H @ F, scale=scale)


def normalized(a, b):
    return sparse.diags(1 / b) @ a


def solve(q, b, kind, relax):
    jl, jh = q.jl, q.jh
    if relax:
        fallback = q.diag @ q.base
        jl = np.minimum(jl, fallback)
        jh = np.maximum(jh, fallback)
    # Variables are speed increments. The equalities are scaled by their
    # row-sums, so an exact condition never competes with the energy norm.
    transform = sparse.diags(b.scale)
    n = len(b.scale)
    guard = (
        sparse.vstack(
            [normalized(b.R, q.inner_area), normalized(b.J, q.ja), normalized(b.F, q.outer_area)],
            format="csr",
        )
        @ transform
    )
    low = np.r_[q.lo / q.inner_area, jl / q.ja, q.al / q.outer_area]
    high = np.r_[q.hi / q.inner_area, jh / q.ja, q.ah / q.outer_area]
    if kind == "edge":
        mat = b.F
        rhs = np.zeros(mat.shape[0])
    elif kind == "cell":
        mat = b.B
        rhs = np.zeros(mat.shape[0])
    else:
        mat = b.F[q.coast]
        rhs = mat[:, : len(q.i)] @ q.base
    eq = (mat @ transform).tocsr()
    rows = np.asarray(abs(eq).sum(axis=1)).ravel()
    keep = rows > 1e-8
    ensure(maxabs(rhs[~keep]) < 1e-7, "inactive constraint")
    equal = normalized(eq[keep], rows[keep])
    A = sparse.vstack([equal, guard, -guard], format="csc")
    limits = np.r_[rhs[keep] / rows[keep], high, -low]
    if kind == "sector":
        objective = normalized(b.T, np.sqrt(q.sa)) @ transform
    else:
        objective = normalized(b.B, np.sqrt(q.wet_area)) @ transform
    # The regularizer is one millionth of the representative local
    # squared divergence response to a one m/s face increment.
    unit = float(np.median(q.inner_area**2) / np.median(q.sa))
    norm = objective.T @ objective / unit + 1.0e-6 * sparse.eye(n)
    if kind == "diagonal":
        sub = normalized(2 * b.Z, np.sqrt(q.sa)) @ transform
        norm += 1.0e-3 * (sub.T @ sub) / unit
    if kind in ("edge", "cell"):
        norm = sparse.eye(n)
    cones = [clarabel.ZeroConeT(equal.shape[0]), clarabel.NonnegativeConeT(2 * len(high))]
    options = clarabel.DefaultSettings()
    options.max_threads = 1
    options.verbose = False
    options.tol_feas = 1.0e-12
    options.tol_gap_abs = 1.0e-11
    options.tol_gap_rel = 1.0e-11
    options.max_iter = 140
    answer = clarabel.DefaultSolver(
        sparse.triu(norm, format="csc"), np.zeros(n), A, limits, cones, options
    ).solve()
    status = str(answer.status)
    if status not in ("Solved", "AlmostSolved"):
        return status, None
    v = np.asarray(answer.x)
    d = v * b.scale
    excess = maxabs(np.maximum(guard @ v - high, np.maximum(low - guard @ v, 0)))
    if excess > 1e-9 or maxabs(mat @ d - rhs) > 1e-6:
        return "failed_identity", None
    return status, d


def actual(env, r, tr, q, b, d):
    t = env.t
    v = q.sectors
    # Reconstruct every affected flux independently of the local map.
    e = np.zeros(len(t.sector))
    e[v] = b.Z @ d
    right = r.r.copy()
    left = r.left.copy()
    right[q.i] += b.R @ d
    left[q.j] -= b.R @ d
    net = (right - r.r) + (left - r.left)
    diag = r.j + 0.5 * net - (right - r.r) + e
    field = SimpleNamespace(r=right, left=left, target=r.target + net, j=diag)
    result = flux(env.operator, field) + env.anti @ e
    predicted = q.initial.copy()
    predicted[q.edges] += b.F @ d
    trace = right[tr.i]
    errors = {
        "operator_m3_s": maxabs(predicted - result),
        "vertex_m3_s": maxabs(np.bincount(t.node, net)),
        "positive_m3_s": maxabs(right + r.median + diag - 0.5 * field.target - e),
        "negative_m3_s": maxabs(left - r.median[t.prev] - diag - 0.5 * field.target + e),
        "halfedge_m3_s": maxabs(np.clip(trace, tr.lo, tr.hi) - trace),
        "external_m3_s": maxabs(result[q.edges[q.coast]] - q.bounded[q.coast]),
    }
    ensure(max(errors.values()) < 1e-6, "invalid reconstructed quantity " + str(errors))
    dJ = (diag - r.j)[v]
    excess = abs(dJ - np.clip(dJ, q.jl, q.jh))
    opposed = tr.agreed & (trace * tr.mean < 0) & (abs(trace) > 0.10 * tr.area)
    detail = {
        "max_sector_m3_s": maxabs(net),
        "max_diagonal_m3_s": maxabs(e),
        "max_diagonal_excess_m_s": maxabs(excess / q.ja),
        "diagonal_excess": int(np.sum(excess > 1e-6)),
        "active": int(opposed.sum()),
        "sector_norm": float(np.sum(net[v] ** 2 / q.sa)),
        "sub_norm": float(np.sum(4 * e[v] ** 2 / q.sa)),
        "max_sub_rate_m_h": 3600 * maxabs((abs(net[v]) + 2 * abs(e[v])) / q.sa),
        "max_sector_rate_m_h": 3600 * maxabs(net[v] / q.sa),
    }
    return result, errors, detail
