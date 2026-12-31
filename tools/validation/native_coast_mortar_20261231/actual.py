"""Interval volume and discharge feasibility on the fully represented shelf."""

from types import SimpleNamespace

import numpy as np
from operators import Stranded, divide, face_data, pressure
from receipts import parser, require, sources
from scipy.sparse.csgraph import connected_components

from audit import save, stat, utc


def geometry(c):
    tri = c.mesh.tri
    base = c.mesh.depth[tri]
    xy = c.xy[tri]
    a = xy[:, 1] - xy[:, 0]
    b = xy[:, 2] - xy[:, 0]
    area = 0.5 * abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])
    return SimpleNamespace(area=area, base=base)


def original(x, y, L):
    h = 0.5 * (x.h + y.h)
    u = 0.5 * (x.n + y.n)
    # Only fully wet edges can border a cell selected for closure. Mixed edges
    # belong to the held set and cancel from the difference equations.
    allwet = np.minimum(x.h, y.h).min(1) > 0
    cross = (h[:, 1] - h[:, 0]) * (u[:, 1] - u[:, 0]) / 12
    middle = L * (h.mean(1) * u.mean(1) + cross)
    volume = (x.net + 4 * middle + y.net) / 6
    return np.where(allwet, volume, 0.0), np.where(allwet, h.mean(1) * L, 0.0)


def snapshot(g, f, t, geometries, i):
    depths = []
    need = []
    for c, grid in zip((g.bay, g.coast), geometries, strict=True):
        h = c.state[i - 1 : i + 1, 2][:, c.mesh.tri] + grid.base
        depths.append(h)
        need.append((h[0] - h[1]).mean(1) * grid.area / 3600)
    wet = np.concatenate([d.min((0, 2)) > 0 for d in depths])
    shelf = (geometries[1].base.max(1) < 100) & (depths[1].max((0, 2)) < 100)
    outside = np.r_[~g.inside, shelf] & wet
    locked = np.r_[g.inside, np.zeros(g.coast.count, bool)] | ~wet
    q, x = original(f.x, t.x, f.L)
    landing, area = original(f.z, t.z, g.join.L)
    require(np.all(area > 0) and np.all(x[g.pair] > 0), "unsupported interface")
    bay = q[g.pair]
    # B uses the Bay face coefficient on its two rows; restore the original
    # receiver value when computing each cell's own signed divergence.
    before = g.B @ q + np.bincount(g.receive.owner, bay - landing, minlength=g.count)
    demand = np.concatenate(need)
    return SimpleNamespace(
        outside=outside,
        locked=locked,
        q=q,
        x=x,
        coast=landing,
        bay=bay,
        area=area,
        before=before,
        demand=demand,
        fast=f.fast & t.fast,
        bd=f.x.ds,
        cd=f.z.ds,
        shelf=shelf,
        mixed=int((~wet).sum()),
        original=divide(q, x),
        receiving=landing / area,
        nfast=int(np.count_nonzero(f.fast & t.fast)),
    )


def stranded(g, k, rhs):
    active = g.B[:, k > 0]
    n, index = connected_components(active @ active.T, directed=False)
    open_count = np.bincount(index[g.owners[g.open]], weights=k[g.open], minlength=n)
    imbalance = np.bincount(index, weights=rhs, minlength=n)
    denied = (open_count == 0) & (abs(imbalance) > 1e-6)
    groups = np.flatnonzero(denied)
    require(len(groups) > 0, "missing closed-component certificate")
    worst = groups[np.argmax(abs(imbalance[groups]))]
    cells = np.flatnonzero(index == worst)
    boundary = np.asarray(g.B[cells].sum(0))[0]
    require(np.max(abs(boundary * k)) == 0, "unverified cut")
    return {
        "components": len(groups),
        "stranded": int(np.count_nonzero(denied[index])),
        "deficit": float(abs(imbalance[groups]).sum()),
        "worst": float(rhs[cells].sum()),
        "worst_size": len(cells),
        "sample": list(map(int, cells[:10])),
        "coast": bool(np.any(cells >= g.bay.count)),
        "bay": bool(np.any(cells < g.bay.count)),
    }


