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

    def parcels(self, start: float, seed: int = 7):
        """The compute engine's tracer on this mesh with its days loaded."""
        import fdmr_py

        handoff, hid = [], []
        for k, (name, es) in enumerate(sorted((n, e) for n, e in self.edges.items() if n != "open")):
            for a, b in es:
                handoff += [a, b]
                hid.append(k)
        p = fdmr_py.MeshParcels(self.x.tolist(), self.y.tolist(), self.depth.tolist(), self.tri.ravel().tolist(),
                                [int(v) for e in self.edges.get("open", []) for v in e], handoff, hid, float(start), seed, 1.0)
        if self.k is not None:
            p.set_node_diffusivity(self.k.tolist())
        for f in sorted(self.days):
            p.load_day(str(f))
        return p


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


def side_of(m: Mesh, side: np.ndarray, x: np.ndarray, y: np.ndarray, loc=None) -> np.ndarray:
    """1 on the estuary's side, 0 on the sea's, -1 off the mesh (gone)."""
    from fdmr_plugins.fvcom.mesh import Locator

    loc = loc or Locator(m.x, m.y, m.tri)
    out = np.full(len(x), -1)
    ok = np.isfinite(x)
    t = loc.find(x[ok], y[ok])
    out[np.flatnonzero(ok)[t >= 0]] = side[t[t >= 0]].astype(int)
    return out


def return_fraction(m: Mesh, ts: np.ndarray, flow: np.ndarray, pts, side: np.ndarray, per_ebb: int, floods: int,
                    rng: np.random.Generator, level_node: int | None = None, level: np.ndarray | None = None) -> list[dict]:
    """Each ebb's return fraction after 1..`floods` floods (the module's docstring)."""
    from fdmr_plugins.fvcom.mesh import Locator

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
    p = m.parcels(float(ts[0]), seed=int(rng.integers(1 << 30)))
    owner = []
    for k, (e, _) in enumerate(plan):
        for x, y, t in seed_line(flow[e[0]:e[1]], ts[e[0]:e[1]], pts, per_ebb, rng):
            if p.add_parcel(x, y, t, 0):
                owner.append(k)
    owner = np.array(owner)
    samples = sorted({float(ts[f[1] - 1]) + HOUR for _, after in plan for f in after})
    got: dict[float, np.ndarray] = {}
    loc = Locator(m.x, m.y, m.tri)
    for tt in samples:
        p.step_to(min(tt, float(ts[-1])))
        st = p.states()
        got[tt] = side_of(m, side, np.array([s[0] for s in st]), np.array([s[1] for s in st]), loc)
    out = []
    for k, (e, after) in enumerate(plan):
        mine = owner == k
        if not mine.any():
            continue
        r = {"ebb_start": utc(ts[e[0]]), "ebb_end": utc(ts[e[1] - 1] + HOUR), "ebb_volume_m3": round(float(total[e[0]:e[1]].sum() * HOUR)),
             "parcels": int(mine.sum()),
             "returned": [round(float((got[float(ts[f[1] - 1]) + HOUR][mine] == 1).mean()), 3) for f in after]}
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


def age(m: Mesh, ts: np.ndarray, level: np.ndarray, side: np.ndarray, bays: list[dict], per_bay: int, rng: np.random.Generator) -> list[dict]:
    """Each bay's water, seeded by volume at the last hour held, traced back
    to where it entered the mesh (the module's docstring)."""
    from fdmr_plugins.fvcom.mesh import tri_area

    t_end = float(ts[-1])
    t = m.tri
    area = tri_area(m.x, m.y, t)
    h = np.clip(m.depth[t].mean(axis=1) + level[-1][t].mean(axis=1), 0.0, None)
    clon, clat = m.lon[t].mean(axis=1), m.lat[t].mean(axis=1)
    out = []
    p = m.parcels(float(ts[0]), seed=int(rng.integers(1 << 30)))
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
    p.step_back_to(float(ts[0]))
    st = p.states()
    fate = np.array([s[2] for s in st])
    left = np.array([s[3] for s in st])
    for k, b in enumerate(bays):
        mine = owner == k
        if not mine.any():
            continue
        sea = mine & (fate == 0)
        r = {"bay": b["name"], "parcels": int(mine.sum()), "record_days": round((t_end - float(ts[0])) / DAY, 1),
             "from_sea": round(float(sea.sum() / mine.sum()), 3),
             "from_other_reach": round(float((mine & (fate > 0)).sum() / mine.sum()), 3),
             "older_than_record": round(float((mine & (fate == -1)).sum() / mine.sum()), 3)}
        if sea.any():
            ages = (t_end - left[sea]) / DAY
            r["age_from_sea_days"] = {"median": round(float(np.median(ages)), 2), "p25": round(float(np.percentile(ages, 25)), 2),
                                      "p75": round(float(np.percentile(ages, 75)), 2)}
        out.append(r)
    return out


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


def utc(t: float) -> str:
    return datetime.fromtimestamp(int(t), timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def run(cfg: dict, pub: Path, store_path: str | None = None, seed: int = 110) -> dict:
    """Every part (the module's docstring) on the reach published in `pub`."""
    rng = np.random.default_rng(seed)
    m = Mesh(pub, cfg.get("reach"))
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
    t0 = time.time()
    rf = cfg.get("return", {})
    tides = return_fraction(m, ts[past], flow[past], pts, side, rf.get("parcels_per_ebb", 1000), rf.get("floods", 3), rng,
                            level_node, f["level"][past])
    print(f"exchange: return fraction for {len(tides)} ebbs in {time.time() - t0:.0f} s", flush=True)
    if store_path and tides:
        add_drivers(cfg, tides, store_path)
    t0 = time.time()
    cc = cfg.get("catchment", {})
    back = cc.get("days", 7)
    catch = catchment(m, ts[past], flow[past], pts, cc.get("lags_h", [6, 12, 24]), cc.get("parcels_per_flood", 500), rng,
                      float(ts[past][-1]) - back * DAY)
    print(f"exchange: the flood's catchment over {catch.get('floods', 0)} floods in {time.time() - t0:.0f} s", flush=True)
    t0 = time.time()
    bays = cfg.get("bays", [])
    ages = age(m, ts[past], f["level"][past], side, bays, cfg.get("age", {}).get("parcels_per_bay", 500), rng) if bays else []
    print(f"exchange: water age in {len(ages)} bays in {time.time() - t0:.0f} s", flush=True)
    sal = salinity_check(m, bays, side, ages) if bays else []
    return {"built": utc(now), "reach": m.reach, "from": utc(ts[past][0]), "to": utc(ts[past][-1]),
            "mouth": {"line": mo["line"], "name": mo.get("name")}, "views": "depth mean",
            "tides": tides, "catchment": catch, "age": ages, "salinity_check": sal}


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
    out = run(cfg, pub, args.store)
    tmp = work / "exchange.json.tmp"
    tmp.write_text(json.dumps(out, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    tmp.replace(work / "exchange.json")
    print(f"wrote {work / 'exchange.json'}: {len(out['tides'])} tides", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
