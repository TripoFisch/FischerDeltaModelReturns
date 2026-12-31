"""A conservative streamfunction on the barycentrically divided source mesh."""

from types import SimpleNamespace

import clarabel
import numpy as np
from acquire import ensure
from bounds import shape
from dual import flux
from scipy import sparse


def allowed(rate, area):
    bound = 0.10 * area + 0.10 * abs(rate)
    lower = np.where(rate > 0.10 * area, np.maximum(-bound, -rate), -bound)
    upper = np.where(rate < -0.10 * area, np.minimum(bound, -rate), bound)
    return lower, upper


def limits(t, h, tr, raw):
    node = h[t.node]
    mid = 0.5 * (node + node[t.next])
    centroid = h[t.p].mean(1)[t.cell]
    median_area = 0.5 * (mid + centroid) * np.linalg.norm(t.median, axis=1)
    diagonal_area = 0.5 * (node + centroid) * np.linalg.norm(t.points - t.centre, axis=1)
    ml, mh = allowed(raw.median, median_area)
    jl, jh = allowed(raw.j, diagonal_area)
    i = tr.i
    lo, hi = tr.lo - raw.r[i], tr.hi - raw.r[i]
    bad = (lo > 1e-8) | (hi < -1e-8)
    turn = np.full(len(t.node), -1, int)
    # The two outgoing half edges on one primal edge share its midpoint.
    turn[i] = t.prev[t.next_star[i]]
    ensure(np.array_equal(turn[turn[i]], i), "midpoint assignment")
    return SimpleNamespace(
        ma=median_area,
        ja=diagonal_area,
        ml=ml,
        mh=mh,
        jl=jl,
        jh=jh,
        lo=lo,
        hi=hi,
        bad=bad,
        other=turn,
    )


def potential(t):
    return SimpleNamespace(v=np.zeros(len(t.degree)), m=np.zeros(len(t.node)), g=np.zeros(len(t.p)))


