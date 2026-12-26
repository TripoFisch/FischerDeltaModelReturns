"""What an estuary draws in from the sea and what leaves for good (issue #110):
parcel runs on a mesh reach's published fields, after each night's cycle.

    python -m fdmr_runner.exchange REGION_DIR BAY_WORK_DIR [--store STORE]

Reads REGION_DIR/exchange.toml and the mesh reach published in
BAY_WORK_DIR/published/latest; writes BAY_WORK_DIR/exchange.json, which the
reach's next publish carries (fdmr_runner.bay; docs/format.md, `exchange`).
Parcels are moved by the browser's own engine (fdmr_py.MeshParcels, the
compute engine's mesh tracer), on the depth mean (2D first; by layer once
#111's views are in the fields).

The mouth is a line across it (`[mouth]`); it cuts the mesh into the estuary's
side and the sea's (`sides`: the triangles each side of the line, found by
spreading from a point inside without crossing it). The flow through the line
each hour is the current across it times the water's depth, summed along it
(`line_flow`). An ebb is a run of hours with flow out, a flood a run with flow in.

- **Return fraction** (`return_fraction`): the jet-sink exchange at a tidal
  inlet (Stommel and Farmer 1952, as Fischer, List, Koh, Imberger and Brooks
  1979, ch. 7, give it, ref:fischer1979): each ebb's water is seeded on the
  line, hour by hour in proportion to the flow out and along the line in
  proportion to the local flow out; the share of it on the estuary's side at
  the end of each of the next floods is the return fraction after one, two and
  three floods. Water that leaves past the mesh's open sea cannot come back
  (these runs have no ocean beyond it). The open sea is the edge sets the
  region names as the sea's (exchange.toml `sea`): the mesh's own open
  boundary and, where a coastal reach carries on past a line (#113), that line.
- **The flood's catchment** (`catchment`): each flood's water, seeded on the
  line in proportion to the flow in, is tracked back in time
  (MeshParcels.step_back_to: the current reversed, the random walk's drift as
  it is; fdmr_compute) to where it was `lags_h` hours before it crossed. The
  share of it near each node is a probability field; what lay beyond the
  mesh's open sea, or came from another reach, is counted apart.
- **Water age** (`age`): water in each of the region's bays, seeded by volume,
  is tracked back to where it entered the mesh: from the sea, from another
  reach (the rivers), or still in the estuary when the record runs out. Its
  age since it left the sea is how long ago it crossed the open sea.
- **Salinity check** (`salinity_check`): the same exchange measured another
  way: the ocean's share of each bay's water from its salinity (the bay's
  mean against the open sea's, river water taken as fresh), beside the share
  the parcels traced to the sea. The parcels' share is a lower bound: water
  older than the record is not traced anywhere.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path

import fdmr_geo
import numpy as np

HOUR = 3600
DAY = 86_400


def load(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "exchange.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


class Mesh:
    """A published mesh reach: its geometry, and its day files' u, v and level."""

    def __init__(self, pub: Path, reach: str | None = None) -> None:
        entry = json.loads((pub / "reach.json").read_text(encoding="utf-8"))
        self.reach = reach or entry["id"]
        self.pub = pub
        self.entry = entry
        g = json.loads((pub / "geometry" / f"{self.reach}.json").read_text(encoding="utf-8"))
        self.g = g
        self.x, self.y = np.array(g["x"], dtype=float), np.array(g["y"], dtype=float)
        self.lon, self.lat = np.array(g["lon"], dtype=float), np.array(g["lat"], dtype=float)
        self.depth = np.array(g["depth_m"], dtype=float)
        self.tri = np.array(g["triangles"], dtype=np.int64).reshape(-1, 3)
        self.edges = g.get("edges", {})
        # Every edge set as published: `as_sea` changes `edges` alone.
        self.edges_all = dict(self.edges)
        self.k = np.array(g["diffusivity_m2s"], dtype=float) if g.get("diffusivity_m2s") else None
        self.days = [pub / self.reach / f"{d}.fdf" for d in entry["time"]["days"]]
        self.days = [d for d in self.days if d.exists()]

    @classmethod
    def from_arrays(cls, x, y, lon, lat, tri) -> Mesh:
        """A mesh from its arrays alone (no published fields), for its sides."""
        m = cls.__new__(cls)
        m.x, m.y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
        m.lon, m.lat = np.asarray(lon, dtype=float), np.asarray(lat, dtype=float)
        m.tri = np.asarray(tri, dtype=np.int64).reshape(-1, 3)
        m.depth, m.edges, m.k, m.days = np.zeros(len(m.x)), {}, None, []
        m.edges_all = {}
        return m

    def as_sea(self, names: list[str]) -> None:
        """The edge sets named taken as the mesh's open sea (exchange.toml
        `sea`): what crosses them has left for the sea, not for another reach."""
        es = [e for n in names for e in self.edges.get(n, [])]
        self.edges = {**{n: e for n, e in self.edges.items() if n not in names}, "open": es}

    def lonlat_to_xy(self, lon: float, lat: float) -> tuple[float, float]:
        """A point's mesh coordinates, from the nearest nodes' (the mesh's own projection, locally linear)."""
        d = np.hypot((self.lon - lon) * np.cos(np.radians(lat)), self.lat - lat)
        near = np.argsort(d)[:3]
        a = np.c_[self.lon[near], self.lat[near], np.ones(3)]
        try:
            cx = np.linalg.solve(a, self.x[near])
            cy = np.linalg.solve(a, self.y[near])
            return float(cx @ [lon, lat, 1]), float(cy @ [lon, lat, 1])
        except np.linalg.LinAlgError:
            k = int(near[0])
            return float(self.x[k] + (lon - self.lon[k]) * np.cos(np.radians(lat)) * fdmr_geo.M_PER_DEG),\
                float(self.y[k] + (lat - self.lat[k]) * fdmr_geo.M_PER_DEG)

    def fields(self) -> tuple[np.ndarray, dict[str, np.ndarray]]:
        """Every hour held: (times, {u, v, level}: hours x nodes)."""
        import fdmr_py

        ts, out = [], {"u": [], "v": [], "level": []}
        for f in sorted(self.days):
            _, _, n, _, steps, t0, step, flds = fdmr_py.read_field_file(str(f))
            got = {name: np.asarray(v, dtype=np.float32).reshape(steps, n) for name, _, v in flds}
            ts.append(t0 + step * np.arange(steps))
            for k in out:
                out[k].append(got[k])
        return np.concatenate(ts), {k: np.concatenate(v) for k, v in out.items()}

    def handoff_names(self, edges: dict) -> list[str]:
        """The handoff edge sets, in the order their ids are given (`topology`)."""
        return sorted(n for n in edges if n != "open")

    def topology(self, edges: dict, start: float, seed: int) -> tuple:
        """The arguments a tracer on this mesh is built from (fdmr_py.MeshParcels):
        its handoff edges numbered by `handoff_names`."""
        handoff, hid = [], []
        for k, name in enumerate(self.handoff_names(edges)):
            for a, b in edges[name]:
                handoff += [a, b]
                hid.append(k)
        return (self.x.tolist(), self.y.tolist(), self.depth.tolist(), self.tri.ravel().tolist(),
                [int(v) for e in edges.get("open", []) for v in e], handoff, hid, float(start), seed, 1.0)

    def parcels(self, start: float, seed: int = 7):
        """The compute engine's tracer on this mesh with its days loaded."""
        import fdmr_py

        p = fdmr_py.MeshParcels(*self.topology(self.edges, start, seed))
        if self.k is not None:
            p.set_node_diffusivity(self.k.tolist())
        for f in sorted(self.days):
            p.load_day(str(f))
        return p


