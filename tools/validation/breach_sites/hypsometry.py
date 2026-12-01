"""Area against level for the islands a what-if may breach (#157).

Each island in ISLANDS: its ground from USGS 3DEP's bare earth
(ref:usgs3dep_image, fdmr_runner.ground_build.ground_grid, cells of about
3.3 m), the network's water from USGS NHD High Resolution (ref:nhd), the
pieces within 50 m of DWR's channel lines (ref:dwr2026dsm2grid,
fdmr_plugins.flooded.network_water). The island is the ground joined to its
seeds below `top` m NAVD88 without crossing that water
(fdmr_plugins.flooded.area_from_seed), so its levees enclose it. Its cells'
heights, sorted, give its area at each level.

What it writes, per island (islands_157.json):
- levels_m, areas_m2: the area at each level, from the floor to `top`, rows
  at shares of the whole area (finer near the floor);
- floor_m: the 1st percentile of the ground (a minimum would be a drain or a
  pit), and mean_floor_m, the mean of the ground;
- the volume below 0 m and +1 m;
- the outline's checks: the area at `top`, with any higher ground inside it,
  against the island's published acreage; the area at levels above `top`, to
  see where it runs over a levee;
- the share of its ground that is flat to 2 mm over 3 by 3 cells (3DEP
  flattens standing water to its surface), and the larger such patches;
- the DSM2 node for its breach: the nearest node to the breach point, the
  channels it joins (DWR's grid, from the study's hydro.inp) and the names of
  NHD's flowlines beside it.

    python hypsometry.py --grid SHAPEFILE_PREFIX --study HYDRO_INP --out DIR [--work DIR] [--only KEY ...]

--grid is DWR's grid shapefiles (the region's dsm2.toml `grid`), --study a
study's hydro.inp, for the channels' widths; --work keeps 3DEP's ground
between runs. A picture of each island (PNG) is drawn where matplotlib is.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

from fdmr_plugins.flooded import KY, Ground, area_from_seed, metres_per_lon, network_water, square_cells, water_mask
from fdmr_plugins.flooded.ground import network_channels_from_study
from fdmr_runner.ground_build import CELL_DEG, WATER, ground_grid

ACRE = 4046.8564224  # m²
ACRE_FT = 1233.48183754752  # m³
WIDTH_LEVEL = 1.46  # m NAVD88: the level the channels' widths are read at (regions/sf-bay-delta/ground.toml width_level)
FLAT_M = 0.002  # m: a cell is flat where its 3 by 3 cells span less than this (3DEP's flattened water)
NODE_REACH_M = 600.0  # m: a breach's node lies at most this from the island's ground (the San Joaquin is about 500 m wide by Webb Tract)
SHARES = [0.01, 0.02, 0.03, 0.05, 0.075, 0.10, 0.125, 0.15] + [k / 20 for k in range(4, 20)] + [0.975, 0.99]

# Each island: seeds (lon, lat) on its farmland, the box its ground is read over, `top` (m NAVD88, below its
# levees' crests and above its floor), the breach point and the channel it is on, a node suggested in #157,
# and its published acreage. Sources: tools/validation/breach_sites/README.md.
ISLANDS = {
    "sherman_island": {
        "name": "Sherman Island",
        "seeds": [(-121.7333, 38.0594), (-121.7780, 38.0463)],
        "box": (-121.840, 38.005, -121.660, 38.125),
        "top": 1.0,
        "breach": (-121.76143, 38.03040),
        "channel": "San Joaquin River",
        "suggested_node": 461,
        "acres": (10_000, "DSC Sherman Island information sheet, March 2023"),
        "notes": ["The box reaches 38.125 N: at 38.100 the island's north-east tip, between Threemile Slough and the "
                  "Sacramento, ran off the grid.",
                  "Its west end is managed wetland and ponds (the flat patches): 3DEP reads their water's surface there.",
                  "Node 461 joins San Joaquin channels 50 and 51 and channels 283 and 284 toward Sherman Lake's side; "
                  "NHD names no flowline within 300 m of it, as the river is about 1 km wide there."],
    },
    "webb_tract": {
        "name": "Webb Tract",
        "seeds": [(-121.6089, 38.0796), (-121.6339, 38.0716)],
        "box": (-121.665, 38.045, -121.555, 38.105),
        "top": 1.0,
        "breach": (-121.57867, 38.08319),
        "channel": "San Joaquin River",
        "suggested_node": 39,
        "acres": (5_498, "DSC agenda item 9, 28 August 2025, p. 1"),
        "notes": ["The 1980 break lies on the island's east levee, facing the San Joaquin just above Old River's mouth.",
                  "The lidar is older than the Webb Tract wetland restoration (2025): the table is the farmed island."],
    },
    "bacon_island": {
        "name": "Bacon Island",
        "seeds": [(-121.5522, 37.9766), (-121.5441, 38.0005)],
        "box": (-121.585, 37.928, -121.505, 38.016),
        "top": 1.0,
        # On its east levee on Middle River, midway between SWRCB D-1643's corners (38.0018 N 121.5236 W,
        # 37.9411 N 121.5344 W) in latitude; the levee bows west of the line between them. No break is recorded here.
        "breach": (-121.5352, 37.9715),
        "channel": "Middle River",
        "suggested_node": None,
        "acres": (5_625, "San Joaquin LAFCo, Reclamation District 2028"),
        "notes": ["Fields stood in water when the lidar was flown: about a seventh of the ground reads flat, "
                  "at -5.07 m and -4.89 m mostly. Their beds lie below that by the water's depth, unknown.",
                  "Node 145, on Middle River's east branch, is nearer the midpoint but 1 km from the island: not taken."],
    },
}


def cell_areas(g: Ground) -> np.ndarray:
    """Each ground cell's area, m², by its row's latitude."""
    lat = g.north - (np.arange(g.z.shape[0]) + 0.5) * g.dlat
    return np.array([g.dlon * metres_per_lon(y) * g.dlat * KY for y in lat])[:, None] * np.ones(g.z.shape[1])


def table(z: np.ndarray, a: np.ndarray, top: float) -> tuple:
    """(levels, areas): the area of ground at or below each level, at the
    levels reaching SHARES of the whole and at 0 m, rounded to the cm, from
    the floor (the 1st percentile) to `top`."""
    order = np.argsort(z)
    zs, cum = z[order], np.cumsum(a[order])
    total = cum[-1]
    levels = {round(float(zs[min(len(zs) - 1, np.searchsorted(cum, s * total))]), 2) for s in SHARES}
    floor = round(float(np.percentile(z, 1)), 2)
    levels |= {floor, round(top, 2)} | ({0.0} if zs[0] < 0 < top else set())
    levels = sorted(v for v in levels if floor <= v <= top)
    areas = [float(cum[np.searchsorted(zs, v, side="right") - 1]) for v in levels]
    return levels, [round(x) for x in areas]


def volume(z: np.ndarray, a: np.ndarray, level: float, top: float) -> float:
    """The water below `level` over the ground, m³; above `top` the area is taken as the area at `top`."""
    below = z < level
    v = float(((level - z[below]) * a[below]).sum())
    return v if level <= top else float(((top - z) * a).sum() + (level - top) * a.sum())


def flat_patches(g: Ground, area: np.ndarray, a: np.ndarray) -> tuple:
    """The share of the area's ground that is flat (FLAT_M over 3 by 3 cells),
    and the patches of it over a hectare: (level m, hectares), largest first."""
    from scipy.ndimage import label, maximum_filter, minimum_filter

    z = np.where(np.isfinite(g.z), g.z, -1e9)
    flat = (maximum_filter(z, 3) - minimum_filter(z, 3) < FLAT_M) & area
    lab, n = label(flat)
    sizes = np.bincount(lab.ravel(), weights=a.ravel(), minlength=n + 1)
    patches = []
    for k in np.argsort(-sizes[1:])[:12] + 1:
        if sizes[k] < 1e4:
            break
        patches.append((round(float(np.median(g.z[lab == k])), 2), round(float(sizes[k]) / 1e4, 1)))
    return float(a[flat].sum() / a[area].sum()), patches


def probes(g: Ground, river: np.ndarray, seeds: list, top: float, a: np.ndarray, upto: float = 4.0) -> list:
    """The area joined to the seeds at levels above `top`, 0.5 m apart, to
    `upto` m, until it runs off the grid: (level, acres or why not)."""
    out = []
    for lv in np.arange(top + 0.5, upto + 0.01, 0.5):
        try:
            out.append((round(float(lv), 2), round(float(a[union(g, river, seeds, float(lv))].sum()) / ACRE)))
        except ValueError as e:
            out.append((round(float(lv), 2), str(e)))
            break
    return out


def union(g: Ground, river: np.ndarray, seeds: list, top: float) -> np.ndarray:
    area = np.zeros(g.z.shape, dtype=bool)
    for s in seeds:
        area |= area_from_seed(g, river, s, top)
    return area


def flowlines(points: list, r: float = 0.01, kept: Path | None = None) -> list:
    """NHD's named flowlines (GNIS name, [(lon, lat)]) over the points' box and `r` degrees round it,
    in one query; kept in `kept` between runs. None where NHD does not answer."""
    from fdmr_adapters import nhd

    if kept and kept.exists():
        return json.loads(kept.read_text(encoding="utf-8"))
    box = (min(p[0] for p in points) - r, min(p[1] for p in points) - r, max(p[0] for p in points) + r, max(p[1] for p in points) + r)
    try:
        feats = nhd._query("gnis_name IS NOT NULL", ["gnis_name"], box, nhd.get_json)
    except RuntimeError as e:
        print(f"NHD's flowlines over {box}: {e}", flush=True)
        return None
    out = []
    for f in feats:
        props = {k.lower(): v for k, v in (f.get("properties") or {}).items()}
        out += [[props.get("gnis_name"), [p[:2] for p in ln]] for ln in nhd._lines(f["geometry"])]
    if kept:
        kept.write_text(json.dumps(out), encoding="utf-8")
    return out


def flowline_names(lines: list | None, lon: float, lat: float, within: float = 300.0) -> list | None:
    """The names of the flowlines within `within` m of a point, nearest first, with their distances."""
    if lines is None:
        return None
    found = {}
    for name, ln in lines:
        d = min(math.hypot((x - lon) * metres_per_lon(lat), (y - lat) * KY) for x, y in ln)
        if d <= within:
            found[name] = min(found.get(name, math.inf), d)
    return [(n, round(d)) for n, d in sorted(found.items(), key=lambda kv: kv[1])]


def channel_name(lines: list | None, line: list, within: float = 400.0) -> tuple | None:
    """The name NHD gives most of a DSM2 channel's line: points every 50 m along it, each
    taking the nearest named flowline within `within` m. (name, its share of the points
    named, the points named); points outside the flowlines' box take none."""
    if not lines:
        return None
    pts = []
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        n = max(1, int(math.hypot((x1 - x0) * metres_per_lon(y0), (y1 - y0) * KY) / 50))
        pts += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(n)]
    votes: dict = {}
    for lon, lat in pts:
        named = flowline_names(lines, lon, lat, within)
        if named:
            votes[named[0][0]] = votes.get(named[0][0], 0) + 1
    if not votes:
        return None
    best = max(votes, key=votes.get)
    return best, round(votes[best] / sum(votes.values()), 2), sum(votes.values())


