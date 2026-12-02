"""Tidal marsh and flats beside the Bay mesh as storage (#134): each area the
coverage audit found no reach carries, its ground the tide reaches from the
mesh's water, cut into units by the mouth on the mesh each part fills
through, each unit's water against level (`fdmr_math::tidal_storage`).

For each area of `regions/<id>/marsh.toml` (the audit's marsh and flats,
`uncovered_water.json`, of at least `min_km2`):

1. its outline, OpenStreetMap's (ref:osm, `fdmr_adapters.osm.outline_api`);
2. the ground over its box and `margin_m` about it, USGS 3DEP's bare earth
   (ref:usgs3dep_image) on 3.3 m cells (`fdmr_runner.ground_build`), and the
   cells under the Bay mesh's triangles, each its nearest node's;
3. the tide's reach: from the mesh's water, cell to neighbouring cell
   (4-connected) wherever the ground is below the reach level, on cells of
   `pool_cells` by `pool_cells` of the ground's, each its highest (so a
   levee's crest a few metres wide still stands across the way); each cell
   reached takes the mesh node the way began at (the nearest way, in cells);
4. the area's cells the tide reaches whose ground (the median of their 3.3 m
   cells) stands in the band the tide works a marsh plain or a flat over: a
   marsh's at or above mean sea level, a flat's at or above mean lower low
   water, at the area's nearest station. Ground well below it inside a
   marsh is land subsided behind a levee (a managed wetland, a farmed
   island: a land unit, #128), which 3DEP's bare earth shows open to the
   tide where gates and culverts pass through its levees; or a pond or a
   creek whose surface 3DEP flattened as flown;
5. those cells, by the node they fill from: nodes
   nearer than `group_m` to one serving more are one unit, at that node;
6. each unit's water against level from its ground's 3.3 m cells, every
   5 cm from its lowest ground to the reach level, on NAVD88; its prism
   between mean lower low and mean higher high water at the area's nearest
   station.

    python -m fdmr_runner.marsh_build REGION_DIR --bay-geometry GEOMETRY.json [--work DIR] [--only OSM ...]

Writes `regions/<id>/marsh_storage.json`.
"""

from __future__ import annotations

import argparse
import json
import math
import tomllib
from datetime import date
from pathlib import Path

import numpy as np

from fdmr_plugins.flooded import Ground, metres_per_lon

STEP_M = 0.05  # m: the table's rows


def inside_edges(ground: Ground, lines: list) -> np.ndarray:
    """The ground cells inside an area whose edges are `lines` of (lon, lat),
    in any order and unjoined (an OpenStreetMap relation's member ways): a
    cell is inside where a ray from its centre crosses the edges an odd
    number of times."""
    rows, cols = ground.z.shape
    lat = ground.north - (np.arange(rows) + 0.5) * ground.dlat
    segs = [np.asarray(ln, dtype=float) for ln in lines if len(ln) >= 2]
    if not segs:
        return np.zeros((rows, cols), dtype=bool)
    a = np.concatenate([s[:-1] for s in segs])
    b = np.concatenate([s[1:] for s in segs])
    out = np.zeros((rows, cols), dtype=bool)
    for r in range(rows):
        yy = lat[r]
        cross = (a[:, 1] > yy) != (b[:, 1] > yy)
        if not cross.any():
            continue
        xs = np.sort(a[cross, 0] + (yy - a[cross, 1]) * (b[cross, 0] - a[cross, 0]) / (b[cross, 1] - a[cross, 1]))
        c = (xs - ground.west) / ground.dlon - 0.5
        for x0, x1 in zip(c[0::2], c[1::2]):
            i0, i1 = max(int(np.ceil(x0)), 0), min(int(np.floor(x1)), cols - 1)
            if i1 >= i0:
                out[r, i0:i1 + 1] = True
    return out