def route(g, data, method, operator=pressure):
    d = data
    eligible = d.outside.copy()
    locked = d.locked.copy()
    reaction = d.q.copy()
    k = d.x / d.bd
    if method == "shelf":
        eligible[: g.bay.count] = False
        locked[: g.bay.count] = True
        k[g.pair] = 0.0
    else:
        rb = d.bd[g.pair] / d.x[g.pair]
        rc = d.cd / d.area
        k[g.pair] = 1 / (rb + rc)
        reaction[g.pair] = (d.bay * rb + d.coast * rc) / (rb + rc)
    locked = np.r_[locked, False]
    k[locked[g.owners] | locked[g.neighbors]] = 0.0
    if method != "mobile":
        k[d.fast] = 0.0
    goal = np.where(eligible, d.demand, d.before)
    rhs = goal - g.B @ reaction
    try:
        increment = operator(g, k, rhs)
    except Stranded:
        return {"error": stranded(g, k, rhs), "eligible": int(eligible.sum())}
    final = reaction + increment
    difference = final - d.q
    delta = divide(difference, d.x)
    receiver = final[g.pair] / d.area
    speed = divide(final, d.x)
    prior = max(abs(d.original).max(), abs(d.receiving).max())
    peak = max(abs(speed).max(), abs(receiver).max()) / prior
    reversals = ((abs(d.original) > 0.1) & (d.original * speed < 0)).sum() + (
        (abs(d.receiving) > 0.1) & (d.receiving * receiver < 0)
    ).sum()
    net = g.B @ final
    err = float(np.max(abs(net - goal)))
    ocean = float(difference[g.open].sum())
    budget = float(abs(ocean - (goal.sum() - d.q[g.open].sum())))
    dry = float(np.max(abs(difference[d.x <= 0]), initial=0.0))
    fast = float(np.max(abs(delta[d.fast]), initial=0.0))
    gate = float(np.max(abs(delta[locked[g.owners] | locked[g.neighbors]]), initial=0.0))
    changed = int(np.sum(abs(delta[d.fast]) > 1e-9))
    control = float(np.sqrt(np.mean((d.before[eligible] - d.demand[eligible]) ** 2)))
    return {
        "eligible": int(eligible.sum()),
        "cell": err,
        "control": control,
        "ocean": ocean,
        "budget": budget,
        "dry": dry,
        "fast": fast,
        "fast_changed": changed,
        "gate": gate,
        "peak": float(peak),
        "turns": int(reversals),
        "movement": float(max(abs(delta).max(), abs(receiver - d.receiving).max())),
        "rms": float(
            np.sqrt(
                (delta @ delta + np.sum((receiver - d.receiving) ** 2))
                / (len(delta) + len(receiver))
            )
        ),
        "closure": bool(max(err, budget, dry) <= 1e-6),
        "safe": bool(
            max(err, budget, dry) <= 1e-6
            and max(gate, fast) < 1e-9
            and peak <= 1.01
            and not reversals
        ),
    }


def summary(rows):
    no = [r for r in rows if r.get("error")]
    yes = [r for r in rows if "error" not in r]
    x = {
        "intervals": len(rows),
        "solved": len(yes),
        "rejected": len(no),
        "minimum_cells": min(r["eligible"] for r in rows),
        "max_mixed": max(r["mixed"] for r in rows),
        "mixed_intervals": sum(r["mixed"] > 0 for r in rows),
    }
    if no:
        worst = max(no, key=lambda r: abs(r["error"]["worst"]))
        x["cuts"] = {
            "worst": worst,
            "isolated_intervals": sum(r["error"]["worst_size"] == 1 for r in no),
            "max_stranded_cells": max(r["error"]["stranded"] for r in no),
            "absolute_defect_m3_s": stat([r["error"]["deficit"] for r in no]),
        }
    if yes:
        x.update(
            {
                k + "_max": max(r[k] for r in yes)
                for k in ("cell", "budget", "dry", "fast", "gate", "peak", "movement")
            }
        )
        x.update(
            {
                k + "_total": sum(r[k] for r in yes)
                for k in ("turns", "fast_changed", "closure", "safe")
            }
        )
        x.update(
            ocean_change_m3_s=stat([r["ocean"] for r in yes]),
            face_delta_m_s=stat([r["rms"] for r in yes]),
            initial_open_wallzero_residual_m3_s=stat([r["control"] for r in yes]),
        )
    return x


def run(g, limit=None):
    geometry_data = [geometry(c) for c in (g.bay, g.coast)]
    rows = {k: [] for k in ("shelf", "joint", "mobile")}
    prior = face_data(g, 0)
    for i in range(1, len(g.clock[:limit])):
        now = face_data(g, i)
        d = snapshot(g, prior, now, geometry_data, i)
        for k, items in rows.items():
            row = route(g, d, k)
            items.append(row | {"at": utc(g.clock[i]), "mixed": d.mixed})
        if i % 36 == 1:
            print(i, [r[-1].get("cell", "closed") for r in rows.values()], flush=True)
        prior = now
    n = int(g.nsource[:limit].sum()) - 1
    out = {}
    for k, items in rows.items():
        out[k] = {"all": summary(items), "native": summary(items[:n])}
        if len(items) > n:
            out[k]["continued"] = summary(items[n:])
    return out


if __name__ == "__main__":
    a = parser().parse_args()
    save(a.output, {name: run(g, a.limit) for name, g in sources(a)})