def nodes_near(point: tuple, nodes: dict, channels: list, n: int = 4) -> list:
    """The `n` DSM2 nodes nearest a point: node, lon, lat, distance m, the channels joining there (number, up, down)."""
    kx = metres_per_lon(point[1])
    by = sorted(nodes.items(), key=lambda kv: math.hypot((kv[1][0] - point[0]) * kx, (kv[1][1] - point[1]) * KY))[:n]
    out = []
    for node, (lon, lat) in by:
        joins = [(c["number"], c["up"], c["down"]) for c in channels if node in (c["up"], c["down"])]
        out.append({"node": node, "lon": lon, "lat": lat, "distance_m": round(math.hypot((lon - point[0]) * kx, (lat - point[1]) * KY)),
                    "channels": joins})
    return out


def nearest_cell(g: Ground, area: np.ndarray, lon: float, lat: float) -> tuple:
    """The area's cell nearest a point: (lon, lat, distance m)."""
    rr, cc = np.nonzero(area)
    alat = g.north - (rr + 0.5) * g.dlat
    alon = g.west + (cc + 0.5) * g.dlon
    d = np.hypot((alon - lon) * metres_per_lon(lat), (alat - lat) * KY)
    k = int(np.argmin(d))
    return round(float(alon[k]), 5), round(float(alat[k]), 5), round(float(d[k]))


