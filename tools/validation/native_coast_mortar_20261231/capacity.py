"""Minimum compulsory motion on protected paths and its storage interpretation."""

import numpy as np
from actual import geometry, route, snapshot, summary
from operators import divide, face_data, pressure
from receipts import parser, require, sources
from scipy import sparse
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve

from audit import save, stat, utc


def compact(g, k, rhs, d):
    sub = g.B[:, k > 0]
    n, group = connected_components(sub @ sub.T, directed=False)
    open_count = np.bincount(group[g.owners[g.open]], weights=k[g.open], minlength=n)
    need = np.bincount(group, weights=rhs, minlength=n)
    wall = np.r_[d.locked, False]
    available = d.fast & ~(wall[g.owners] | wall[g.neighbors])
    require(np.all(g.neighbors[available] >= 0), "not a protected internal path")
    p = np.flatnonzero(available)
    p = p[group[g.owners[p]] != group[g.neighbors[p]]]
    j = np.arange(len(p))
    A = sparse.csr_matrix(
        (
            np.r_[np.ones(len(p)), -np.ones(len(p))],
            (np.r_[group[g.owners[p]], group[g.neighbors[p]]], np.r_[j, j]),
        ),
        shape=(n, len(p)),
    )
    radius = abs(A) @ d.x[p]
    closed = open_count == 0
    isolated = closed & (abs(need) > 1e-6)
    require(np.all(radius[isolated] > 0), "no mobile path")
    select = closed & (radius > 0)
    kfast = d.x / d.bd
    reduced = A[select]
    x = np.zeros(g.n_edge)
    if select.any():
        S = (reduced.multiply(kfast[p]) @ reduced.T).tocsc()
        groups, label = connected_components(S, directed=False)
        exposure = abs(reduced @ np.asarray(reduced.sum(0)).ravel())
        grounded = np.bincount(label, weights=exposure, minlength=groups) > 0
        _, representatives = np.unique(label, return_index=True)
        fixed = np.zeros(len(label))
        fixed[representatives[~grounded]] = 1.0
        phi = spsolve(S + sparse.diags(fixed), need[select])
        require(np.isfinite(phi).all(), "singular mobile pressure")
        x[p] = kfast[p] * (reduced.T @ phi)
    require(np.max(abs((A @ x[p] - need)[closed]), initial=0) < 1e-6, "unmet aggregate")
    bound = float(np.max(divide(abs(need[isolated]), radius[isolated]), initial=0))
    return x, bound, group, isolated, need, kfast, available


def reservoir(g, geometries, i, d, group, isolated, need):
    # Storage-only counterfactual, with no assertion about observed uncertainty.
    area = np.concatenate([c.area for c in geometries])
    height = []
    change = []
    for c, m in zip((g.bay, g.coast), geometries, strict=True):
        level = c.state[i - 1 : i + 1, 2][:, c.mesh.tri]
        height.append((m.base + level[1]).mean(1))
        change.append(abs(level[1] - level[0]).max(1))
    peak = np.zeros(len(need))
    np.maximum.at(peak, group, np.concatenate(change))
    footprint = np.bincount(group, weights=area)
    volume = np.bincount(group, weights=area * np.concatenate(height))
    known = np.bincount(group, weights=~d.outside) == 0
    mask = isolated & known
    extra = need * 3600 / footprint
    after = volume + 3600 * need
    ratio = divide(abs(extra) * footprint, volume)
    return {
        "closed": int(isolated.sum()),
        "supported": int(mask.sum()),
        "unsupported": int((isolated & ~known).sum()),
        "outside_change": int(np.sum(mask & (abs(extra) > peak))),
        "max_m": float(np.max(abs(extra[mask]), initial=0)),
        "depth_fraction": float(np.max(ratio[mask], initial=0)),
        "negative": int(np.sum(mask & (after < 0))),
    }


def trial(g, d, i, geom):
    stats = {}

    def apply(g, k, rhs):
        x, bound, group, isolated, need, kfast, available = compact(g, k, rhs, d)
        neutral = pressure(g, k, rhs - g.B @ x)
        best = x + neutral
        released = k.copy()
        released[available] = kfast[available]
        ordinary = pressure(g, released, rhs)
        weight = kfast[d.fast]
        old = float(np.sum(divide(ordinary[d.fast] ** 2, weight)))
        new = float(np.sum(divide(best[d.fast] ** 2, weight)))
        peak = float(np.max(abs(divide(best[d.fast], d.x[d.fast])), initial=0))
        require(peak + 1e-8 >= bound and new <= old * (1 + 1e-7) + 1e-7, "invalid minimum")
        stats.update(reservoir(g, geom, i, d, group, isolated, need))
        stats.update(bound=bound, energy=new, other=old)
        return best

    r = route(g, d, "joint", operator=apply)
    require("error" not in r and r["closure"], "unclosed mobile solve")
    return r | {"at": utc(g.clock[i]), "mixed": d.mixed} | stats


def result(rows):
    out = summary(rows)
    out.update(
        {
            k + "_sum": sum(r[k] for r in rows)
            for k in ("closed", "supported", "unsupported", "outside_change", "negative")
        }
    )
    out.update({k + "_max": max(r[k] for r in rows) for k in ("max_m", "depth_fraction")})
    out["lower_m_s"] = stat([r["bound"] for r in rows])
    out["required_change_intervals"] = sum(r["bound"] > 1e-9 for r in rows)
    total = sum(r["other"] for r in rows)
    out["fast_cost_fraction"] = sum(r["energy"] for r in rows) / total if total else None
    return out


def run(g, limit=None):
    geo = [geometry(c) for c in (g.bay, g.coast)]
    rows = []
    prior = face_data(g, 0)
    for i in range(1, len(g.clock[:limit])):
        now = face_data(g, i)
        d = snapshot(g, prior, now, geo, i)
        row = trial(g, d, i, geo)
        rows.append(row)
        if i % 48 == 1:
            print(i, row["bound"], row["fast"], row["max_m"], flush=True)
        prior = now
    n = int(g.nsource[:limit].sum()) - 1
    result_set = {"all": result(rows), "native": result(rows[:n])}
    if len(rows) > n:
        result_set["continued"] = result(rows[n:])
    return result_set


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.output, {name: run(g, a.limit) for name, g in sources(a)})