def mesh_cells(ground: Ground, geom: dict) -> np.ndarray:
    """Per ground cell, the Bay mesh's node nearest it where the cell's centre
    lies in one of the mesh's triangles, else -1."""
    rows, cols = ground.z.shape
    lon, lat = np.asarray(geom["lon"], float), np.asarray(geom["lat"], float)
    tri = np.asarray(geom["triangles"], dtype=int).reshape(-1, 3)
    w, n = ground.west, ground.north
    e, s = w + cols * ground.dlon, n - rows * ground.dlat
    out = np.full((rows, cols), -1, dtype=int)
    tx, ty = lon[tri], lat[tri]
    near = (tx.max(1) >= w) & (tx.min(1) <= e) & (ty.max(1) >= s) & (ty.min(1) <= n)
    for t in np.flatnonzero(near):
        x, y = tx[t], ty[t]
        c0 = max(int((x.min() - w) / ground.dlon), 0)
        c1 = min(int((x.max() - w) / ground.dlon) + 1, cols)
        r0 = max(int((n - y.max()) / ground.dlat), 0)
        r1 = min(int((n - y.min()) / ground.dlat) + 1, rows)
        if c1 <= c0 or r1 <= r0:
            continue
        cx = w + (np.arange(c0, c1) + 0.5) * ground.dlon
        cy = n - (np.arange(r0, r1) + 0.5) * ground.dlat
        px, py = np.meshgrid(cx, cy)
        d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if d == 0:
            continue
        l1 = ((y[1] - y[2]) * (px - x[2]) + (x[2] - x[1]) * (py - y[2])) / d
        l2 = ((y[2] - y[0]) * (px - x[2]) + (x[0] - x[2]) * (py - y[2])) / d
        l3 = 1.0 - l1 - l2
        inn = (l1 >= 0) & (l2 >= 0) & (l3 >= 0)
        if not inn.any():
            continue
        best = np.argmax(np.stack([l1, l2, l3]), axis=0)
        sub = out[r0:r1, c0:c1]
        sub[inn] = tri[t][best[inn]]
    return out