class Run:
    """Parcels run forward on the estuary's mesh, alone (its edges as
    `as_sea` left them) or joined to the meshes it hands on to as the browser
    joins them (exchange.toml `join`, issue #161), so that water past the
    join carries on there and can come back. Area 0 is the estuary's side of
    the mouth (`side`), areas 1 on its bays (`masks`, fdmr_math::visits): each
    parcel's record of crossing into and out of them is the one the browser's
    mass balance keeps (#162, #197). Each parcel carries a tag."""

    def __init__(self, m: Mesh, joined: list[Mesh], side: np.ndarray, masks: np.ndarray, start: float, seed: int) -> None:
        import fdmr_py

        self.joined = [j.reach for j in joined]
        flags = [bool(v) for v in side]
        if not joined:
            self.p = m.parcels(start, seed)
            self.p.set_inside(flags)
            self.p.set_areas([int(v) for v in masks])
            self.r = None
            return
        r = fdmr_py.RegionParcels()
        meshes = [m, *joined]
        index = {mm.reach: r.add_mesh(*mm.topology(mm.edges_all, start, seed + k)) for k, mm in enumerate(meshes)}
        for mm in meshes:
            i = index[mm.reach]
            for edge, name in enumerate(mm.handoff_names(mm.edges_all)):
                if name in index:
                    r.set_mesh_edge(i, edge, index[name])
            if mm.k is not None:
                r.set_node_diffusivity(i, mm.k.tolist())
            for f in sorted(mm.days):
                r.load_day(i, str(f))
        r.set_inside(0, flags)
        r.set_areas(0, [int(v) for v in masks])
        self.r, self.p = r, None

    def add(self, x: float, y: float, t: float, tag: int) -> bool:
        if self.r is not None:
            return self.r.add_parcel(0, x, y, t, 0, tag)
        return self.p.add_parcel(x, y, t, 0, tag)

    def step_to(self, t: float) -> None:
        (self.r or self.p).step_to(t)

    def inside_tags(self) -> np.ndarray:
        """The tag of each parcel in area 0 now."""
        if self.r is not None:
            return np.array([s[0] for s in self.r.states(0) if s[3] == -1 and s[4] & 1], dtype=np.int64)
        return np.array([v[0] for v in self.p.visits(0) if v[5]], dtype=np.int64)

    def visits(self, k: int) -> dict[str, np.ndarray]:
        """Every parcel's visits to area `k` that came into it: tag, first in,
        first out, time inside (s), returns, in it now, still in the water."""
        if self.r is not None:
            rows = self.r.visits(k)
        else:
            fate = [s[2] for s in self.p.states()]
            rows = [(*v, f == -1) for v, f in zip(self.p.visits(k), fate) if math.isfinite(v[1])]
        a = np.array(rows, dtype=float).reshape(-1, 7)
        return {"tag": a[:, 0].astype(np.int64), "first_in": a[:, 1], "first_out": a[:, 2], "inside_s": a[:, 3],
                "returns": a[:, 4], "now": a[:, 5] > 0, "open": a[:, 6] > 0}


def segment_hits(ax, ay, bx, by, px, py, qx, qy) -> np.ndarray:
    """Whether segments p-q cross the segment a-b."""
    def orient(x1, y1, x2, y2, x3, y3):
        return np.sign((x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1))
    return (orient(ax, ay, bx, by, px, py) != orient(ax, ay, bx, by, qx, qy)) & \
        (orient(px, py, qx, qy, ax, ay) != orient(px, py, qx, qy, bx, by))