def picture(path: Path, g: Ground, area: np.ndarray, river: np.ndarray, isl: dict, node: dict, levels: list, areas: list) -> bool:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return False
    k = max(1, round(max(g.z.shape) / 1500))
    z, ar, rv = g.z[::k, ::k], area[::k, ::k], river[::k, ::k]
    ext = (g.west, g.west + g.z.shape[1] * g.dlon, g.north - g.z.shape[0] * g.dlat, g.north)
    fig, (m, t) = plt.subplots(1, 2, figsize=(15, 7), gridspec_kw={"width_ratios": [2.2, 1]})
    im = m.imshow(z, extent=ext, cmap="terrain", vmin=-7, vmax=6, interpolation="nearest")
    m.imshow(np.ma.masked_where(~rv, rv), extent=ext, cmap="winter", alpha=0.8, interpolation="nearest")
    m.imshow(np.ma.masked_where(~ar, ar), extent=ext, cmap="autumn", alpha=0.35, interpolation="nearest")
    m.plot(*isl["breach"], "kx", ms=12, mew=3)
    m.plot(node["lon"], node["lat"], "mo", ms=9)
    m.annotate(f"node {node['node']}", (node["lon"], node["lat"]), xytext=(6, 6), textcoords="offset points", color="m")
    m.set_aspect(1 / math.cos(math.radians((ext[2] + ext[3]) / 2)))
    m.set_title(f"{isl['name']}: ground below {isl['top']} m NAVD88 (orange), network water (blue)")
    fig.colorbar(im, ax=m, shrink=0.7, label="3DEP ground, m NAVD88")
    t.plot([x / ACRE for x in areas], levels, "o-")
    t.set_xlabel("area, acres")
    t.set_ylabel("level, m NAVD88")
    t.grid(True)
    t.set_title("area against level")
    fig.tight_layout()
    fig.savefig(path, dpi=90)
    plt.close(fig)
    return True


