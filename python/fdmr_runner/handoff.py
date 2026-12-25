"""Where a channel network meets a mesh reach (specification 7.4), such as a
delta's channels running out into a bay that a 2D mesh covers.

The join is a line: the mesh's edge. Every piece of water belongs to one reach,
and anything crossing the line changes hands at the line.

- A network channel lying in the mesh's water from end to end is the mesh's
  (`owned`): the network still carries its flow, but draws and tracks nothing
  in it.
- A channel with one end in the mesh's water is cut where it enters (`cuts`):
  the part outside is the network's, the part inside the mesh's. A parcel or
  flow particle moving along it past the cut toward the inside passes to the
  mesh at the cut's place on the mesh; one crossing the mesh's handoff edges
  near a cut comes back into that channel at the cut, moving outward.
- Where a network channel wholly outside meets an owned channel at a junction
  inside the mesh (a channel ending right at the shore), the junction serves
  as its cut (`junctions`), as before cuts existed.

Each parcel belongs to one reach at a time, so mass is conserved whatever the
two models' flows do. The model runner then makes the mesh's flow through the
line by each cut the network's flow in that channel there, hour by hour, and
the mesh's water quality meet the network's there (fdmr_runner.bay).

The join is written into index.json (docs/format.md, handoffs) as

    {"from": <network>, "to": <mesh>, "owned": [channel index, ...],
     "cuts": [{"element": channel index, "at": 0 to 1 along the channel from
               its upstream end, "inside": "down" or "up" (which end is in
               the mesh), "x": m, "y": m, "lon": deg, "lat": deg}, ...],
     "junctions": [{"node": junction index, "id": junction id,
                    "element": network channel index, "fraction": 0 or 1,
                    "x": m, "y": m}, ...]}

where x, y are the place on the mesh in its own coordinates, just inside it.
"""

from __future__ import annotations

import numpy as np

from fdmr_plugins.fvcom.mesh import Locator

STEP_DEG = 0.0002  # sample channel lines about every 20 m to find where they enter the mesh


def sample(line: list[list[float]]) -> tuple[np.ndarray, np.ndarray]:
    """Points along a polyline about every STEP_DEG, and each one's place along
    it (0 at its first point, 1 at its last, by length)."""
    pts = np.asarray(line, dtype=float)
    k = np.cos(np.radians(pts[:, 1].mean()))
    seg = np.hypot(np.diff(pts[:, 0]) * k, np.diff(pts[:, 1]))
    total = float(seg.sum())
    if total == 0:
        return pts[:1], np.zeros(1)
    s = np.concatenate([[0], np.cumsum(seg)])
    at = np.linspace(0, total, max(2, int(total / STEP_DEG) + 1))
    lon = np.interp(at, s, pts[:, 0])
    lat = np.interp(at, s, pts[:, 1])
    return np.stack([lon, lat], axis=1), at / total


def _mesh_xy(loc: Locator, lon, lat, x, y, tri, lon0: float, lat0: float) -> tuple[float, float]:
    """A point's place in the mesh's own x, y (barycentric in lon/lat carries
    over); a point just off the mesh takes the nearest triangle's centre."""
    t = int(loc.find(np.array([lon0]), np.array([lat0]))[0])
    if t >= 0:
        a, b, c3 = tri[t]
        d = (lat[b] - lat[c3]) * (lon[a] - lon[c3]) + (lon[c3] - lon[b]) * (lat[a] - lat[c3])
        w0 = ((lat[b] - lat[c3]) * (lon0 - lon[c3]) + (lon[c3] - lon[b]) * (lat0 - lat[c3])) / d
        w1 = ((lat[c3] - lat[a]) * (lon0 - lon[c3]) + (lon[a] - lon[c3]) * (lat0 - lat[c3])) / d
        w2 = 1 - w0 - w1
        return float(w0 * x[a] + w1 * x[b] + w2 * x[c3]), float(w0 * y[a] + w1 * y[b] + w2 * y[c3])
    cx, cy = lon[tri].mean(axis=1), lat[tri].mean(axis=1)
    k = np.cos(np.radians(lat0))
    t = int(np.argmin(np.hypot((cx - lon0) * k, cy - lat0)))
    return float(x[tri[t]].mean()), float(y[tri[t]].mean())


