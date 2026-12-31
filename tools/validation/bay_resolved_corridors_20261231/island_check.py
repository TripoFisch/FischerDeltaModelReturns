"""Original-grid openings between different shoreline loops, without making new paths."""

import json
import tomllib
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely
from acquire import ensure
from audit import save
from bounds import shape, traces
from check_bounds import projected
from corridor_flux import setup
from dual import recover
from dual_links import issued
from pocket_geometry import BAY_SHA, MAP_SHA, arguments
from pyproj import Transformer
from route_geometry import intersect, sections
from scipy import sparse
from scipy.sparse.csgraph import connected_components


def boundaries(env):
    t = env.t
    n = len(t.degree)
    edge = np.flatnonzero(~t.shared)
    i, j = t.node[edge], t.node[t.next[edge]]
    graph = sparse.csr_matrix((np.ones(len(edge)), (i, j)), shape=(n, n))
    ensure(
        np.all(graph.sum(axis=0).A1 == (~t.cyclic)) and np.all(graph.sum(axis=1).A1 == (~t.cyclic)),
        "disconnected boundary",
    )
    _, label = connected_components(graph, directed=False)
    wet = ~t.cyclic
    outer = np.unique(label[i[~env.shore.bank[edge]]])
    islands = (~np.isin(label, outer)) & wet
    bank = np.zeros(n, bool)
    bank[i[env.shore.bank[edge]]] = True
    bank[j[~env.shore.bank[edge]]] = False
    borders = np.bincount(label[i])
    length = np.bincount(label[i], 2 * np.linalg.norm(t.outward[edge], axis=1))
    a, b = t.node, t.node[t.next]
    cuts = np.flatnonzero(
        t.shared & (a < b) & wet[a] & wet[b] & (label[a] != label[b]) & bank[a] & bank[b]
    )
    far = t.prev[t.next_star[cuts]]
    ensure(np.array_equal(t.node[far], b[cuts]), "opposite contact")
    ends = np.column_stack((a[cuts], b[cuts]))
    active = islands[ends].all(1)
    lines = sections(env.data.fine.xy[ends])
    support = intersect(lines, env.data.mesh)
    return SimpleNamespace(
        lines=lines,
        support=support,
        ends=ends,
        idx=cuts,
        far=far,
        island=active,
        label=label,
        borders=borders,
        length=length,
        islands=len(np.unique(label[islands])),
        n_open=len(outer),
        outer=outer,
        boundary=edge,
    )


def screen(env, q):
    folder = Path(env.a.region)
    raw = (folder / "display_water.json").read_bytes()
    cfg = (folder / "bay.toml").read_text()
    ensure(
        sha256(raw).hexdigest() == MAP_SHA and sha256(cfg.encode()).hexdigest() == BAY_SHA,
        "different maps",
    )
    info = json.loads(raw)
    ensure(info["scope"] == "display-only", "unidentified water mask")
    tr = Transformer.from_crs(4326, 26942, always_xy=True)

    def project(geom):
        return shapely.transform(geom, tr.transform, interleaved=False)

    polys = shapely.get_parts(
        shapely.from_geojson(json.dumps(info["geojson"]["features"][0]["geometry"]))
    )
    source = project(polys)
    supplemental = project(
        shapely.from_geojson(
            np.array([json.dumps(item["geometry"]) for item in info["geojson"]["features"][1:]])
        )
    )
    water = shapely.make_valid(np.r_[source, supplemental])
    shapes = shapely.STRtree(water)
    dry = {
        i["name"]: shapely.make_valid(project(shapely.Polygon(i["outline"])))
        for i in tomllib.loads(cfg)["mesh"]["land"]
    }
    result = []
    for idx, line in enumerate(shapely.linestrings(q.lines.points)):
        box = shapely.box(*(np.array(line.bounds) + np.array([-1, -1, 1, 1])))
        near = shapes.query(box)
        geom = shapely.union_all(shapely.intersection(water[near], box))
        intervals = shapely.intersection(geom, line)
        amount = intervals.length
        overlap = {k: p.intersection(line).length for k, p in dry.items() if p.intersects(line)}
        result.append(
            {
                "wet_m": float(amount),
                "intervals": int(shapely.get_num_geometries(intervals)),
                "connected": bool(amount > 0.99999 * q.lines.L[idx]),
                "dry": overlap,
            }
        )
    return result


