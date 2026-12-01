"""Rivers carried into the network as channels of our own solver (#175):
the river between the gauge a network's inflow is measured at and the node
it is put in at, so the flood wave travels the river and spreads over its
floodplain before it reaches the network.

DWR's Delta grid puts the Cosumnes' flow at Michigan Bar into the network at
node 446, 56 km downstream of the gauge, at once: in March 2024 our level at
Benson's Ferry peaked an hour and a half after Michigan Bar did, two days
before the gauge (tools/validation/flooded_ground/README.md, #175).

From the region's river_channels.toml, for each river:

- **The line.** The region's reach line (`regions/<id>/<reach>.json`, NHDPlus
  through NLDI), from `from_m` along it to its end at the network's node, in
  reaches between its `gauges` (each a node, its level read against the
  gauge's).
- **Its sections.** A computational point every `dx_m` along it. At each, a
  transect square to the line is sampled every `step_m` out to `half_m` on
  each side on USGS 3DEP's bare earth (fdmr_adapters.usgs3dep). The bed is
  the lowest ground within NEAR_M of the line. At each level, the section is
  the ground below it joined to the bed along the transect: the channel,
  then its floodplain once the level is over the banks, never ground behind
  a bank still above the level. Ground nearer another river's line, or
  nearer another point of this river, is not this point's (the floodplain
  is shared out, not counted twice). Above the table the section rises as
  walls (fdmr_plugins.tidal_network).
- **Manning's n**, one value over the river, with its source.

The result, `regions/<id>/river_channels/<reach>.json`, is read by
`load` and put in a network by `fdmr_plugins.tidal_network.add_river`.

    python -m fdmr_runner.river_channels REGION_DIR [--grid SHAPEFILE_PREFIX] [--work DIR]

--grid adds DWR's channel lines (the region's dsm2.toml `grid`) to the
other rivers' lines, but those ending at the river's own node.
"""

from __future__ import annotations

import argparse
import json
import math
import tomllib
from datetime import date
from pathlib import Path

import numpy as np

import fdmr_geo

NEAR_M = 60.0  # m: the bed is the lowest ground this near the line (FDMR's choice: NHDPlus lines lie within a few tens of metres of the low-flow channel here)
FLAT_M = 0.01  # m: ground within this of the bed is level with it (3DEP's flattened water is level to the centimetre)
LEVELS = 30  # rows in a section's table (FDMR's choice: about 0.4 m apart over 12 m)
CHUNK = 1000  # the ground's cells a side asked for at once (fdmr_adapters.usgs3dep asks in tiles of its own too)
CELL_DEG = 0.00003  # the ground's cells, degrees of latitude (about 3.3 m: a levee's crest reads within 0.05 m of 3DEP's at 1 m, fdmr_runner.ground_build)