def pooled(a: np.ndarray, k: int, how) -> np.ndarray:
    """`a` on cells of k by k of its own (its edge rows and columns that do not fill one left out)."""
    r, c = (a.shape[0] // k) * k, (a.shape[1] // k) * k
    return how(how(a[:r, :c].reshape(r // k, k, c // k, k), axis=3), axis=1)


def reach(passable: np.ndarray, seeds: np.ndarray) -> np.ndarray:
    """From the seeded cells (a node's number, -1 none), the nearest way in
    cells through passable ones (breadth first, 4-connected): each cell
    reached takes the node its way began at; -1 where none reaches."""
    from collections import deque

    rows, cols = passable.shape
    lab = seeds.ravel().copy()
    ok = passable.ravel()
    q = deque(np.flatnonzero(lab >= 0).tolist())
    while q:
        c = q.popleft()
        r, k = divmod(c, cols)
        for nb, inside in ((c - cols, r > 0), (c + cols, r < rows - 1), (c - 1, k > 0), (c + 1, k < cols - 1)):
            if inside and lab[nb] < 0 and ok[nb]:
                lab[nb] = lab[c]
                q.append(nb)
    return lab.reshape(rows, cols)


def table(z: np.ndarray, cell_m2: float, top: float) -> tuple[list, list]:
    """Water against level over ground cells `z` (m), every STEP_M from the lowest to `top`."""
    z = np.sort(z[np.isfinite(z)])
    low = float(z[0]) if len(z) else top
    n = max(1, int(math.ceil((top - low) / STEP_M)))
    levels = [round(min(low + STEP_M * k, top), 3) for k in range(n + 1)]
    levels = sorted(set(levels))
    if len(levels) < 2:
        levels = [low, low + STEP_M]
    cum = np.concatenate([[0.0], np.cumsum(z)])
    vols = []
    for lv in levels:
        k = int(np.searchsorted(z, lv))
        vols.append(round(float((lv * k - cum[k]) * cell_m2), 1))
    return levels, vols


def nearest_station(stations: list, lon: float, lat: float) -> dict:
    kx = metres_per_lon(lat)
    return min(stations, key=lambda s: math.hypot((s["lon"] - lon) * kx, (s["lat"] - lat) * 111_000.0))


def build_area(area: dict, cfg: dict, geom: dict, stations: list, get_outline, get_ground) -> dict:
    """One area's units, or why it has none."""
    from fdmr_runner.ground_build import CELL_DEG  # noqa: F401  (the ground's cell, as the ground blocks')

    try:
        lines = get_outline(area["osm"])
    except RuntimeError as e:  # Overpass busy: the area is left for a run after
        return {"osm": area["osm"], "kind": area["kind"], "area_km2": round(area["area_m2"] / 1e6, 3),
                "skipped": f"its outline was not fetched ({e}); run again"}
    if not lines:
        return {"osm": area["osm"], "kind": area["kind"], "area_km2": round(area["area_m2"] / 1e6, 3),
                "skipped": "no outline"}
    pts = np.array([p for ln in lines for p in ln], dtype=float)
    lat0 = float(pts[:, 1].mean())
    kx = metres_per_lon(lat0)
    m = cfg["margin_m"]
    box = (pts[:, 0].min() - m / kx, pts[:, 1].min() - m / 111_000.0,
           pts[:, 0].max() + m / kx, pts[:, 1].max() + m / 111_000.0)
    st = nearest_station(stations, float(pts[:, 0].mean()), lat0)
    top = st["mhhw"] + cfg["reach_above_mhhw_m"]
    ground = get_ground(box)
    k = int(cfg["pool_cells"])
    inside = inside_edges(ground, lines)
    node = mesh_cells(ground, geom)
    z = np.where(np.isfinite(ground.z), ground.z, np.inf)
    zmax = pooled(z, k, np.max)
    wet = pooled(node >= 0, k, np.any)
    seed = np.where(wet, pooled(node, k, np.max), -1)
    lab = reach((zmax < top) | wet, seed)
    inside_c = pooled(inside, k, np.any)
    zmed = pooled(np.where(np.isfinite(ground.z), ground.z, np.nan), k, np.nanmedian)
    floor = st["msl"] if area["kind"].rstrip("s") == "marsh" else st["mllw"]
    reached = inside_c & (lab >= 0) & ~wet
    tidal = reached & (zmed >= floor)
    rec = {"osm": area["osm"], "kind": area["kind"], "area_km2": round(area["area_m2"] / 1e6, 3),
           "station": f"NOAA {st['id']} {st['name']}", "mhhw_m": st["mhhw"], "mllw_m": st["mllw"], "msl_m": st["msl"],
           "reach_level_m": round(top, 3), "floor_m": floor,
           "reached_km2": round(float(reached.sum()) * k * k * (ground.dlon * kx) * (ground.dlat * 111_000.0) / 1e6, 3),
           "below_floor_ground_m": (round(float(np.nanmedian(zmed[reached & ~tidal])), 2)
                                    if (reached & ~tidal).any() else None)}
    if not tidal.any():
        rec["skipped"] = "the tide reaches none of it from the mesh's water"
        return rec
    # Units: each node serving ground, at the node serving most within group_m.
    nodes, counts = np.unique(lab[tidal], return_counts=True)
    order = np.argsort(-counts)
    lon, lat = np.asarray(geom["lon"], float), np.asarray(geom["lat"], float)
    mouth_of: dict = {}
    mouths: list = []
    for i in order:
        nd = int(nodes[i])
        near = [mo for mo in mouths
                if math.hypot((lon[mo] - lon[nd]) * kx, (lat[mo] - lat[nd]) * 111_000.0) <= cfg["group_m"]]
        mouth_of[nd] = near[0] if near else nd
        if not near:
            mouths.append(nd)
    cell_m2 = (ground.dlon * kx) * (ground.dlat * 111_000.0)
    rows, cols = zmax.shape
    units = []
    for mo in mouths:
        mine = tidal & np.isin(lab, [nd for nd, to in mouth_of.items() if to == mo])
        fine = np.repeat(np.repeat(mine, k, axis=0), k, axis=1)
        fine &= inside[:rows * k, :cols * k]
        zz = ground.z[:rows * k, :cols * k][fine]
        if np.isfinite(zz).sum() < 10:
            continue
        levels, vols = table(zz, cell_m2, top)
        vol = lambda lv: float(np.interp(lv, levels, vols, left=0.0))  # noqa: E731
        units.append({
            "mouth": [round(float(lon[mo]), 6), round(float(lat[mo]), 6)], "mouth_node_built": mo,
            "area_km2": round(float(np.isfinite(zz).sum() * cell_m2 / 1e6), 4),
            "ground_m": [round(float(np.nanpercentile(zz, q)), 2) for q in (5, 50, 95)],
            "prism_m3": round(vol(st["mhhw"]) - vol(st["mllw"])),
            "levels": levels, "volumes": vols})
    rec["tidal_km2"] = round(float(sum(u["area_km2"] for u in units)), 3)
    rec["units"] = units
    return rec


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region", type=Path)
    ap.add_argument("--bay-geometry", type=Path, required=True, help="a published cycle's geometry/bay.json")
    ap.add_argument("--work", type=Path, help="where 3DEP's tiles are kept between runs")
    ap.add_argument("--only", nargs="*", help="these areas (OpenStreetMap elements) alone")
    a = ap.parse_args(argv)
    from fdmr_adapters import osm
    from fdmr_runner.ground_build import ground_grid

    cfg = tomllib.loads((a.region / "marsh.toml").read_text(encoding="utf-8"))
    audit = json.loads((a.region / cfg["from"]).read_text(encoding="utf-8"))
    geom = json.loads(a.bay_geometry.read_text(encoding="utf-8"))
    kinds = {k.rstrip("s") for k in cfg["kinds"]}
    areas = [u for u in audit["uncovered"] if u["kind"].rstrip("s") in kinds
             and u["area_m2"] >= 1e6 * cfg["min_km2"][u["kind"].rstrip("s")]]
    if a.only:
        areas = [u for u in areas if u["osm"] in set(a.only)]
    tiles = a.work / "tiles" if a.work else None

    def outline(e: str) -> list:
        """An area's outline, kept in the work folder between runs."""
        kept = a.work / "outlines" / (e.replace("/", "_") + ".json") if a.work else None
        if kept is not None and kept.exists():
            return json.loads(kept.read_text(encoding="utf-8"))
        try:
            lines = osm.outline_api(e)  # OpenStreetMap's own API: Overpass turns a long run away when busy
        except Exception:  # noqa: BLE001  the API down: Overpass instead
            lines = osm.outlines([e])
        if kept is not None:
            kept.parent.mkdir(parents=True, exist_ok=True)
            kept.write_text(json.dumps(lines), encoding="utf-8")
        return lines

    out = []
    for i, area in enumerate(areas):
        rec = build_area(area, cfg, geom, cfg["station"], outline, lambda box: ground_grid(box, tiles=tiles))
        out.append(rec)
        why = f"{rec['skipped']}; " if rec.get("skipped") else ""
        print(f"{i + 1}/{len(areas)} {area['osm']}: {why}{len(rec.get('units', []))} units, "
              f"{rec.get('tidal_km2', 0)} of {rec['area_km2']} km2 tidal", flush=True)
    units = [u for r in out for u in r.get("units", [])]
    doc = {
        "about": "Tidal marsh and flats beside the Bay mesh as storage (#134), built by fdmr_runner.marsh_build on "
                 f"{date.today().isoformat()} from the coverage audit's areas (uncovered_water.json, OpenStreetMap's "
                 "outlines, ref:osm), USGS 3DEP's bare earth (ref:usgs3dep_image), the Bay mesh of "
                 f"{a.bay_geometry.name} and NOAA's tidal datums (ref:noaa_coops_mdapi). Levels m NAVD88, volumes m3.",
        "attribution": osm.ATTRIBUTION, "datum": "NAVD88", "reach_m": cfg["reach_m"],
        "units": len(units), "tidal_km2": round(sum(u["area_km2"] for u in units), 2),
        "prism_m3": round(sum(u["prism_m3"] for u in units)), "areas": out,
    }
    (a.region / "marsh_storage.json").write_text(json.dumps(doc, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({k: doc[k] for k in ("units", "tidal_km2", "prism_m3")}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