def sample(env, q, state):
    p = projected(state, env.c, env.z)
    t = env.t
    h = env.data.fine.bed + p.z
    v = p.velocity
    local = 0.5 * (h[q.ends].sum(1))
    area = local * q.lines.L
    tr = traces(t, h, v)

    def normal(x):
        return np.einsum("ki,ki->k", q.lines.n, v[t.cell[x]])

    left = normal(q.idx)
    right = normal(q.far)
    result = {
        "area": area,
        "direct": 0.5 * (left + right),
        "low": np.minimum(left, right),
        "high": np.maximum(left, right),
        "issued": issued(env, q, state) / area,
    }

    def gap(flow):
        return (flow.r[q.idx] - flow.r[q.far]) / area

    for method in ("linear", "element"):
        field = recover(t, h, v, method)
        result[method] = gap(field)
        reduced, _ = shape(t, field, tr, "limiter")
        result[method + "_bounded"] = gap(reduced)
    return result


def metrics(test, sel):
    if not np.any(sel):
        return None
    direct = test["direct"][:, sel]
    area = test["area"][:, sel]
    result = {}
    for key, p in test.items():
        if key in ("area", "low", "high"):
            continue
        value = p[:, sel]
        off = value - np.clip(value, test["low"][:, sel], test["high"][:, sel])
        result[key] = {
            "peak_m_s": float(np.max(abs(value))),
            "rms_m_s": float(np.sqrt(np.average(value**2, weights=area))),
            "rms_direct_error_m_s": float(np.sqrt(np.average((value - direct) ** 2, weights=area))),
            "outside_bracket_error_m_s": float(np.sqrt(np.average(off**2, weights=area))),
            "active_opposed": int(
                np.sum((value * direct < 0) & (abs(value) > 0.10) & (abs(direct) > 0.10))
            ),
            "material": int(np.sum(abs(value - direct) > 0.10 + 0.10 * abs(direct))),
        }
    return {"count": int(sel.sum()), "comparison": result}


def report(env):
    q = boundaries(env)
    context = screen(env, q)
    rows = [sample(env, q, c) for c in env.cases]
    data = {k: np.stack([r[k] for r in rows]) for k in rows[0]}
    inv = Transformer.from_crs(26942, 4326, always_xy=True)
    points = np.stack(inv.transform(*q.lines.points.mean(1).T), axis=1)
    details = []
    ok = q.support.covered
    for idx, end in enumerate(q.ends):
        record = {
            "nodes": end.tolist(),
            "midpoint": points[idx].tolist(),
            "width_m": float(q.lines.L[idx]),
            "bed_m": env.data.fine.bed[end].tolist(),
            "loops": q.label[end].tolist(),
            "loop_edges": q.borders[q.label[end]].tolist(),
            "perimeters_m": q.length[q.label[end]].tolist(),
            "both_islands": bool(q.island[idx]),
            "coverage": float(q.support.coverage[idx]),
            "map": context[idx],
        }
        if ok[idx]:
            if np.array_equal(end, [21573, 21574]):
                record["hourly"] = {k: y[:, idx].tolist() for k, y in data.items()}
            else:
                control = data["direct"][:, idx]
                record["rms_source_m_s"] = float(np.sqrt(np.mean(control**2)))
                record["rms_difference_m_s"] = {
                    k: float(np.sqrt(np.mean((data[k][:, idx] - control) ** 2)))
                    for k in ("issued", "linear", "linear_bounded")
                }
        details.append(record)
    wanted = np.all(q.ends == np.array([21573, 21574]), axis=1)
    ensure(wanted.sum() == 1, "missing local opening")
    masks = {
        "worst": wanted,
        "between_islands": q.island,
        "other_contacts": ~q.island,
        "other_islands": q.island & ~wanted,
        "all_gaps": np.ones(len(q.idx), bool),
    }
    tested = {key: metrics(data, m & ok) for key, m in masks.items()}
    return {
        "loops": q.islands,
        "open_loops": q.n_open,
        "total": len(q.idx),
        "supported": int(ok.sum()),
        "measurements": 0,
        "tests": tested,
        "index": int(np.flatnonzero(wanted)[0]),
        "openings": details,
    }


if __name__ == "__main__":
    a = arguments()
    save(a.out, report(setup(a)))