def config(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "river_channels.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def _xy(lon, lat, lat0: float):
    return fdmr_geo.xy(np.asarray(lon, float), np.asarray(lat, float), lat0)


def _nearest(px: np.ndarray, py: np.ndarray, line_xy: np.ndarray) -> tuple:
    """Each point's distance to a polyline (x, y in m) and the distance along it of its nearest point."""
    seg = np.diff(line_xy, axis=0)
    lens = np.hypot(seg[:, 0], seg[:, 1])
    start = np.concatenate([[0.0], np.cumsum(lens)])
    best = np.full(px.shape, np.inf)
    at = np.zeros(px.shape)
    for k in range(len(seg)):
        ln = max(lens[k], 1e-9)
        f = np.clip(((px - line_xy[k, 0]) * seg[k, 0] + (py - line_xy[k, 1]) * seg[k, 1]) / (ln * ln), 0.0, 1.0)
        d = np.hypot(line_xy[k, 0] + f * seg[k, 0] - px, line_xy[k, 1] + f * seg[k, 1] - py)
        closer = d < best
        best = np.where(closer, d, best)
        at = np.where(closer, start[k] + f * lens[k], at)
    return best, at


def section(off: np.ndarray, z: np.ndarray, own: np.ndarray, depth: float, levels: int = LEVELS) -> dict | None:
    """A point's section from its transect: offsets (m, 0 on the line), ground
    (m) and whether each sample is this point's ground. The bed is the lowest
    own ground within NEAR_M of the line; at each level from the bed to
    `depth` above it, the width is the run of own ground below the level
    joined to the bed along the transect (each sample a strip of the
    spacing, a strip partly under water counted in part) and the wetted
    perimeter the ground's length along that run."""
    ok = own & np.isfinite(z)
    near = np.where(ok & (np.abs(off) <= NEAR_M))[0]
    if len(near) == 0:
        return None
    i0 = int(near[np.argmin(z[near])])
    bed = float(z[i0])
    step = float(np.median(np.diff(off)))
    zf = np.where(ok, z, bed)
    dz = np.abs(np.gradient(zf, step))  # ground's slope across the transect
    slant = np.sqrt(1.0 + dz**2)  # ground length per unit width
    zs, ws, ps = [], [], []
    lo = hi = i0
    for lv in bed + np.linspace(0.0, depth, levels):
        lo = i0
        while lo > 0 and ok[lo - 1] and z[lo - 1] < lv:
            lo -= 1
        hi = i0
        while hi < len(z) - 1 and ok[hi + 1] and z[hi + 1] < lv:
            hi += 1
        run = slice(lo, hi + 1)
        part = np.clip((lv - z[run]) / np.maximum(dz[run] * step, 1e-6) + 0.5, 0.0, 1.0) if lv > bed else np.zeros(hi - lo + 1)
        w = float(np.sum(part) * step)
        zs.append(round(float(lv), 3))
        ws.append(round(w, 2))
        ps.append(round(max(float(np.sum(part * slant[run]) * step), w), 2))
    # A table starts at the bed with no width; the first level above it holds the lowest strip.
    # How wide the ground lies level at the bed (within FLAT_M): 3DEP flattens water to its surface where it
    # was flown, so a wide level bed is water, its channel below unknown.
    a = b = i0
    while a > 0 and ok[a - 1] and abs(z[a - 1] - bed) <= FLAT_M:
        a -= 1
    while b < len(z) - 1 and ok[b + 1] and abs(z[b + 1] - bed) <= FLAT_M:
        b += 1
    return {"bed": round(bed, 3), "z": zs, "w": ws, "p": ps, "edge": bool(lo == 0 or hi == len(z) - 1),
            "level_m": round((b - a + 1) * step, 1)}


def build(region_dir: Path, river: dict, ground_fn, others: list, log=print) -> dict:
    """One river's channel: its points' sections along its reach line.
    `ground_fn(box, (dlon, dlat))` gives the ground over a box (asked for in
    chunks, only those the transects reach); `others` are
    other rivers' lines [(lon, lat)], whose nearer ground is theirs."""
    reach = json.loads((Path(region_dir) / f"{river['reach']}.json").read_text(encoding="utf-8"))
    line = [tuple(p[:2]) for p in reach["coords"]]
    s = np.array(fdmr_geo.along(line))
    start, length = float(river.get("from_m", 0.0)), float(s[-1])
    dx, half, step, depth = float(river["dx_m"]), float(river["half_m"]), float(river["step_m"]), float(river["depth_m"])
    lat0 = float(np.mean([p[1] for p in line]))
    lx, ly = _xy([p[0] for p in line], [p[1] for p in line], lat0)
    lxy = np.column_stack([lx, ly])
    oxy = [np.column_stack(_xy([p[0] for p in o], [p[1] for p in o], lat0)) for o in others if len(o) > 1]
    # Reaches between the river's gauges (`gauges`, by name, at their chainage in the reach line's file):
    # each gauge is a node of the network, so its level can be read against the gauge's.
    stops = [(g, float(reach["gauges_m"][g])) for g in river.get("gauges", [])]
    stops = sorted(((g, m) for g, m in stops if start < m < length), key=lambda x: x[1])
    bounds = [start] + [m for _, m in stops] + [length]
    pieces = [np.linspace(a, b, max(2, int(math.ceil((b - a) / dx)) + 1)) for a, b in zip(bounds, bounds[1:])]
    ats = np.unique(np.round(np.concatenate(pieces), 1))
    # The ground over the river's box, padded by the transects' reach.
    pad_lat = (half + 200.0) / fdmr_geo.M_PER_DEG
    pad_lon = pad_lat / math.cos(math.radians(lat0))
    w, e = min(p[0] for p in line) - pad_lon, max(p[0] for p in line) + pad_lon
    so, no = min(p[1] for p in line) - pad_lat, max(p[1] for p in line) + pad_lat
    dlat = CELL_DEG
    dlon = CELL_DEG / math.cos(math.radians(lat0))
    cols, rows = int(math.ceil((e - w) / dlon)), int(math.ceil((no - so) / dlat))
    # Only the chunks of the box the transects reach are asked for (the river crosses its box on a slant).
    z = np.full((rows, cols), np.nan, dtype=np.float32)
    reach_m = half + 200.0
    for r0 in range(0, rows, CHUNK):
        for c0 in range(0, cols, CHUNK):
            r1, c1 = min(r0 + CHUNK, rows), min(c0 + CHUNK, cols)
            cx, cy = _xy(w + (c0 + c1) / 2 * dlon, no - (r0 + r1) / 2 * dlat, lat0)
            radius = 0.5 * math.hypot((c1 - c0) * dlon * fdmr_geo.M_PER_DEG * math.cos(math.radians(lat0)), (r1 - r0) * dlat * fdmr_geo.M_PER_DEG)
            if _nearest(np.array([cx]), np.array([cy]), lxy)[0][0] > reach_m + radius:
                continue
            box = (w + c0 * dlon, no - r1 * dlat, w + c1 * dlon, no - r0 * dlat)
            z[r0:r1, c0:c1] = np.asarray(ground_fn(box, (dlon, dlat)), dtype=np.float32)
    from scipy.ndimage import map_coordinates

    points = []
    for at in ats:
        # The transect: square to the line's direction over 400 m about the point.
        f, b = min(at + 200.0, length), max(at - 200.0, 0.0)
        px, py = np.interp(at, s, lx), np.interp(at, s, ly)
        t = np.array([np.interp(f, s, lx) - np.interp(b, s, lx), np.interp(f, s, ly) - np.interp(b, s, ly)])
        t /= np.hypot(*t)
        nrm = np.array([-t[1], t[0]])
        off = np.arange(-half, half + 1e-9, step)
        qx, qy = px + off * nrm[0], py + off * nrm[1]
        qlon = qx / (fdmr_geo.M_PER_DEG * math.cos(math.radians(lat0)))
        qlat = qy / fdmr_geo.M_PER_DEG
        g = map_coordinates(z, [(no - qlat) / dlat - 0.5, (qlon - w) / dlon - 0.5], order=1, mode="constant", cval=np.nan)
        # This point's ground: nearer this line than any other river's, and nearest this line within dx/2 of the point.
        d_own, a_own = _nearest(qx, qy, lxy)
        own = np.abs(a_own - at) <= dx / 2 + 1e-6
        for o in oxy:
            d_o, _ = _nearest(qx, qy, o)
            own &= d_own <= d_o
        sec = section(off, g, own, depth)
        if sec is None:
            raise ValueError(f"{river['reach']}: no ground near the line at {at:.0f} m")
        points.append({"at_m": round(float(at - start), 1), **sec})
    at_of = {p["at_m"]: p for p in points}
    reaches = []
    for piece, name in zip(pieces, [g for g, _ in stops] + [None]):
        b0, b1 = float(piece[0]), float(piece[-1])
        reaches.append({"to": name, "length_m": round(b1 - b0, 1),
                        "points": [at_of[round(float(round(x, 1) - start), 1)] for x in piece]})
    edges = [p["at_m"] for p in points if p["edge"]]
    beds = [p["bed"] for p in points]
    assumptions = [
        f"{river['reach']}: {len(points)} sections about every {dx:.0f} m over {(length - start) / 1000:.1f} km from its "
        f"line's {start:.0f} m to node {river['node']}, from USGS 3DEP (ref:usgs3dep_image): at each level the ground "
        f"below it joined to the bed along a transect of {2 * half:.0f} m, shared out with other rivers and points",
        f"{river['reach']}: bed {beds[0]:.1f} m at its head to {beds[-1]:.1f} m at node {river['node']}, the lowest ground "
        f"within {NEAR_M:.0f} m of the line (3DEP reads a river's water surface where it was flown, not its bed)",
        f"{river['reach']}: {len(edges)} sections reach their transect's end below {depth:.0f} m over their bed"
        + (f" (at {', '.join(f'{e / 1000:.0f}' for e in edges[:12])}{' ...' if len(edges) > 12 else ''} km): "
           "their floodplain is cut there" if edges else ""),
        f"{river['reach']}: Manning's n {river['manning']} over the river and its floodplain",
    ]
    log("; ".join(assumptions))
    return {"about": f"A river carried into the network as a channel of our solver (#175), built by "
                     f"fdmr_runner.river_channels on {date.today().isoformat()}. Levels m NAVD88; widths and perimeters m.",
            "reach": river["reach"], "node": river["node"], "inflow": river["inflow"], "length_m": round(length - start, 1),
            "tide_m": river.get("tide_m"),
            "manning": river["manning"], "gauges": [g for g, _ in stops], "reaches": reaches, "assumptions": assumptions}


def load(region_dir: Path) -> list[dict]:
    """Each built river, in river_channels.toml's order."""
    cfg = config(region_dir) or {}
    out = []
    for r in cfg.get("river", []):
        p = Path(region_dir) / "river_channels" / f"{r['reach']}.json"
        if p.exists():
            out.append(json.loads(p.read_text(encoding="utf-8")))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region", type=Path)
    ap.add_argument("--grid", help="DWR's grid shapefiles, the common prefix: their channel lines are other rivers'")
    ap.add_argument("--work", type=Path, help="keep the ground here between runs")
    a = ap.parse_args(argv)
    cfg = config(a.region)
    if not cfg:
        raise SystemExit(f"no river_channels.toml in {a.region}")
    from fdmr_adapters import usgs3dep

    (a.region / "river_channels").mkdir(exist_ok=True)
    grid_lines = []
    if a.grid:
        import shapefile  # pyshp

        from fdmr_plugins.dsm2.grid import utm_to_lonlat

        with shapefile.Reader(f"{a.grid}channels_centerlines") as r:
            for sr in r.iterShapeRecords():
                grid_lines.append((int(sr.record[0]), [utm_to_lonlat(x, y, 10) for x, y in sr.shape.points]))
    for river in cfg["river"]:
        others = [[tuple(p[:2]) for p in json.loads((a.region / f"{o}.json").read_text(encoding="utf-8"))["coords"]]
                  for o in river.get("others", [])]
        others += [ln for num, ln in grid_lines if num not in river.get("own_channels", [])]

        def ground(box, cell, name=river["reach"]):
            key = "_".join(f"{v:.5f}" for v in box)
            cache = a.work / f"{name}_{key}.npy" if a.work else None
            if cache and cache.exists():
                return np.load(cache)
            g = usgs3dep.grid(box, cell, tiles=a.work / "tiles" if a.work else None).astype(np.float32)
            if cache:
                cache.parent.mkdir(parents=True, exist_ok=True)
                np.save(cache, g)
            return g

        out = build(a.region, river, ground, others)
        p = a.region / "river_channels" / f"{river['reach']}.json"
        p.write_text(json.dumps(out, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