def midpoint(t, tr, b):
    i = tr.i
    neighbor = b.other[i]
    low = np.zeros(len(t.node))
    high = np.zeros_like(low)
    low[i] = np.maximum(b.lo, -b.mh[i])
    high[i] = np.minimum(b.hi, -b.ml[i])
    lo = np.maximum(low[i], low[neighbor])
    hi = np.minimum(high[i], high[neighbor])
    p = potential(t)
    p.m[i] = np.where(lo <= hi, np.clip(0.0, lo, hi), 0.0)
    ensure(np.max(abs(p.m[i] - p.m[neighbor])) < 1e-8, "unpaired circulation")
    return p, {"method": "midpoint", "inconsistent_pairs": int(np.sum(lo > hi) // 2)}


def basis(t, tr, b, retained, centres):
    i = tr.i
    # Allow a local response at both endpoints of a violated pair, excluding
    # every retained and external vertex. Include every incident midpoint.
    bad = i[b.bad]
    active = np.zeros(len(t.degree), bool)
    active[t.node[bad]] = True
    active[t.node[t.next[bad]]] = True
    active[~t.cyclic] = False
    active[retained] = False
    free = np.flatnonzero(active)
    adjacent = active[t.node[i]] | active[t.node[t.next[i]]] | b.bad
    candidates = i[adjacent]
    mid = np.unique(np.minimum(candidates, b.other[candidates]))
    affected = np.unique(t.cell[np.r_[mid, b.other[mid]]])
    central = affected if centres else np.array([], int)
    support = (3 * affected[:, None] + np.arange(3)).ravel()
    vertices = np.full(len(t.degree), -1, int)
    vertices[free] = np.arange(len(free))
    midpoints = np.full(len(t.node), -1, int)
    midpoints[mid] = len(free) + np.arange(len(mid))
    midpoints[b.other[mid]] = midpoints[mid]
    centres_idx = np.full(len(t.p), -1, int)
    centres_idx[central] = len(free) + len(mid) + np.arange(len(central))
    n = len(free) + len(mid) + len(central)

    def op(a, d, area):
        ka = a >= 0
        kd = d >= 0
        ids = np.r_[np.flatnonzero(ka), np.flatnonzero(kd)]
        cols = np.r_[a[ka], d[kd]]
        terms = np.r_[1 / area[ka], -1 / area[kd]]
        return sparse.csr_matrix((terms, (ids, cols)), shape=(len(area), n))

    R = op(midpoints[candidates], vertices[t.node[candidates]], tr.area[adjacent])
    M = op(centres_idx[t.cell[support]], midpoints[support], b.ma[support])
    J = op(vertices[t.node[support]], centres_idx[t.cell[support]], b.ja[support])
    model = sparse.vstack([R, M, J], format="csc")
    low = np.r_[
        b.lo[adjacent] / tr.area[adjacent],
        b.ml[support] / b.ma[support],
        b.jl[support] / b.ja[support],
    ]
    high = np.r_[
        b.hi[adjacent] / tr.area[adjacent],
        b.mh[support] / b.ma[support],
        b.jh[support] / b.ja[support],
    ]
    maximum = abs(model).max(axis=0).toarray().ravel()
    ensure(n > 0 and np.min(maximum) > 0 and np.all(low <= high), "invalid circulation support")
    return SimpleNamespace(
        n=n,
        free=free,
        mid=mid,
        central=central,
        matrix=(model @ sparse.diags(1 / maximum)).tocsc(),
        scale=1 / maximum,
        nr=len(candidates),
        lo=low,
        hi=high,
    )


def optimize(t, b, model, relax):
    # Normalize constraints to m/s. One nonnegative slack per half-edge
    # measures excess speed still requiring a conservative paired limit.
    n = model.n
    A = model.matrix
    if relax:
        m = model.nr
        slack = sparse.vstack([-sparse.eye(m), sparse.csc_matrix((A.shape[0] - m, m))])
        upper = sparse.hstack([A, slack])
        lower = sparse.hstack([-A, slack])
        positive = sparse.hstack([sparse.csc_matrix((m, n)), -sparse.eye(m)])
        rows = sparse.vstack([upper, lower, positive], format="csc")
        rhs = np.r_[model.hi, -model.lo, np.zeros(m)]
        weights = np.r_[np.full(n, 1e-8), np.ones(m)]
    else:
        rows = sparse.vstack([A, -A], format="csc")
        rhs = np.r_[model.hi, -model.lo]
        weights = np.ones(n)
    settings = clarabel.DefaultSettings()
    settings.verbose = False
    settings.max_threads = 1
    settings.max_iter = 140
    settings.tol_feas = 1e-11
    settings.tol_gap_abs = 1e-11
    settings.tol_gap_rel = 1e-11
    program = clarabel.DefaultSolver(
        sparse.diags(weights, format="csc"),
        np.zeros(len(weights)),
        rows,
        rhs,
        [clarabel.NonnegativeConeT(len(rhs))],
        settings,
    )
    answer = program.solve()
    state = str(answer.status)
    if state not in ("Solved", "AlmostSolved"):
        return None, state
    x = np.asarray(answer.x)
    if np.max(rows @ x - rhs) > 1e-8:
        return None, "unverified_inequality"
    change = x[:n] * model.scale
    p = potential(t)
    p.v[model.free] = change[: len(model.free)]
    p.m[model.mid] = change[len(model.free) : len(model.free) + len(model.mid)]
    p.m[b.other[model.mid]] = p.m[model.mid]
    p.g[model.central] = change[len(model.free) + len(model.mid) :]
    return p, state


def coupled(t, tr, b, retained, centres):
    p = basis(t, tr, b, retained, centres)
    x, strict = optimize(t, b, p, False)
    relaxed = None
    if x is None:
        x, relaxed = optimize(t, b, p, True)
    return x, {
        "strict": strict,
        "relaxed": relaxed,
        "degrees": p.n,
        "traces": p.nr,
        "vertices": len(p.free),
        "midpoints": len(p.mid),
        "centres": len(p.central),
    }


def repair(env, q, tr, b, p):
    t = env.t
    V, G = p.v[t.node], p.g[t.cell]
    i = tr.i
    dm = G - p.m
    dj = V - G
    ensure(
        np.max(abs(p.v[env.data.mesh.raw_nodes])) < 1e-9
        and np.max(abs(p.v[~t.cyclic]), initial=0) < 1e-9
        and np.max(abs(p.m[~t.shared]), initial=0) < 1e-9,
        "boundary potential",
    )
    ensure(
        np.max(np.maximum((dm - b.mh) / b.ma, (b.ml - dm) / b.ma)) < 1e-8
        and np.max(np.maximum((dj - b.jh) / b.ja, (b.jl - dj) / b.ja)) < 1e-8,
        "internal limits",
    )
    moved = SimpleNamespace(
        r=q.r + p.m - V,
        left=q.left + V - p.m[t.prev],
        median=q.median + dm,
        j=q.j + dj,
        target=q.target,
    )
    balance = max(
        abs(moved.r + moved.median + moved.j - 0.5 * q.target).max(),
        abs(moved.left - moved.median[t.prev] - moved.j - 0.5 * q.target).max(),
    )
    integral = float(np.max(abs(flux(env.operator, moved) - flux(env.operator, q))))
    ensure(balance < 1e-6 and integral < 1e-6, "nonconservative potential")
    fixed, _ = shape(t, moved, tr, "limiter")
    over = abs(fixed.r[i] - moved.r[i])
    mismatch = np.bincount(t.node, fixed.target - q.target)
    budget = float(abs(mismatch).max())
    ensure(budget < 1e-6, "vertex budget")
    ensure(np.all((fixed.r[i] >= tr.lo - 1e-7) & (fixed.r[i] <= tr.hi + 1e-7)), "unbounded trace")
    # The separate post-limit diagonal may exceed the pure circulation's
    # speed condition. Report it explicitly, with the baseline for context.
    diagonal = fixed.j - q.j
    bad = (diagonal > b.jh + 1e-7) | (diagonal < b.jl - 1e-7)
    return fixed, {
        "subtriangle_m3_s": float(balance),
        "integral_m3_s": integral,
        "budget_m3_s": budget,
        "primal_fallback": int(np.sum(over > 1e-6)),
        "sum_speed_excess": float(np.sum((over / tr.area) ** 2)),
        "active_fine": int(
            np.sum(tr.agreed & (fixed.r[i] * tr.mean < 0) & (abs(fixed.r[i]) > 0.10 * tr.area))
        ),
        "max_median_increment_m_s": float(np.max(abs(dm) / b.ma)),
        "max_diagonal_increment_m_s": float(np.max(abs(diagonal) / b.ja)),
        "diagonal_post_limit": int(bad.sum()),
        "sector_change_m3_s": float(np.max(abs(fixed.target - q.target))),
    }