def network_to_mesh(net_id: str, net: dict, mesh_id: str, mesh: dict, expected_channels: list[str] | None = None) -> dict:
    """The join between a network reach's geometry and a mesh reach's (see above)."""
    lon, lat = np.asarray(mesh["lon"]), np.asarray(mesh["lat"])
    x, y = np.asarray(mesh["x"]), np.asarray(mesh["y"])
    tri = np.asarray(mesh["triangles"])
    loc = Locator(lon, lat, tri)
    owned: list[int] = []
    cuts: list[dict] = []
    for c, line in enumerate(net["lines"]):
        pts, at = sample(line)
        inside = loc.find(pts[:, 0], pts[:, 1]) >= 0
        if not inside.any():
            continue
        if inside[0] and inside[-1]:
            owned.append(c)
            continue
        if not inside[0] and not inside[-1]:
            continue  # passes over a corner of the mesh's water: left to the network
        # One end inside: cut where the line last leaves the outside, coming from the outside end.
        if inside[-1]:
            k = int(np.flatnonzero(~inside)[-1]) + 1  # first point of the inside run at the down end
            where, side = (at[k - 1] + at[k]) / 2, "down"
        else:
            k = int(np.flatnonzero(~inside)[0]) - 1  # last point of the inside run at the up end
            where, side = (at[k] + at[k + 1]) / 2, "up"
        px, py = _mesh_xy(loc, lon, lat, x, y, tri, float(pts[k, 0]), float(pts[k, 1]))
        cuts.append({"element": c, "at": round(float(where), 4), "inside": side, "x": round(px, 1), "y": round(py, 1),
                     "lon": round(float(pts[k, 0]), 5), "lat": round(float(pts[k, 1]), 5)})
    owned_set = set(owned)
    cut_set = {ct["element"] for ct in cuts}
    node_ix = {n["id"]: i for i, n in enumerate(net["nodes"])}
    elements = net["elements"]
    junctions = []
    for i, n in enumerate(net["nodes"]):
        touching = [(c, e) for c, e in enumerate(elements) if node_ix.get(e["up"]) == i or node_ix.get(e["down"]) == i]
        if not any(c in owned_set for c, _ in touching):
            continue
        # The network's own channels here that no cut already joins to the mesh.
        ours = [(c, e) for c, e in touching if c not in owned_set and c not in cut_set]
        if not ours:
            continue
        px, py = _mesh_xy(loc, lon, lat, x, y, tri, n["lon"], n["lat"])
        for c, e in ours:
            junctions.append({
                "node": i, "id": n["id"], "element": c, "fraction": 0 if node_ix.get(e["up"]) == i else 1,
                "x": round(px, 1), "y": round(py, 1),
            })
    connected = set(owned) | {c["element"] for c in cuts} | {j["element"] for j in junctions}
    unsupported = []
    for name in expected_channels or []:
        indices = [i for i, e in enumerate(elements) if e.get("name") == name]
        if not indices:
            unsupported.append({"channel": name, "reason": "declared channel is absent from network geometry"})
        for i in indices:
            if i not in connected:
                unsupported.append({"channel": name, "element": i,
                                    "reason": "channel does not connect to provider-supported receiving mesh"})
    if not connected and not unsupported:
        unsupported.append({"channel": "declared connection", "reason": "no network channel connects to receiving mesh"})
    return {"from": net_id, "to": mesh_id, "owned": owned, "cuts": cuts, "junctions": junctions,
            "support": "unsupported" if not connected else "partial" if unsupported else "supported",
            "unsupported": unsupported,
            "support_provenance": "Intersection of serialized network and receiving mesh geometry; no endpoint snapping or extension."}


