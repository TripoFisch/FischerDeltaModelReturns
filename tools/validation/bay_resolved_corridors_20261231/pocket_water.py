"""Do nominal crossings form circulation or a change in stored water?"""

from types import SimpleNamespace

import numpy as np
import shapely
from audit import save, stat
from bounds import shape, traces
from check_bounds import projected
from corridor_flux import BAYS, edge_product, setup, simpson
from dual import flux, integrator, recover
from pocket_geometry import arguments, classes, geography, partition
from scipy import sparse
from support_grid import bary, normalize
from transit import quadrature


def overlap(env, part):
    # Two distinct integration operators on the exact omitted polygons.
    # Tidal storage lives at fine vertices, divergence on vertex sectors.
    t = env.t
    ix = np.flatnonzero(part.use)
    polys = part.shapes
    raw = shapely.STRtree(shapely.polygons(t.points.reshape(-1, 3, 2)))
    subset, elem = raw.query(polys[ix], predicate="intersects")
    owner = ix[subset]
    portions = shapely.intersection(polys[owner], raw.geometries[elem])
    area = shapely.area(portions)
    keep = area > 1e-10
    centroid = shapely.get_coordinates(shapely.centroid(portions[keep]))
    node = t.p[elem[keep]]
    weights = normalize(bary(centroid, env.data.fine.xy[node]))
    level = sparse.csr_matrix(
        ((weights * area[keep, None]).ravel(), (np.repeat(owner[keep], 3), node.ravel())),
        shape=(len(polys), len(t.degree)),
    )
    i = (3 * elem[keep, None] + np.arange(3)).ravel()
    match = np.repeat(owner[keep], 3)
    v = np.stack((t.points[i], t.mid[i], t.centre[i], t.mid[t.prev[i]]), axis=1)
    sub = shapely.area(shapely.intersection(polys[match], shapely.polygons(v)))
    sectors = sparse.csr_matrix((sub, (match, i)), shape=(len(polys), len(t.sector)))
    err1 = abs(level @ np.ones(len(t.degree)) - part.area)
    err2 = abs(sectors @ np.ones(len(t.sector)) - part.area)
    return SimpleNamespace(storage=level, divergence=sectors, err=np.maximum(err1, err2))


def links(env, part):
    s = env.s
    x = part.line
    use = x.active & part.use[x.owner]
    rows = x.ix[use]
    original = s.edge[rows]
    face = SimpleNamespace(
        a=s.a[rows],
        b=s.b[rows],
        nodes=s.nodes[rows],
        cell=s.cell[rows],
        edge=np.arange(len(rows)),
        L=s.L[rows],
    )
    normal = x.normal[use]
    owner = x.owner[use]
    o = SimpleNamespace(L=face.L, n=normal)
    op = integrator(face, env.t, o)
    join = sparse.csr_matrix(
        (np.ones(len(rows)), (owner, np.arange(len(rows)))), shape=(len(part.area), len(rows))
    )
    return SimpleNamespace(
        s=face, owner=owner, join=join, op=op, n=normal, rows=rows, edge=original
    )


def records(env, part, integrals, link):
    t = env.t
    signed = {}
    gross = {}
    checks = []
    for original in quadrature(env.cases):
        p = projected(original, env.c, env.z)
        h = env.data.fine.bed + p.z
        tr = traces(t, h, p.velocity)
        variants = {}
        for key, land in (("bounded", None), ("closed", env.shore.bank)):
            q, _ = shape(t, recover(t, h, p.velocity, "linear", land), tr, "limiter")
            variants[key] = flux(link.op, q)
            if key == "closed":
                divergence = integrals.divergence @ (q.target / t.sector)
                # Positive bank flux goes from the retained grid into the
                # omitted polygon. Its outward flux is therefore negative.
                checks.append(abs(divergence + link.join @ variants[key]))
        variants["issued"] = edge_product(
            env.published_bed + p.level,
            p.released,
            env.o.nodes[link.edge],
            link.n,
            env.segments.a[link.rows],
            env.segments.b[link.rows],
            link.s.L,
        )
        for key, values in variants.items():
            signed.setdefault(key, []).append(link.join @ values)
            gross.setdefault(key, []).append(link.join @ abs(values))
    surface = np.stack([integrals.storage @ r.z for r in env.cases])
    tide = np.diff(surface, axis=0) / 3600
    return SimpleNamespace(
        tide=tide,
        verification=np.max(checks, axis=0),
        net={k: np.stack(v) for k, v in signed.items()},
        gross={k: np.stack(v) for k, v in gross.items()},
    )


def rates(r, selected):
    h = r.tide[:, selected]
    result = {}
    for key in r.net:
        signed = r.net[key][:, selected]
        gross = simpson(r.gross[key][:, selected])
        raw = simpson(abs(signed))
        actual = simpson(signed)
        delta = actual - h
        before = np.sum(actual**2, axis=0)
        after = np.sum(delta**2, axis=0)
        result[key] = {
            "gross_m3_s": float(gross.sum(1).mean()),
            "net_all_m3_s": float(actual.sum(1).mean()),
            "absolute_per_pocket_m3_s": float(raw.sum(1).mean()),
            "spatial_cancellation_percent": float(100 * (1 - raw.sum() / gross.sum()))
            if gross.sum() > 1e-8
            else None,
            "net_interval_gross_m3_s": float(abs(actual).sum(1).mean()),
            "discrepancy_m3_s": float(abs(delta).sum(1).mean()),
            "pocket_net_rms_m3_s": float(np.sqrt(np.mean(actual**2))),
            "pocket_residual_rms_m3_s": float(np.sqrt(np.mean(delta**2))),
            "improved": int(np.sum(after < before)),
            "worse": int(np.sum(after > before)),
        }
    return {"mean_gross_fill_m3_s": float(abs(h).sum(1).mean()), "methods": result}


def report(env, part, loc):
    matrix = overlap(env, part)
    link = links(env, part)
    r = records(env, part, matrix, link)
    area_tol = np.maximum(1e-6, 1e-8 * part.area)
    checked = part.use & (r.verification < 1e-6) & (matrix.err <= area_tol)
    success = {}
    for key, mask in classes(part, loc).items():
        areas = {}
        for region in ["all", *BAYS]:
            use = mask & checked
            if region != "all":
                use = use & (part.regions == BAYS.index(region) + 1)
            if not np.any(use):
                continue
            areas[region] = dict(
                n=int(use.sum()), km2=float(part.area[use].sum() / 1e6), **rates(r, use)
            )
        success[key] = areas
    outside = part.use & ~checked
    return {
        "eligible": int(part.use.sum()),
        "verified": int(checked.sum()),
        "failed": np.flatnonzero(outside).tolist(),
        "max_area_error_m2": float(matrix.err[part.use].max()),
        "max_integral_error_m3_s": float(r.verification.max()),
        "discharge_error_m3_s": stat(r.verification[part.use]),
        "passed_segments": int(checked[link.owner].sum()),
        "results": success,
    }


if __name__ == "__main__":
    a = arguments()
    env = setup(a)
    part = partition(env)
    loc = geography(part, a.region)
    save(a.out, report(env, part, loc))
