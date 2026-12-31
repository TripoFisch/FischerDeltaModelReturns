"""Bound the water stored between a straight contact and the original wet arc."""

import json
from types import SimpleNamespace

import numpy as np
import shapely
from acquire import ensure
from support_grid import bary


def outline(env, c, paths):
    f = env.data.fine
    t = env.t
    zone = np.full(len(t.degree), -1, int)
    zone[t.node[~t.shared]] = np.flatnonzero(~t.shared)
    direction = np.where(c.sign[:, None] < 0, c.nodes, c.nodes[:, ::-1])
    v = json.loads(env.a.arcs.read_text())["paths"]
    ensure(len(v) == len(c.index), "other boundary report")
    chains = []
    records = []
    edge_set = []
    for idx, (a, b) in enumerate(direction):
        item = v[idx]
        ensure(
            c.index[idx] == item["face"] and c.roles[idx]["source_nodes"] == item["source_nodes"],
            "other contact",
        )
        p = item.get("path")
        approved = bool(p and p["along"] and p["ratio"] <= 1.5 and p["max_m"] <= item["width_m"])
        ids = []
        if approved:
            k = a
            for _ in range(p["pieces"]):
                i = zone[k]
                ensure(i >= 0, "not an original boundary")
                ids.append(i)
                k = t.node[t.next[i]]
            ensure(
                k == b
                and abs(2 * np.linalg.norm(t.outward[ids], axis=1).sum() - p["length_m"]) < 1e-6,
                "broken support",
            )
        chains.append(np.asarray(ids, int))
        info = {
            "face": item["face"],
            "route": item["crossing"],
            "status": item["status"],
            "admitted": approved,
        }
        if ids:
            edge_set.extend(ids)
            path = shapely.LineString(f.xy[np.r_[t.node[ids], b]])
            origin = paths[item["crossing"]]
            info.update(
                arc_m=path.length,
                chord_m=item["width_m"],
                screened_m=item["display"]["wet_m"],
                offset_m=p["max_m"],
                declared_distance_m=path.distance(shapely.Point(origin["x"], origin["y"])),
            )
        records.append(info)
    ensure(len(edge_set) == len(set(edge_set)), "duplicated original face")
    return chains, records


def registers(env, c):
    source = env.a.delta
    record = json.loads((source / "index.json").read_text())
    grid = json.loads((source / "geometry/delta.json").read_text())
    inlet = next(m for m in record["handoffs"] if m["from"] == "delta" and m["to"] == "bay")
    cuts = {}
    for row in inlet["cuts"]:
        ch = grid["elements"][row["element"]]
        key = ch["id"]
        terminal = ch[row["inside"]]
        cuts[key] = {
            "x": row["x"],
            "y": row["y"],
            "width_m": float(ch["width_m"]),
            "junction_id": int(terminal),
            "fraction": row["at"],
            "inside": row["inside"],
        }
    ensure(set(cuts) == set(c.labels) and len(cuts) == len(c.labels), "changed network")
    return cuts


def compounds(env, c, paths, chains):
    t = env.t
    eligible = []
    for k in range(len(c.labels)):
        subset = np.flatnonzero(c.ids == k)
        if all(len(chains[j]) for j in subset):
            eligible.append(k)
    ids = np.array(eligible)
    terminals = np.array([paths[c.labels[k]]["junction_id"] for k in ids])
    result = []
    other = np.arange(len(c.index))
    for n in np.unique(terminals):
        selected = ids[terminals == n]
        edges = other[np.isin(c.ids, selected)]
        segments = np.concatenate([chains[j] for j in edges])
        pick = np.zeros(len(t.node), bool)
        pick[segments] = True
        vertices = np.unique(np.r_[t.node[segments], t.node[t.next[segments]]])
        excluded = other[~np.isin(c.ids, selected)]
        foreign = np.concatenate([chains[j] for j in excluded])
        rest = np.unique(np.r_[t.node[foreign], t.node[t.next[foreign]], c.nodes[excluded].ravel()])
        names = [int(c.labels[j]) for j in selected]
        result.append(
            SimpleNamespace(
                terminal=int(n),
                columns=selected,
                pick=pick,
                edges=edges,
                vertices=vertices,
                names=names,
                uncertain=np.intersect1d(vertices, rest),
            )
        )
    return result


def surface(grid):
    triangles = shapely.polygons(grid.xy[grid.tri])
    return SimpleNamespace(grid=grid, index=shapely.STRtree(triangles))


def sweep(env, selected, chains):
    # Express both the pressure surface and the retained surface in their
    # own P1 bases, integrating only areas belonging to exactly one domain.
    s = surface(env.data.fine)
    r = surface(env.data.mesh)
    zs = np.stack([c.z for c in env.cases])
    zr = np.stack([c.level for c in env.cases])

    def part(values, ids, mesh, other, levels):
        active = shapely.difference(values, other)
        areas = shapely.area(active)
        keep = areas > 1e-7
        if not np.any(keep):
            return 0.0, np.zeros(len(levels))
        nodes = mesh.grid.tri[ids[keep]]
        xy = shapely.get_coordinates(shapely.centroid(active[keep]))
        w = bary(xy, mesh.grid.xy[nodes])
        ensure(np.min(w) > -1.0e-7, "unresolved area moment")
        return float(areas[keep].sum()), np.einsum("ti,kti,t->k", w, levels[:, nodes], areas[keep])

    records = []
    rate = np.zeros((len(chains), len(zs) - 1))
    polygons = []
    for j in selected:
        ids = chains[j]
        if len(ids) == 1:
            continue
        nodes = np.r_[env.t.node[ids], env.t.node[env.t.next[ids[-1]]]]
        poly = shapely.make_valid(shapely.Polygon(s.grid.xy[nodes]))
        area = float(poly.area)
        if area < 1e-6:
            continue
        ensure(all(poly.intersection(p).area < 1e-5 for p in polygons), "repeated footprint")
        polygons.append(poly)

        def clip(mesh, poly=poly):
            match = mesh.index.query(poly)
            cut = shapely.intersection(mesh.index.geometries[match], poly)
            return match, cut, shapely.union_all(cut)

        i, a, p = clip(s)
        k, b, q = clip(r)
        old, h1 = part(a, i, s, q, zs)
        new, h2 = part(b, k, r, p, zr)
        missing = max(0.0, area - p.union(q).area)
        same = float(p.intersection(q).area)
        ensure(abs(old + new + same + missing - area) < 1e-4, "sweep identity")
        ok = missing < 1e-4 and same < 1e-4
        if ok:
            rate[j] = np.diff(h2 - h1) / 3600
        else:
            rate[j] = np.nan
        records.append(
            {
                "index": int(j),
                "area_m2": area,
                "original_m2": old,
                "retained_m2": new,
                "neither_m2": missing,
                "both_m2": same,
                "verified": ok,
                "storage_peak_m3_s": float(np.max(abs(rate[j]))) if ok else None,
            }
        )
    return records, rate