def return_edges(net: dict, mesh: dict, join: dict, expected: list[str]) -> list[list[int]]:
    """Locate the actual boundary segment crossed at each named network cut.

    Only the inside/outside sample pair bracketing that cut qualifies. An
    open ocean edge or another reach's interface must never be reassigned.
    """
    from fdmr_plugins.meshjoin import boundary_edges

    edges = boundary_edges(np.asarray(mesh["triangles"]))
    taken = {tuple(sorted(e)) for name, group in mesh.get("edges", {}).items()
             if name != join["from"] for e in group}
    xy = np.column_stack([mesh["lon"], mesh["lat"]])
    start, end = xy[edges[:, 0]], xy[edges[:, 1]]
    vec = end - start

    def cross(a, b):
        return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]

    result = []
    for cut in join["cuts"]:
        i = cut["element"]
        name = net["elements"][i]["name"]
        if name not in expected:
            continue
        pts, _ = sample(net["lines"][i])
        k = int(np.argmin(np.sum((pts - [cut["lon"], cut["lat"]]) ** 2, axis=1)))
        j = k + (1 if cut["inside"] == "up" else -1)
        if not 0 <= j < len(pts):
            raise ValueError(f"invalid mesh cut for {name}")
        direction = pts[j] - pts[k]
        denom = cross(direction, vec)
        with np.errstate(divide="ignore", invalid="ignore"):
            along = cross(start - pts[k], vec) / denom
            across = cross(start - pts[k], direction) / denom
        hit = (along >= 0) & (along <= 1) & (across >= 0) & (across <= 1)
        candidates = [tuple(e) for e in edges[hit].tolist() if tuple(e) not in taken]
        if len(candidates) == 1 and list(candidates[0]) not in result:
            result.append(list(candidates[0]))
        else:
            join["unsupported"].append({"channel": name, "element": i,
                                        "reason": "no unique receiving edge for the return crossing"})
            join["support"] = "partial"
    return result


def network_problem(join: dict) -> dict | None:
    """Expose missing declared interfaces through the existing degraded status."""
    if not join.get("unsupported"):
        return None
    names = ", ".join(x["channel"] for x in join["unsupported"])
    return {"step": f"handoff {join['from']} to {join['to']}",
            "error": f"Unsupported receiving interface: {names}. Cross-reach parcel transport is unavailable there."}


def mesh_to_mesh(a_id: str, a: dict, b_id: str, b: dict) -> dict | None:
    """The join between two mesh reaches that meet along a line (the bay and
    its coast, fdmr_plugins.meshjoin): each mesh's geometry keys its edges on
    the line by the other's id, and the two must be the same edges, node for
    node (by place). Written into index.json as

        {"from": <inner>, "to": <outer>, "meshes": true, "edges": n,
         "shared": edges of both, at the same places}

    for the record; the compute engine passes what crosses an edge on the
    line to the other mesh at the same point. None where the meshes do not
    meet (neither keys edges by the other)."""
    import hashlib
    import json

    from fdmr_plugins import meshjoin

    ea, eb = a.get("edges", {}).get(b_id, []), b.get("edges", {}).get(a_id, [])
    if not ea and not eb:
        return None
    if not ea or not eb:
        raise ValueError(f"mesh handoff {a_id} to {b_id}: one-sided declared seam")

    def places(g: dict, edges: list) -> set:
        x, y = np.asarray(g["x"], float), np.asarray(g["y"], float)
        if len(x) != len(y) or not np.isfinite(x).all() or not np.isfinite(y).all():
            raise ValueError("mesh handoff requires finite paired coordinates")
        out = set()
        for edge in edges:
            if len(edge) != 2 or any(not isinstance(i, int) or i < 0 or i >= len(x) for i in edge):
                raise ValueError("mesh handoff has invalid edge node indices")
            p, q = edge
            out.add(tuple(sorted(((float(x[p]), float(y[p])), (float(x[q]), float(y[q]))))))
        if len(out) != len(edges):
            raise ValueError("mesh handoff declares duplicate edges")
        return out

    pa, pb = places(a, ea), places(b, eb)
    if pa != pb:
        raise ValueError(f"mesh handoff {a_id} to {b_id}: reciprocal edge coordinates differ ({len(pa & pb)}/{len(pa)} shared)")
    # These are the serialized geometries that the engine will read. Check
    # both directions so neither side may hide a disconnected water component.
    checked = meshjoin.validate_join(a["x"], a["y"], a["triangles"], ea, b["x"], b["y"], b["triangles"])
    meshjoin.validate_join(b["x"], b["y"], b["triangles"], eb, a["x"], a["y"], a["triangles"])
    digest = hashlib.sha256(json.dumps(sorted(pa), separators=(",", ":"), allow_nan=False).encode()).hexdigest()
    return {"from": a_id, "to": b_id, "meshes": True, "edges": len(ea), "shared": len(pa),
            "seam_sha256": digest, "coverage": checked}
