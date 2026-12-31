"""Trace retained cuts back to actual water-side boundary chains."""

from types import SimpleNamespace

import numpy as np
from acquire import ensure
from island_check import screen
from pyproj import Transformer
from route_geometry import intersect, sections
from scipy import sparse


def candidate(t, chain, coords, x, y):
    a, b = coords
    tangent = b - a
    width = np.linalg.norm(tangent)
    tangent /= width
    distance = np.linalg.norm(np.diff(chain, axis=0), axis=1)
    projection = (chain - a) @ tangent
    lateral = (chain - a) @ np.array([tangent[1], -tangent[0]])
    relative = float(distance.sum() / width)
    ok = bool(np.min(np.diff(projection)) >= -1e-8)
    peak = float(np.max(abs(lateral)))
    area = abs(float(np.sum(np.diff(projection) * 0.5 * (lateral[1:] + lateral[:-1]))))
    angles = t.outward[x] / np.linalg.norm(t.outward[x], axis=1)[:, None]
    normal = np.array([tangent[1], -tangent[0]])
    ensure(
        np.linalg.norm(2 * t.outward[x].sum(axis=0) - width * normal) < 1e-5, "orientation integral"
    )
    return {
        "length_m": float(distance.sum()),
        "ratio": relative,
        "max_m": peak,
        "along": ok,
        "min_m": float(np.min(lateral)),
        "max_out_m": float(np.max(lateral)),
        "max_angle_deg": float(np.rad2deg(np.arccos(np.min(angles @ normal).clip(-1, 1)))),
        "area_m2": area,
        "crossing_vertices": len(y),
        "pieces": len(x),
    }


def paths(env, c):
    t = env.t
    nxt = np.full(len(t.degree), -1, int)
    nxt[t.node[~t.shared]] = np.flatnonzero(~t.shared)
    f = env.data.fine
    direction = np.where(c.sign[:, None] < 0, c.nodes, c.nodes[:, ::-1])
    lines = sections(f.xy[direction])
    shifts = {}
    for step in (0.1, 1.0, 5.0, 10.0):
        for d in (-step, step):
            cutting = sections(lines.points - d * lines.n[:, None, :])
            shifts[str(d)] = intersect(cutting, f).coverage
    map_info = screen(env, SimpleNamespace(lines=lines))
    inv = Transformer.from_crs(26942, 4326, always_xy=True)
    where = np.stack(inv.transform(*lines.points.mean(1).T), axis=1)
    result = []
    chains = []
    for j, (start, end) in enumerate(direction):
        support = c.roles[j].copy()
        support.update(
            display=map_info[j],
            centre=where[j].tolist(),
            wet_fraction={k: float(v[j]) for k, v in shifts.items()},
        )
        chain = []
        if nxt[start] < 0 or nxt[end] < 0:
            support["status"] = "interior_endpoint"
        else:
            k = start
            for _ in range(len(nxt)):
                if k == end:
                    break
                if k == start and chain:
                    break
                edge = nxt[k]
                ensure(edge >= 0, "unclosed boundary")
                chain.append(edge)
                k = t.node[t.next[edge]]
            if k != end:
                support["status"] = "different_boundary"
                chain = []
            else:
                path = t.node[chain]
                points = f.xy[np.r_[path, end]]
                details = candidate(t, points, lines.points[j], chain, path[1:])
                support["path"] = details
                fits = details["ratio"] <= 1.01 and details["along"]
                support["status"] = (
                    "exact_edge"
                    if len(chain) == 1
                    else "strict"
                    if fits and details["max_m"] < 1.0
                    else "nearby"
                    if fits and details["max_m"] < 10.0
                    else "rejected"
                )
                if support["status"] == "rejected":
                    chain = []
        ensure(c.exact[j] == (support["status"] == "exact_edge"), "different exact support")
        chains.append(np.asarray(chain, int))
        result.append(support)
    return result, chains


def compounds(env, c, results, chains, allowed):
    t = env.t
    feasible = np.array([v["status"] in allowed for v in results])
    combined = np.concatenate([q for tag, q in zip(feasible, chains, strict=True) if tag])
    ensure(len(combined) == len(np.unique(combined)), "reused boundary")
    tags = np.arange(len(c.labels))
    eligible = tags[[np.all(feasible[c.ids == k]) for k in tags]]
    ends = [
        np.unique(np.r_[t.node[x], t.node[t.next[x]]]) if len(x) > 0 else np.zeros(0, int)
        for x in chains
    ]
    vertices = np.concatenate(ends)
    rows = np.repeat(c.ids, [len(y) for y in ends])
    graph = sparse.csr_matrix(
        (np.ones(len(rows)), (rows, vertices)), shape=(len(tags), len(t.degree))
    )
    _, labels = sparse.csgraph.connected_components(
        (graph @ graph.T)[eligible][:, eligible], directed=False
    )
    sets = []
    for j in np.unique(labels):
        group = eligible[labels == j]
        used = np.flatnonzero(np.isin(c.ids, group))
        others = np.flatnonzero(~np.isin(c.ids, group))
        ids = np.unique(np.concatenate([ends[k] for k in used]))
        unverified = np.union1d(c.nodes[others], np.concatenate([ends[k] for k in others]))
        uncertain = np.intersect1d(ids, unverified)
        pick = np.zeros(len(t.node), bool)
        pick[np.concatenate([chains[k] for k in used])] = True
        sets.append(
            SimpleNamespace(
                columns=group,
                pick=pick,
                vertices=ids,
                uncertain=uncertain,
                names=[int(c.labels[k]) for k in group],
            )
        )
    return sets


def location(env, indices):
    t = env.t
    inv = Transformer.from_crs(26942, 4326, always_xy=True)
    data = []
    curves = []
    active = []
    for vertex in indices:
        point = env.data.fine.xy[vertex]
        i = np.flatnonzero((~t.shared) & ((t.node == vertex) | (t.node[t.next] == vertex)))
        nearby = np.flatnonzero(t.node == vertex)
        item = {
            "vertex": int(vertex),
            "coord": list(inv.transform(*point)),
            "external": len(i),
            "depth_m": float(env.data.fine.bed[vertex]),
            "area_m2": float(t.dual_area[vertex]),
            "triangle_count": len(nearby),
            "provisional_delta": bool(np.any(env.shore.upstream[i])),
            "max_stage_range_m": float(np.ptp([c.z[vertex] for c in env.cases])),
        }
        if len(i):
            # Check the undisturbed original line against the map on each side
            # of this vertex separately. This remains a display diagnostic.
            for j in i:
                curves.append([t.points[j], t.points[t.next[j]]])
                active.append(len(data))
        data.append(item)
    lines = sections(np.array(curves))
    check = screen(env, SimpleNamespace(lines=lines))
    for k, item in enumerate(check):
        data[active[k]].setdefault("faces", []).append(dict(width_m=float(lines.L[k]), **item))
    return data