def island(key: str, isl: dict, channels: list, nodes: dict, out: Path, work: Path | None) -> dict:
    box = isl["box"]
    cache = work / ("ground_" + "_".join(f"{v:.5f}" for v in box) + ".npy") if work else None
    if cache and cache.exists():
        dlon, dlat = square_cells(CELL_DEG, (box[1] + box[3]) / 2)
        g = Ground(np.load(cache), box[0], box[3], dlon, dlat)
    else:
        g = ground_grid(box, tiles=work / "tiles" if work else None)
        if cache:
            np.save(cache, g.z)
    kept = work / ("water_" + "_".join(f"{v:.5f}" for v in box) + ".npz") if work else None
    if kept and kept.exists():
        f = np.load(kept)
        mapped, river = f["mapped"], f["river"]
    else:
        mapped = water_mask(g, WATER["nhd"][0](box))
        river = network_water(g, mapped, channels)
        if kept:
            np.savez_compressed(kept, mapped=mapped, river=river)
    top = isl["top"]
    area = union(g, river, isl["seeds"], top)
    a = cell_areas(g)
    z, w = g.z[area], a[area]
    levels, areas = table(z, w, top)
    from scipy.ndimage import binary_fill_holes

    enclosed = float(a[binary_fill_holes(area)].sum())
    inland = mapped & area  # NHD's water inside the island: not the network's
    flat_share, patches = flat_patches(g, area, a)
    near = nodes_near(isl["breach"], nodes, channels)
    pts = [(nd["lon"], nd["lat"]) for nd in near] + ([nodes[isl["suggested_node"]]] if isl["suggested_node"] in nodes else [])
    lines = flowlines(pts, kept=work / f"flowlines_{key}.json" if work else None)
    lines_of = {c["number"]: c["line"] for c in channels}
    for nd in near:
        nd["flowlines"] = flowline_names(lines, nd["lon"], nd["lat"])
        nd["channels"] = [(n, up, down, channel_name(lines, lines_of[n])) for n, up, down in nd["channels"]]
        nd["from_island_m"] = nearest_cell(g, area, nd["lon"], nd["lat"])[2]
    # On the island's channel: NHD names the channel nearest the node so, or most of a DSM2 channel joining there.
    # and within NODE_REACH_M of the island's ground (not across another branch or tract).
    on = [nd for nd in near if nd["from_island_m"] <= NODE_REACH_M and (
          (nd["flowlines"] and nd["flowlines"][0][0] == isl["channel"])
          or any(c[3] and c[3][0] == isl["channel"] and c[3][1] >= 0.5 and c[3][2] >= 5 for c in nd["channels"]))]
    node = on[0] if on else near[0]
    suggested = None
    if isl["suggested_node"] is not None and isl["suggested_node"] in nodes:
        lon, lat = nodes[isl["suggested_node"]]
        kx = metres_per_lon(isl["breach"][1])
        suggested = {"node": isl["suggested_node"], "lon": lon, "lat": lat,
                     "distance_m": round(math.hypot((lon - isl["breach"][0]) * kx, (lat - isl["breach"][1]) * KY)),
                     "channels": [(c["number"], c["up"], c["down"], channel_name(lines, c["line"])) for c in channels
                                  if isl["suggested_node"] in (c["up"], c["down"])],
                     "flowlines": flowline_names(lines, lon, lat)}
    edge = nearest_cell(g, area, node["lon"], node["lat"])  # where the breach opens: the island's ground nearest its node
    levee = nearest_cell(g, area, *isl["breach"])  # the island's ground nearest the breach point
    kx = metres_per_lon(levee[1])
    node_from_levee = round(math.hypot((node["lon"] - levee[0]) * kx, (node["lat"] - levee[1]) * KY))
    total = float(w.sum())
    acres, acre_src = isl["acres"]
    steps = [p for p in probes(g, river, isl["seeds"], top, a)]
    leak = next((p for p in steps if isinstance(p[1], str)), None) or next(
        (q for p, q in zip([(top, round(total / ACRE))] + steps, steps) if q[1] > 1.1 * p[1]), None)
    outline = (f"{round(total / ACRE)} acres below {top} m, {100 * total / ACRE / acres:.0f}% of the published {acres}; "
               f"{steps[-1][1]} acres at {steps[-1][0]} m; "
               + (f"it runs over a bank at {leak[0]} m" if leak else f"no step over a bank up to {steps[-1][0]} m"))
    png = out / f"{key}.png"
    drawn = picture(png, g, area, river, isl, node, levels, areas)
    return {
        "key": key, "name": isl["name"], "seeds": isl["seeds"], "box": box, "top": top,
        "levels_m": levels, "areas_m2": areas,
        "floor_m": round(float(np.percentile(z, 1)), 2), "min_m": round(float(z.min()), 2),
        "mean_floor_m": round(float((z * w).sum() / total), 2),
        "area_at_0m_m2": round(float(w[z <= 0].sum())), "area_at_top_m2": round(total), "area_at_top_acres": round(total / ACRE),
        "enclosed_m2": round(enclosed), "enclosed_acres": round(enclosed / ACRE),
        "published_acres": acres, "published_source": acre_src,
        "vol_below_0m_m3": round(volume(z, w, 0.0, top)), "vol_below_0m_acft": round(volume(z, w, 0.0, top) / ACRE_FT),
        "vol_below_1m_m3": round(volume(z, w, 1.0, top)), "vol_below_1m_acft": round(volume(z, w, 1.0, top) / ACRE_FT),
        "above_top": steps, "outline_check": outline,
        "open_water_share": round(flat_share, 4), "flat_patches_level_ha": patches,
        "nhd_inland_water_share": round(float(a[inland].sum()) / total, 4),
        "breach_point": isl["breach"], "channel": isl["channel"],
        "node": node["node"], "node_lon": node["lon"], "node_lat": node["lat"], "node_distance_m": node["distance_m"],
        "breach_on_island": {"lon": levee[0], "lat": levee[1], "from_breach_point_m": levee[2], "node_distance_m": node_from_levee},
        "island_edge_at_node": {"lon": edge[0], "lat": edge[1], "from_node_m": edge[2]},
        "node_detail": node, "nodes_near": near, "suggested_node": suggested,
        "notes": isl.get("notes", []),
        "png": str(png) if drawn else None,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--grid", required=True, help="DWR's grid shapefiles, the common prefix")
    ap.add_argument("--study", type=Path, required=True, help="a study's hydro.inp, for the channels and their widths")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--work", type=Path, help="keep 3DEP's ground here between runs")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args(argv)
    from fdmr_plugins.dsm2 import grid

    a.out.mkdir(parents=True, exist_ok=True)
    channels = network_channels_from_study(a.grid, a.study, WIDTH_LEVEL)
    _, nodes = grid.load(a.grid, [])
    results = []
    for key, isl in ISLANDS.items():
        if a.only and key not in a.only:
            continue
        r = island(key, isl, channels, nodes, a.out, a.work)
        print(f"{r['name']}: floor {r['floor_m']} m (min {r['min_m']}), mean {r['mean_floor_m']} m, "
              f"{r['area_at_top_acres']} acres below {r['top']} m ({r['enclosed_acres']} enclosed; published {r['published_acres']}), "
              f"{r['vol_below_0m_acft']} acre-ft below 0 m; node {r['node']} at {r['node_distance_m']} m; "
              f"flat {r['open_water_share']:.1%}; above top {r['above_top']}", flush=True)
        results.append(r)
    path = a.out / "islands_157.json"
    if a.only and path.exists():  # keep the islands not run this time
        kept = [r for r in json.loads(path.read_text(encoding="utf-8")) if r["key"] not in a.only]
        results = sorted(kept + results, key=lambda r: list(ISLANDS).index(r["key"]))
    path.write_text(json.dumps(results, indent=1) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