def sides(m: Mesh, a: tuple[float, float], b: tuple[float, float], inside: tuple[float, float]) -> np.ndarray:
    """Each triangle's side of the line a-b (mesh coordinates): True on the
    side holding `inside`. The triangles an edge of which the line crosses
    are split off by it; the rest take the side they are joined to without
    crossing it, so water far from the line, on either side of where the
    line would run on if extended, is on the side it is connected to."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    t = m.tri
    nt = len(t)
    cut = np.zeros(nt, bool)
    for e in range(3):
        i, j = t[:, e], t[:, (e + 1) % 3]
        cut |= segment_hits(a[0], a[1], b[0], b[1], m.x[i], m.y[i], m.x[j], m.y[j])
    # Triangles joined by an edge, neither of them cut.
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1)
    owner = np.tile(np.arange(nt), 3)
    key = e[:, 0] * (len(m.x) + 1) + e[:, 1]
    o = np.argsort(key, kind="stable")
    same = key[o][1:] == key[o][:-1]
    i1, i2 = owner[o][:-1][same], owner[o][1:][same]
    keep = ~cut[i1] & ~cut[i2]
    g = coo_matrix((np.ones(keep.sum()), (i1[keep], i2[keep])), shape=(nt, nt))
    _, lab = connected_components(g, directed=False)
    cx, cy = m.x[t].mean(axis=1), m.y[t].mean(axis=1)
    side_of_line = ((b[0] - a[0]) * (cy - a[1]) - (b[1] - a[1]) * (cx - a[0])) > 0
    ins = ((b[0] - a[0]) * (inside[1] - a[1]) - (b[1] - a[1]) * (inside[0] - a[0])) > 0
    from fdmr_plugins.fvcom.mesh import Locator

    t0 = Locator(m.x, m.y, t).find(np.array([inside[0]]), np.array([inside[1]]))[0]
    if t0 < 0:
        raise ValueError("the point inside lies off the mesh")
    out = lab == lab[t0]
    # A cut triangle takes the side its centre lies on.
    out[cut] = side_of_line[cut] == ins
    return out


def line_points(m: Mesh, a: tuple[float, float], b: tuple[float, float], every_m: float = 25.0):
    """Points along the line a-b in the water (mesh coordinates), each with
    its triangle, barycentric weights, length of line it stands for (m) and
    the line's unit normal toward the sea's side (n pointing from the
    estuary's side, given by `toward`, outward). Points on land are left out."""
    from fdmr_plugins.fvcom.mesh import Locator

    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = max(2, int(L / every_m))
    s = (np.arange(n) + 0.5) / n
    px, py = a[0] + s * (b[0] - a[0]), a[1] + s * (b[1] - a[1])
    tri = Locator(m.x, m.y, m.tri).find(px, py)
    ok = tri >= 0
    px, py, tri = px[ok], py[ok], tri[ok]
    w = np.zeros((len(px), 3))
    for k in range(len(px)):
        i, j, l = m.tri[tri[k]]
        d = (m.y[j] - m.y[l]) * (m.x[i] - m.x[l]) + (m.x[l] - m.x[j]) * (m.y[i] - m.y[l])
        w1 = ((m.y[j] - m.y[l]) * (px[k] - m.x[l]) + (m.x[l] - m.x[j]) * (py[k] - m.y[l])) / d
        w2 = ((m.y[l] - m.y[i]) * (px[k] - m.x[l]) + (m.x[i] - m.x[l]) * (py[k] - m.y[l])) / d
        w[k] = (w1, w2, 1 - w1 - w2)
    return px, py, tri, w, L / n


def line_flow(m: Mesh, pts, fields: dict[str, np.ndarray], normal: np.ndarray) -> np.ndarray:
    """The flow out through the line (toward `normal`), m³/s, at each hour and
    point: (hours, points); summed over points, the line's flow."""
    px, py, tri, w, ds = pts
    nodes = m.tri[tri]  # (points, 3)

    def at(f):
        return (f[:, nodes] * w[None, :, :]).sum(axis=2)

    u, v = at(fields["u"]), at(fields["v"])
    h = np.clip(at(fields["level"]) + (m.depth[nodes] * w).sum(axis=1)[None, :], 0.0, None)
    return (u * normal[0] + v * normal[1]) * h * ds


def runs(sign: np.ndarray) -> list[tuple[int, int]]:
    """Maximal runs [i, j) of True."""
    out, i = [], None
    for k, s in enumerate(sign):
        if s and i is None:
            i = k
        elif not s and i is not None:
            out.append((i, k))
            i = None
    if i is not None:
        out.append((i, len(sign)))
    return out


def seed_line(q: np.ndarray, ts: np.ndarray, pts, count: int, rng: np.random.Generator) -> list[tuple[float, float, float]]:
    """`count` parcels over the hours of one ebb or flood: in proportion to the
    flow (`q`: hours x points, the flow in the direction wanted, m³/s), each
    on the line where it is placed in proportion to that hour's flow there.
    (x, y, time)."""
    px, py = pts[0], pts[1]
    qp = np.clip(q, 0.0, None)
    hour_flow = qp.sum(axis=1)
    if hour_flow.sum() <= 0:
        return []
    per = rng.multinomial(count, hour_flow / hour_flow.sum())
    out = []
    for h, n in enumerate(per):
        if n:
            at = rng.choice(len(px), size=n, p=qp[h] / qp[h].sum())
            out += [(float(px[k]), float(py[k]), float(ts[h])) for k in at]
    return out


def return_fraction(make_run, ts: np.ndarray, flow: np.ndarray, pts, per_ebb: int, floods: int,
                    rng: np.random.Generator, level_node: int | None = None, level: np.ndarray | None = None) -> list[dict]:
    """Each ebb's return fraction after 1..`floods` floods (the module's
    docstring), on the parcels `make_run(start, seed)` gives (`Run`): the
    share of each ebb's parcels in area 0, the estuary's side of the mouth."""
    total = flow.sum(axis=1)
    ebbs = [r for r in runs(total > 0) if r[0] > 0 and r[1] < len(ts)]  # whole ebbs only
    flds = [r for r in runs(total < 0) if r[0] > 0 and r[1] < len(ts)]
    plan = []  # (ebb, [end of each following flood's hour index])
    for e in ebbs:
        after = [f for f in flds if f[0] >= e[1]][:floods]
        if len(after) == floods:
            plan.append((e, after))
    if not plan:
        return []
    p = make_run(float(ts[0]), int(rng.integers(1 << 30)))
    seeded = np.zeros(len(plan), dtype=np.int64)
    for k, (e, _) in enumerate(plan):
        for x, y, t in seed_line(flow[e[0]:e[1]], ts[e[0]:e[1]], pts, per_ebb, rng):
            if p.add(x, y, t, k):
                seeded[k] += 1
    samples = sorted({float(ts[f[1] - 1]) + HOUR for _, after in plan for f in after})
    got: dict[float, np.ndarray] = {}
    for tt in samples:
        p.step_to(min(tt, float(ts[-1])))
        got[tt] = np.bincount(p.inside_tags(), minlength=len(plan))
    out = []
    for k, (e, after) in enumerate(plan):
        if not seeded[k]:
            continue
        r = {"ebb_start": utc(ts[e[0]]), "ebb_end": utc(ts[e[1] - 1] + HOUR), "ebb_volume_m3": round(float(total[e[0]:e[1]].sum() * HOUR)),
             "parcels": int(seeded[k]),
             "returned": [round(float(got[float(ts[f[1] - 1]) + HOUR][k] / seeded[k]), 3) for f in after]}
        if level is not None and level_node is not None:
            span = level[e[0]:after[0][1], level_node]
            r["tidal_range_m"] = round(float(np.nanmax(span) - np.nanmin(span)), 2)
        out.append(r)
    return out


def catchment(m: Mesh, ts: np.ndarray, flow: np.ndarray, pts, lags_h: list[int], per_flood: int, rng: np.random.Generator,
              since: float) -> dict:
    """Where each flood's water was `lags_h` hours before it crossed the line,
    over the floods from `since` (the module's docstring): per lag, the share
    near each node (sparse: [node, share]), and the shares beyond the open sea
    and from another reach."""
    from scipy.spatial import cKDTree

    total = flow.sum(axis=1)
    lmax = max(lags_h)
    floods = [r for r in runs(total < 0) if r[1] < len(ts) and ts[r[0]] >= since and ts[r[0]] - lmax * HOUR >= ts[0]]
    near = cKDTree(np.c_[m.x, m.y])
    counts = {lag: np.zeros(len(m.x)) for lag in lags_h}
    beyond = {lag: 0 for lag in lags_h}
    other = {lag: 0 for lag in lags_h}
    seeded = 0
    for f in floods:
        seeds = seed_line(-flow[f[0]:f[1]], ts[f[0]:f[1]], pts, per_flood, rng)
        if not seeds:
            continue
        # Seeds fall on the whole hour (seed_line), so each parcel's lags fall on
        # hours too. One run back in time: at each hour, first where the
        # parcels seeded `lag` hours later are, then this hour's seeds.
        by_hour: dict[float, list[tuple[float, float]]] = {}
        for x, y, t in seeds:
            by_hour.setdefault(float(t), []).append((x, y))
        want: dict[float, list[tuple[float, int]]] = {}  # time -> [(seed hour, lag)]
        for t in by_hour:
            for lag in lags_h:
                want.setdefault(t - lag * HOUR, []).append((t, lag))
        p = m.parcels(float(ts[0]), seed=int(rng.integers(1 << 30)))
        start = max(by_hour)
        p.set_time(start)
        index: dict[float, list[int]] = {}  # seed hour -> its parcels
        n = 0
        for tt in sorted(set(by_hour) | set(want), reverse=True):
            p.step_back_to(tt)
            if tt in want:
                st = p.states()
                for t_seed, lag in want[tt]:
                    for i in index.get(t_seed, []):
                        x, y, fate, _ = st[i]
                        if fate == -1:
                            counts[lag][near.query([x, y])[1]] += 1
                        elif fate == 0:
                            beyond[lag] += 1
                        else:
                            other[lag] += 1
            for x, y in by_hour.get(tt, []):
                if p.add_parcel(x, y, tt, 0):
                    index.setdefault(tt, []).append(n)
                    n += 1
        seeded += n
    if not seeded:
        return {"floods": 0}
    return {"floods": len(floods), "parcels": seeded, "lags_h": lags_h,
            "share": {str(lag): [[int(k), round(float(c / seeded), 5)] for k, c in enumerate(counts[lag]) if c] for lag in lags_h},
            "beyond_open_sea": {str(lag): round(beyond[lag] / seeded, 4) for lag in lags_h},
            "from_other_reach": {str(lag): round(other[lag] / seeded, 4) for lag in lags_h}}


def inside_polygon(lon: np.ndarray, lat: np.ndarray, ring) -> np.ndarray:
    from fdmr_plugins.fvcom.mesh import inside_ring

    return inside_ring(lon, lat, np.asarray(ring, dtype=float))


def age(m: Mesh, ts: np.ndarray, level: np.ndarray, side: np.ndarray, bays: list[dict], per_bay: int, rng: np.random.Generator,
        before: list[Path] | None = None) -> list[dict]:
    """Each bay's water, seeded by volume at the last hour held, traced back
    to where it entered the mesh (the module's docstring), over the
    published hours and the day files `before` them (`history`, #167)."""
    import fdmr_py
    from fdmr_plugins.fvcom.mesh import tri_area

    t_end = float(ts[-1])
    t = m.tri
    area = tri_area(m.x, m.y, t)
    h = np.clip(m.depth[t].mean(axis=1) + level[-1][t].mean(axis=1), 0.0, None)
    clon, clat = m.lon[t].mean(axis=1), m.lat[t].mean(axis=1)
    out = []
    p = m.parcels(float(ts[0]), seed=int(rng.integers(1 << 30)))
    t_first = float(ts[0])
    for f in before or []:
        p.load_day(str(f))
        t_first = min(t_first, float(fdmr_py.read_field_file(str(f))[5]))
    p.set_time(t_end)
    owner = []
    for k, b in enumerate(bays):
        mine = np.flatnonzero(inside_polygon(clon, clat, b["polygon"]) & side)
        vol = area[mine] * h[mine]
        if not len(mine) or vol.sum() <= 0:
            continue
        pick = rng.choice(mine, size=per_bay, p=vol / vol.sum())
        for tr in pick:
            a, bb = rng.random(), rng.random()
            if a + bb > 1:
                a, bb = 1 - a, 1 - bb
            i, j, l = t[tr]
            x = m.x[i] + a * (m.x[j] - m.x[i]) + bb * (m.x[l] - m.x[i])
            y = m.y[i] + a * (m.y[j] - m.y[i]) + bb * (m.y[l] - m.y[i])
            if p.add_parcel(float(x), float(y), t_end, 0):
                owner.append(k)
    owner = np.array(owner)
    p.step_back_to(t_first)
    st = p.states()
    fate = np.array([s[2] for s in st])
    left = np.array([s[3] for s in st])
    for k, b in enumerate(bays):
        mine = owner == k
        if not mine.any():
            continue
        sea = mine & (fate == 0)
        r = {"bay": b["name"], "parcels": int(mine.sum()), "record_days": round((t_end - t_first) / DAY, 1),
             "from_sea": round(float(sea.sum() / mine.sum()), 3),
             "from_other_reach": round(float((mine & (fate > 0)).sum() / mine.sum()), 3),
             "older_than_record": round(float((mine & (fate == -1)).sum() / mine.sum()), 3)}
        if sea.any():
            ages = (t_end - left[sea]) / DAY
            r["age_from_sea_days"] = {"median": round(float(np.median(ages)), 2), "p25": round(float(np.percentile(ages, 25)), 2),
                                      "p75": round(float(np.percentile(ages, 75)), 2)}
        out.append(r)
    return out


def archive_weights(ax: np.ndarray, ay: np.ndarray, atri: np.ndarray, px: np.ndarray, py: np.ndarray,
                    same_m: float = 0.5) -> tuple[np.ndarray, np.ndarray, dict]:
    """How to take a field held at another mesh's nodes (ax, ay, triangles
    atri) at the points px, py: for each point three of its nodes (n, 3) and
    their weights (n, 3), summing to 1. A point within `same_m` of one of its
    nodes takes that node's value (the published geometry rounds x and y to
    0.1 m, so the same node is at most 0.07 m off); one inside a triangle,
    linear in it (barycentric weights); one outside the mesh, the nearest
    node's. With how many points took each."""
    from scipy.spatial import cKDTree

    from fdmr_plugins.fvcom.mesh import Locator

    px, py = np.asarray(px, dtype=float), np.asarray(py, dtype=float)
    n = len(px)
    nodes, w = np.zeros((n, 3), dtype=np.int64), np.zeros((n, 3))
    dist, near = cKDTree(np.c_[ax, ay]).query(np.c_[px, py])
    same = dist <= same_m
    el = np.where(same, -1, Locator(ax, ay, atri).find(px, py))
    inside = el >= 0
    t = atri[el[inside]]
    x1, y1, x2, y2, x3, y3 = ax[t[:, 0]], ay[t[:, 0]], ax[t[:, 1]], ay[t[:, 1]], ax[t[:, 2]], ay[t[:, 2]]
    d = (y2 - y3) * (x1 - x3) + (x3 - x2) * (y1 - y3)
    a = ((y2 - y3) * (px[inside] - x3) + (x3 - x2) * (py[inside] - y3)) / d
    b = ((y3 - y1) * (px[inside] - x3) + (x1 - x3) * (py[inside] - y3)) / d
    nodes[inside], w[inside] = t, np.c_[a, b, 1 - a - b]
    one = ~inside
    nodes[one, 0], w[one, 0] = near[one], 1.0
    outside = one & ~same
    return nodes, w, {"same": int(same.sum()), "inside": int(inside.sum()), "outside": int(outside.sum()),
                      "outside_max_m": float(dist[outside].max()) if outside.any() else 0.0}


def history(m: Mesh, work: Path, out_dir: Path, record_days: float, step_h: float, max_gap_h: float,
            outflow: tuple[np.ndarray, np.ndarray] | None = None) -> list[Path]:
    """The estuary's record before its published days, from the archive its
    runner keeps (issue #167): WORK_DIR/archive holds a nowcast every
    `step_h` hours on the whole mesh (fdmr_runner.bay, for its extension's
    fit), WORK_DIR/mesh.npz that mesh's nodes and triangles. Each archived
    time is taken at the published mesh's nodes (`archive_weights`: linear
    in the archive mesh's triangles, which is a copy where the published
    mesh keeps the archive's own nodes), over the `record_days` before the
    first published day, gaps up to `max_gap_h` filled linearly; the record
    starts after any longer gap. Written as day files in `out_dir`
    (fdmr_py.write_field_file), oldest first.

    The archive is NOAA's own field, whose net flow across the join to the
    network upstream is set by its open tidal boundary there and not by the
    river (bay.toml). With `outflow` (times, m3/s: the measured daily net
    outflow), each time is given the steady flow that makes its tidally
    averaged net flow across that join the measured outflow, added as the
    published hours' correction is (fdmr_plugins.fvcom.correct.unit_outflow:
    a potential flow from the join to the open sea)."""
    import fdmr_py
    from types import SimpleNamespace

    files = sorted((work / "archive").glob("*.npz"))
    mesh_f = work / "mesh.npz"
    if not files or not mesh_f.exists() or not m.days:
        return []
    with np.load(mesh_f) as c:
        cx, cy, ctri = np.asarray(c["x"], dtype=float), np.asarray(c["y"], dtype=float), np.asarray(c["tri"], dtype=np.int64)
    nodes, weights, how = archive_weights(cx, cy, ctri, m.x, m.y)
    print(f"exchange: the archive's mesh at the {len(m.x)} published nodes: {how['same']} its own nodes, "
          f"{how['inside']} inside its triangles, {how['outside']} outside it (the nearest node's value, "
          f"at most {how['outside_max_m']:.0f} m away)", flush=True)
    _, _, _, _, _, first, _, _ = fdmr_py.read_field_file(str(sorted(m.days)[0]))
    step = int(step_h * HOUR)
    t_of = {int(datetime.strptime(f.stem, "%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp()): f for f in files}
    have = sorted(t for t in t_of if first - record_days * DAY <= t < first)
    if not have:
        return []
    # The record runs back from the published days to the first gap longer than max_gap_h.
    start = have[-1]
    for a, b in zip(reversed(have[:-1]), reversed(have[1:])):
        if b - a > max_gap_h * HOUR:
            break
        start = a
    if first - have[-1] > max_gap_h * HOUR:
        return []
    grid = np.arange(start // step * step + (step if start % step else 0), first, step)
    held = np.array([t for t in have if t >= start])

    def at(t: int) -> dict[str, np.ndarray]:
        with np.load(t_of[t]) as d:
            return {k: (np.asarray(d[k], dtype=np.float64)[nodes] * weights).sum(axis=1).astype(np.float32)
                    for k in ("u", "v", "level")}

    def fields_at(t: int, cache: dict) -> dict[str, np.ndarray]:
        k = int(np.searchsorted(held, t))
        if k < len(held) and held[k] == t:
            return cache.setdefault(t, at(t))
        a, b = int(held[k - 1]), int(held[k])
        fa, fb = cache.setdefault(a, at(a)), cache.setdefault(b, at(b))
        w = (t - a) / (b - a)
        return {n: (1 - w) * fa[n] + w * fb[n] for n in fa}

    add = None
    join, sea = m.edges_all.get("delta") or [], [e for n in ("open", *[k for k in m.edges_all if k not in ("open", "delta")])
                                                    for e in m.edges_all.get(n, [])]
    if outflow is not None and join and sea:
        from fdmr_plugins.fvcom import correct
        from fdmr_plugins.fvcom.flux import edge_flux, edge_normals

        c = SimpleNamespace(x=m.x, y=m.y, tri=m.tri, depth=m.depth)
        unit = correct.unit_outflow(c, join, sea)
        en = edge_normals(c, join)
        cache: dict = {}
        net = np.empty(len(grid))
        for i, t in enumerate(grid):
            f = fields_at(int(t), cache)
            net[i] = -edge_flux(c, en, f["u"], f["v"], f["level"]).sum()  # into the estuary from upstream, positive
            cache = {k: v for k, v in cache.items() if k >= t - max_gap_h * HOUR}
        noaa_net = correct.tidal_mean(net, 1.0 / step_h)
        add = np.interp(grid, outflow[0], outflow[1]) - noaa_net
        print(f"exchange: the archive's net flow from upstream {float(noaa_net.mean()):.0f} m3/s on average, the measured "
              f"outflow {float((noaa_net + add).mean()):.0f}: {float(add.mean()):+.0f} m3/s added on average", flush=True)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    cache = {}
    n = len(m.x)
    for d0 in range(int(grid[0]) // DAY * DAY, int(grid[-1]) + 1, DAY):
        k = np.flatnonzero((grid >= d0) & (grid < d0 + DAY))
        if not len(k):
            continue
        u, v, lev = [], [], []
        for i in k:
            f = fields_at(int(grid[i]), cache)
            du, dv = (add[i] * unit[0], add[i] * unit[1]) if add is not None else (0.0, 0.0)
            u.append(f["u"] + du)
            v.append(f["v"] + dv)
            lev.append(f["level"])
        cache = {t: f for t, f in cache.items() if t >= d0 + DAY - max_gap_h * HOUR}
        p = out_dir / f"{utc(d0)[:10]}.fdf"
        fdmr_py.write_field_file(str(p), m.reach, 2, n, 1, len(k), int(grid[k[0]]), step,
                                 [("u", "m/s", False, np.concatenate(u).tolist()), ("v", "m/s", False, np.concatenate(v).tolist()),
                                  ("level", "m", False, np.concatenate(lev).tolist())])
        paths.append(p)
    return paths


def salinity_check(m: Mesh, bays: list[dict], side: np.ndarray, ages: list[dict], days: int = 3) -> list[dict]:
    """Each bay's ocean share from its salinity over the last `days` (the
    bay's volume-weighted mean over the open sea's, river water taken as
    fresh), beside the parcels' share traced to the sea."""
    import fdmr_py

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    past = [d for d in m.entry["time"]["days"] if d < today][-days:]
    last = [m.pub / m.reach / f"{d}.quality.fdf" for d in past]
    last = [f for f in last if f.exists()]
    sal = []
    for f in last:
        _, _, n, _, steps, _, _, flds = fdmr_py.read_field_file(str(f))
        s = next((np.asarray(v, dtype=float).reshape(steps, n) for name, _, v in flds if name == "salinity"), None)
        if s is not None:
            sal.append(s)
    if not sal:
        return []
    s = np.nanmean(np.concatenate(sal), axis=0)
    open_nodes = np.unique(np.array(m.edges.get("open", []), dtype=np.int64).ravel())
    if not len(open_nodes):
        return []
    ocean = float(np.nanmean(s[open_nodes]))
    t = m.tri
    clon, clat = m.lon[t].mean(axis=1), m.lat[t].mean(axis=1)
    from fdmr_plugins.fvcom.mesh import tri_area

    vol = tri_area(m.x, m.y, t) * np.clip(m.depth[t].mean(axis=1), 0.0, None)
    by = {a["bay"]: a for a in ages}
    out = []
    for b in bays:
        mine = inside_polygon(clon, clat, b["polygon"]) & side
        if not mine.any():
            continue
        sb = float(np.nansum(s[t[mine]].mean(axis=1) * vol[mine]) / vol[mine].sum())
        r = {"bay": b["name"], "salinity": round(sb, 2), "open_sea_salinity": round(ocean, 2),
             "ocean_share_salinity": round(sb / ocean, 3) if ocean > 0 else None}
        if b["name"] in by:
            r["ocean_share_parcels"] = by[b["name"]]["from_sea"]
            r["older_than_record"] = by[b["name"]]["older_than_record"]
            if r["ocean_share_salinity"] is not None:
                r["misfit"] = round(r["ocean_share_salinity"] - r["ocean_share_parcels"], 3)
        out.append(r)
    return out


AREAS = 8  # fdmr_math::visits::AREAS: area 0 the estuary, 1 to 7 its bays
LUNAR_DAY_H = 24.84  # two periods of the M2 tide, 12.42 h each (ref:fischer1979)


def bay_masks(m: Mesh, side: np.ndarray, bays: list[dict]) -> np.ndarray:
    """Each triangle's bays as a bit mask (bit k + 1 for bay k, on the
    estuary's side only), the areas besides the estuary's own (`Run`)."""
    t = m.tri
    clon, clat = m.lon[t].mean(axis=1), m.lat[t].mean(axis=1)
    out = np.zeros(len(t), dtype=np.uint8)
    for k, b in enumerate(bays[:AREAS - 1]):
        out[inside_polygon(clon, clat, b["polygon"]) & side] |= np.uint8(1 << (k + 1))
    return out


def mouth_sides(region_dir: Path, lon: np.ndarray, lat: np.ndarray, x: np.ndarray, y: np.ndarray, tri: np.ndarray) -> tuple[str, np.ndarray] | None:
    """The mouth's name and each triangle's side of it (True inside: the
    estuary's), from exchange.toml [mouth], or None without one."""
    cfg = load(region_dir)
    if not cfg or "mouth" not in cfg:
        return None
    m = Mesh.from_arrays(x, y, lon, lat, tri)
    mo = cfg["mouth"]
    side = sides(m, m.lonlat_to_xy(*mo["line"][0]), m.lonlat_to_xy(*mo["line"][1]), m.lonlat_to_xy(*mo["inside"]))
    return mo.get("name", "the mouth"), side


def mouth_areas(region_dir: Path, lon: np.ndarray, lat: np.ndarray, x: np.ndarray, y: np.ndarray, tri: np.ndarray) -> dict | None:
    """The mouth and the bays a mesh reach publishes in its geometry (docs/format.md, `mouth`): the
    mouth's name, "1" for each triangle inside it (#114), and the bays' names with each triangle's
    bay, "1" for the first and "0" for none (#197), from exchange.toml; None without a mouth."""
    ms = mouth_sides(region_dir, lon, lat, x, y, tri)
    if not ms:
        return None
    out = {"name": ms[0], "inside": "".join("1" if f else "0" for f in ms[1])}
    bays = (load(region_dir) or {}).get("bays", [])[:AREAS - 1]
    if bays:
        masks = bay_masks(Mesh.from_arrays(x, y, lon, lat, tri), ms[1], bays)
        # Each triangle's first bay: the lowest bit above the estuary's own.
        first = np.zeros(len(masks), dtype=np.int64)
        for k in range(len(bays), 0, -1):
            first[(masks & (1 << k)) > 0] = k
        out["bays"] = {"names": [b["name"] for b in bays], "of": "".join(str(int(v)) for v in first)}
    return out


def seed_points(m: Mesh, side: np.ndarray, spacing_m: float):
    """Points on a square grid `spacing_m` apart over the estuary's side:
    (x, y, triangle, lon, lat)."""
    from fdmr_plugins.fvcom.mesh import Locator

    nodes = np.unique(m.tri[side])
    gx = np.arange(m.x[nodes].min(), m.x[nodes].max() + spacing_m, spacing_m)
    gy = np.arange(m.y[nodes].min(), m.y[nodes].max() + spacing_m, spacing_m)
    px, py = (v.ravel() for v in np.meshgrid(gx, gy))
    tri = Locator(m.x, m.y, m.tri).find(px, py)
    ok = tri >= 0
    ok[ok] = side[tri[ok]]
    px, py, tri = px[ok], py[ok], tri[ok]
    # Each point's lon and lat, linear within its triangle.
    i, j, k = m.tri[tri].T
    d = (m.y[j] - m.y[k]) * (m.x[i] - m.x[k]) + (m.x[k] - m.x[j]) * (m.y[i] - m.y[k])
    w1 = ((m.y[j] - m.y[k]) * (px - m.x[k]) + (m.x[k] - m.x[j]) * (py - m.y[k])) / d
    w2 = ((m.y[k] - m.y[i]) * (px - m.x[k]) + (m.x[i] - m.x[k]) * (py - m.y[k])) / d
    w3 = 1 - w1 - w2
    return px, py, tri, w1 * m.lon[i] + w2 * m.lon[j] + w3 * m.lon[k], w1 * m.lat[i] + w2 * m.lat[j] + w3 * m.lat[k]


def scales(v: dict[str, np.ndarray], t_end: float) -> dict:
    """Residence and exposure times of the parcels in `v` (`Run.visits`, one
    area), in days: those not yet left counted as staying longest, so a
    median among them is given as at least the run's length (`at_least`)."""
    n = len(v["tag"])
    if not n:
        return {"parcels": 0}
    done = np.isfinite(v["first_out"])
    res = np.where(done, v["first_out"] - v["first_in"], t_end - v["first_in"])
    exp = v["inside_s"]

    def q(x, p, censored=None):
        y = np.where(censored, np.inf, x) if censored is not None else x
        r = float(np.percentile(y, p, method="inverted_cdf"))
        return round(r / DAY, 2) if math.isfinite(r) else None

    out = {"parcels": n, "left": round(float(done.mean()), 3), "returned": round(float((v["returns"] > 0).mean()), 3),
           "still_inside": round(float(v["now"].mean()), 3), "in_the_water": round(float(v["open"].mean()), 3),
           "residence_days": {"p25": q(res, 25, ~done), "median": q(res, 50, ~done), "p75": q(res, 75, ~done),
                              "mean_at_least": round(float(res.mean()) / DAY, 2)},
           "exposure_days": {"p25": q(exp, 25), "median": q(exp, 50), "p75": q(exp, 75), "mean": round(float(exp.mean()) / DAY, 2)}}
    if exp.sum() > 0:
        out["return_coefficient"] = round(float(np.clip((exp.sum() - res.sum()) / exp.sum(), 0.0, 1.0)), 3)
    return out


def timescales(make_run, m: Mesh, ts: np.ndarray, side: np.ndarray, masks: np.ndarray, bays: list[dict], tides: list[dict],
               level: np.ndarray, cfg: dict, rng: np.random.Generator) -> dict:
    """The estuary's residence time, exposure time and return coefficient
    (fdmr_math::visits; issue #197), as maps: water released at high water
    on the estuary's side, on a grid (`spacing_m` apart, `per_point` parcels
    at each point), run on to the end of the record. Once at spring tide and
    once at neap: the ebbs (`tides`) whose tidal day (a lunar day, 24.84 h,
    centred on the ebb's start) has the largest and the smallest range of
    `level` at the mouth (hourly, at `ts`), among those that leave at least
    `min_days` of record after them. The range over a whole tidal day takes
    in both of its tides, so it follows the spring-neap cycle and not the
    day's two unequal tides."""
    spacing, per = float(cfg.get("spacing_m", 1500.0)), int(cfg.get("per_point", 8))
    t_end = float(ts[-1])
    when = [(r, int(datetime.strptime(r["ebb_start"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc).timestamp())) for r in tides
            if "tidal_range_m" in r]
    when = [(r, t) for r, t in when if t <= t_end - float(cfg.get("min_days", 5.0)) * DAY]
    half = 0.5 * LUNAR_DAY_H * HOUR
    day_range = {}
    for r, t in when:
        span = level[(ts >= t - half) & (ts <= t + half)]
        if len(span) >= LUNAR_DAY_H - 1:
            day_range[t] = round(float(np.nanmax(span) - np.nanmin(span)), 2)
    when = [(r, t) for r, t in when if t in day_range]
    if not when:
        return {"tides": [], "why": "no ebb leaves enough record after it"}
    spring = max(when, key=lambda w: day_range[w[1]])
    neap = min(when, key=lambda w: day_range[w[1]])
    px, py, tri, lon, lat = seed_points(m, side, spacing)
    out = []
    for name, (r, t0) in (("spring", spring), ("neap", neap)):
        t_start = time.time()
        p = make_run(float(t0), int(rng.integers(1 << 30)))
        seeded = np.zeros(len(px), dtype=np.int64)
        for k in range(len(px)):
            for _ in range(per):
                seeded[k] += bool(p.add(float(px[k]), float(py[k]), float(t0), k))
        p.step_to(t_end)
        v = p.visits(0)
        points = []
        for k in range(len(px)):
            mine = {key: a[v["tag"] == k] for key, a in v.items()}
            if not len(mine["tag"]):
                continue
            s = scales(mine, t_end)
            points.append([round(float(lon[k]), 5), round(float(lat[k]), 5), s["residence_days"]["median"],
                           s["exposure_days"]["median"], s.get("return_coefficient"), s["still_inside"]])
        by_bay = []
        for b, bay in enumerate(bays[:AREAS - 1]):
            in_bay = np.flatnonzero(masks[tri] & (1 << (b + 1)))
            if not len(in_bay):
                continue
            vb = p.visits(b + 1)
            keep = np.isin(vb["tag"], in_bay)
            v0 = np.isin(v["tag"], in_bay)
            by_bay.append({"bay": bay["name"], "points": int(len(in_bay)),
                           "in_the_bay": scales({key: a[keep] for key, a in vb.items()}, t_end),
                           "in_the_estuary": scales({key: a[v0] for key, a in v.items()}, t_end)})
        out.append({"tide": name, "release": utc(t0), "tidal_day_range_m": day_range[t0], "run_days": round((t_end - t0) / DAY, 2),
                    "parcels": int(seeded.sum()), "estuary": scales(v, t_end), "bays": by_bay, "points": points})
        print(f"exchange: time scales at {name} tide ({len(points)} points, {int(seeded.sum())} parcels) in "
              f"{time.time() - t_start:.0f} s", flush=True)
    return {"spacing_m": spacing, "per_point": per, "point_fields": ["lon", "lat", "residence_median_days",
            "exposure_median_days", "return_coefficient", "still_inside"], "tides": out}


def utc(t: float) -> str:
    return datetime.fromtimestamp(int(t), timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def run(cfg: dict, pub: Path, store_path: str | None = None, seed: int = 110, joined: dict[str, Path] | None = None,
        work: Path | None = None) -> dict:
    """Every part (the module's docstring) on the reach published in `pub`;
    the forward runs also joined to the reaches in `joined` (reach id:
    published folder) that exchange.toml `join` names (#161); the water's
    age over the archive the reach's runner keeps in `work` too (`history`,
    exchange.toml [age] `record_days`, #167)."""
    rng = np.random.default_rng(seed)
    m = Mesh(pub, cfg.get("reach"))
    join = [Mesh(p, r) for r, p in (joined or {}).items() if r in cfg.get("join", [])]
    m.as_sea(cfg.get("sea", ["open"]))
    mo = cfg["mouth"]
    a, b = m.lonlat_to_xy(*mo["line"][0]), m.lonlat_to_xy(*mo["line"][1])
    inside = m.lonlat_to_xy(*mo["inside"])
    side = sides(m, a, b, inside)
    ts, f = m.fields()
    pts = line_points(m, a, b)
    # The line's normal, pointing away from the estuary's side.
    nx, ny = -(b[1] - a[1]), b[0] - a[0]
    nn = math.hypot(nx, ny)
    normal = np.array([nx, ny]) / nn
    if (inside[0] - a[0]) * normal[0] + (inside[1] - a[1]) * normal[1] > 0:
        normal = -normal
    flow = line_flow(m, pts, f, normal)
    now = int(time.time())
    past = ts <= now
    level_node = int(np.argmin(np.hypot(m.x - (a[0] + b[0]) / 2, m.y - (a[1] + b[1]) / 2)))
    bays = cfg.get("bays", [])
    masks = bay_masks(m, side, bays)

    def alone(start, s):
        return Run(m, [], side, masks, start, s)

    def together(start, s):
        return Run(m, join, side, masks, start, s)

    t0 = time.time()
    rf = cfg.get("return", {})
    per_ebb, floods = rf.get("parcels_per_ebb", 1000), rf.get("floods", 3)
    # Joined, the same seeds again on the Bay alone, so the difference is the joined reaches' share of the water that returns.
    rf_seed = int(rng.integers(1 << 30)) if join else None
    tides = return_fraction(together if join else alone, ts[past], flow[past], pts, per_ebb, floods,
                            np.random.default_rng(rf_seed) if join else rng, level_node, f["level"][past])
    if join:
        only = return_fraction(alone, ts[past], flow[past], pts, per_ebb, floods, np.random.default_rng(rf_seed),
                               level_node, f["level"][past])
        by = {r["ebb_start"]: r["returned"] for r in only}
        for r in tides:
            if r["ebb_start"] in by:
                r["returned_alone"] = by[r["ebb_start"]]
    print(f"exchange: return fraction for {len(tides)} ebbs in {time.time() - t0:.0f} s", flush=True)
    t0 = time.time()
    tsc = timescales(together if join else alone, m, ts[past], side, masks, bays, tides, f["level"][past][:, level_node],
                     cfg.get("timescales", {}), rng)         if cfg.get("timescales") is not None else None
    if tsc is not None:
        print(f"exchange: time scales in {time.time() - t0:.0f} s", flush=True)
    if store_path and tides:
        add_drivers(cfg, tides, store_path)
    t0 = time.time()
    cc = cfg.get("catchment", {})
    back = cc.get("days", 7)
    catch = catchment(m, ts[past], flow[past], pts, cc.get("lags_h", [6, 12, 24]), cc.get("parcels_per_flood", 500), rng,
                      float(ts[past][-1]) - back * DAY)
    print(f"exchange: the flood's catchment over {catch.get('floods', 0)} floods in {time.time() - t0:.0f} s", flush=True)
    t0 = time.time()
    ac = cfg.get("age", {})
    before: list[Path] = []
    tmp = None
    if bays and work is not None and ac.get("record_days"):
        import tempfile

        # In the work dir, not /tmp (which can be held in memory): about 1.2 MB a day of record on the Bay (#167).
        tmp = tempfile.TemporaryDirectory(prefix="exchange-history-", dir=work)
        outflow = measured_outflow(cfg, store_path, float(ts[0]) - ac["record_days"] * DAY - 2 * DAY, float(ts[0]) + 2 * DAY)
        before = history(m, Path(work), Path(tmp.name), float(ac["record_days"]), float(ac.get("archive_step_h", 2.0)),
                         float(ac.get("max_gap_h", 12.0)), outflow)
        print(f"exchange: {len(before)} days of archive before the published days, in {time.time() - t0:.0f} s", flush=True)
    ages = age(m, ts[past], f["level"][past], side, bays, ac.get("parcels_per_bay", 500), rng, before) if bays else []
    if tmp is not None:
        tmp.cleanup()
    print(f"exchange: water age in {len(ages)} bays in {time.time() - t0:.0f} s", flush=True)
    sal = salinity_check(m, bays, side, ages) if bays else []
    out = {"built": utc(now), "reach": m.reach, "from": utc(ts[past][0]), "to": utc(ts[past][-1]),
           "mouth": {"line": mo["line"], "name": mo.get("name")}, "views": "depth mean", "joined": [j.reach for j in join],
           "tides": tides, "catchment": catch, "age": ages, "salinity_check": sal}
    if tsc is not None:
        out["timescales"] = tsc
    return out


def measured_outflow(cfg: dict, store_path: str | None, t0: float, t1: float) -> tuple[np.ndarray, np.ndarray] | None:
    """The measured daily outflow (exchange.toml [drivers] `outflow`) from
    t0 to t1: (times, m3/s), each day's value at its middle (CDEC stamps a
    daily value at the start of its day); None without a store or a record."""
    o = cfg.get("drivers", {}).get("outflow")
    if not (o and store_path):
        return None
    from fdmr_store import Store

    s = Store(store_path)
    v = [(x.t + DAY / 2, x.value) for x in s.values(o["source"], o["site"], o["parameter"], int(t0), int(t1) + 1, present=True)]
    s.close()
    if not v:
        return None
    return np.array([a for a, _ in v], dtype=float), np.array([b for _, b in v], dtype=float)


def add_drivers(cfg: dict, tides: list[dict], store_path: str) -> None:
    """Each tide's drivers beside its return fraction: the river outflow that
    day and the alongshore wind over the ebb (exchange.toml [drivers])."""
    from fdmr_store import Store

    d = cfg.get("drivers", {})
    s = Store(store_path)
    for r in tides:
        t0 = int(datetime.strptime(r["ebb_start"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc).timestamp())
        t1 = int(datetime.strptime(r["ebb_end"], "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc).timestamp())
        o = d.get("outflow")
        if o:
            v = [x.value for x in s.values(o["source"], o["site"], o["parameter"], t0 - 2 * DAY, t0 + 1, present=True)]
            if v:
                r["outflow_m3s"] = round(float(v[-1]), 1)
        w = d.get("wind")
        if w:
            sp = {x.t: x.value for x in s.values(w["source"], w["site"], "wind_speed", t0, t1 + 1, present=True)}
            dr = {x.t: x.value for x in s.values(w["source"], w["site"], "wind_direction", t0, t1 + 1, present=True)}
            both = [t for t in sp if t in dr]
            if both:
                a = math.radians(w["alongshore_deg"])
                # Toward the alongshore direction, positive: the wind blows from its direction.
                comp = [sp[t] * math.cos(math.radians(dr[t] + 180.0) - a) for t in both]
                r["alongshore_wind_ms"] = round(float(np.mean(comp)), 2)
    s.close()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("work", help="the mesh reach's work dir: its published/latest is read, exchange.json written")
    ap.add_argument("--store", help="the local store, for each tide's outflow and wind")
    ap.add_argument("--with-reach", action="append", default=[], metavar="ID=WORK_DIR",
                    help="a reach the forward runs join (exchange.toml `join`): its work dir, whose published/latest is read")
    args = ap.parse_args(argv)
    cfg = load(Path(args.region))
    if cfg is None:
        print("no exchange.toml in this region")
        return 0
    work = Path(args.work)
    pub = work / "published" / "latest"
    if not (pub / "reach.json").exists():
        print(f"nothing published in {pub}")
        return 1
    joined = {}
    for w in args.with_reach:
        rid, _, d = w.partition("=")
        p = Path(d) / "published" / "latest"
        if (p / "reach.json").exists():
            joined[rid] = p
        else:
            print(f"nothing published in {p}: the runs are on {cfg.get('reach', 'the reach')} alone", flush=True)
    out = run(cfg, pub, args.store, joined=joined, work=work)
    tmp = work / "exchange.json.tmp"
    tmp.write_text(json.dumps(out, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    tmp.replace(work / "exchange.json")
    print(f"wrote {work / 'exchange.json'}: {len(out['tides'])} tides", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
