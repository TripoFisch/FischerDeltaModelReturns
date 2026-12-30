"""The ground beside the water as flooded-area blocks (#125): region data.

A region lists, in regions/<id>/ground.toml, each area of ground beside its
network that a high enough level would flood: a seed on it, the level below
which its ground is the area's (`top`, m on the network's datum), the block's
cell size and its Manning's n, each with its source. `fdmr_runner.ground_build`
makes each area's block from USGS 3DEP's ground and the
network's channels (lines, half-widths, end nodes), and writes it to
regions/<id>/ground/<name>.json; `load` reads them back as blocks whose
breaches name the network's own node numbers, and
`fdmr_plugins.tidal_network.add_ground` puts them in a network.

    python -m fdmr_runner.ground_build REGION_DIR --grid SHAPEFILE_PREFIX --tidefile HYDRO_TIDEFILE [--work DIR]

The channels come from DWR's grid shapefiles and a HYDRO tidefile's own
widths (fdmr_plugins.dsm2.grid), as the map's network does.

Works (#164): the lidar a block's crests are read from was flown on a date,
and levees are lowered, breached and mended after it. An area's `works` list
each such change on its banks: where (`at`, lon and lat, a point on the
levee), how long (`length_m`), its crest after (`crest_m`), from when
(`since`, a date) and its source. `load` sets the crest of the block's bank
faces nearest `at`, as many as `length_m` spans (at least one), to `crest_m`,
for every work in force on the run's date, in date order, so a later work
overrides an earlier one on the same faces. Any bank lowered, breached,
set back or mended is one more entry.
"""

from __future__ import annotations

import json
import tomllib
from datetime import date
from pathlib import Path

import numpy as np

from . import KX, KY, Block, Ground, area_from_seed, ground_block, metres_per_lon, river_cells


def config(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "ground.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def raster_longitude_m(region_dir: Path, name: str, block: Block) -> float:
    """Recover the scale used by ground_build.ground_grid for published terrain.

    Aggregation discards partial rows and columns at the north and east.
    The block's centre can therefore differ from the source box's centre.
    Keep the original pool convention when there is no matching source.
    """
    for area in (config(region_dir) or {}).get("area", []):
        if area["name"] != name or "box" not in area:
            continue
        west, south, east, north = area["box"]
        scale = metres_per_lon((south + north) / 2)
        # Guard against a rebuilt region description paired with an older grid.
        if (abs(block.lon0 - west) * scale <= 1. and abs(block.lat0 - south) * KY <= block.dx
                and abs((east - west) * scale - block.nx * block.dx) <= block.dx * 1.01
                and abs((north - south) * KY - block.ny * block.dx) <= block.dx * 1.01):
            return scale
    return KX


def network_channels(grid_prefix: str, tidefile: Path) -> list[dict]:
    """The network's channels as the builder takes them: line, half-width
    (m, the channel's mean water-surface width in the run, halved), end nodes."""
    from fdmr_plugins.dsm2 import grid

    chans = grid.read_channels(tidefile)
    lines, _ = grid.load(grid_prefix, chans)
    widths = grid.read_widths(tidefile)
    return [{"line": c.line, "half_width": w / 2.0, "up": c.up, "down": c.down, "number": c.number}
            for c, w in zip(lines, widths)]


def network_channels_from_study(grid_prefix: str, hydro_inp: Path, level: float) -> list[dict]:
    """The network's channels as the builder takes them, from DWR's grid
    shapefiles and the study's own inputs: each half-width is half the
    channel's top width at `level` (m on the grid's datum), the mean over its
    HYDRO sections (fdmr_plugins.dsm2.driver.grid). For building where no
    HYDRO tidefile is at hand."""
    from fdmr_plugins.dsm2 import driver, grid

    inputs = driver.read(Path(hydro_inp))
    chans, secs_m, _, _ = driver.grid(inputs)
    lines, _ = grid.load(grid_prefix, [(c[0], c[3], c[4], float(c[1])) for c in chans])
    by_number = {c.number: c for c in lines}
    out = []
    for c, secs in zip(chans, secs_m):
        ln = by_number.get(c[0])
        if ln is None:
            continue
        w = float(np.mean([np.interp(level, z, wd) if level >= z[0] else 0.0 for z, wd, _ in secs]))
        out.append({"line": ln.line, "half_width": w / 2.0, "up": ln.up, "down": ln.down, "number": ln.number})
    return out


def build_area(a: dict, channels: list[dict], ground: Ground, water: np.ndarray | None = None) -> Block:
    """An area's block. With `water` (the network's mapped water on the ground's
    cells, #164), the river is that water and each bank's crest the highest
    ground between the area and it; without, the river is the channels' lines
    at their half-widths and the water is found on the ground (#125)."""
    river = river_cells(ground, channels) if water is None else water
    area = area_from_seed(ground, river, tuple(a["seed"]), a["top"])
    return ground_block(ground, area, channels, a["dx"], a["manning"], name=a["name"], water=water)



def block_json(b: Block, a: dict, sources: str = "USGS 3DEP (ref:usgs3dep_image) and the network's channels") -> dict:
    return {"about": f"Ground beside the water as a flooded-area block (#125), built by fdmr_runner.ground_build on "
                     f"{date.today().isoformat()} from {sources}. "
                     "Breaches name the network's own node numbers; each face's crest is m on the network's datum.",
            "name": a["name"], "nx": b.nx, "ny": b.ny, "dx": round(b.dx, 3), "lon0": round(b.lon0, 6), "lat0": round(b.lat0, 6),
            "bed": [None if v != v else round(v, 3) for v in b.bed], "manning": a["manning"],
            "breaches": [[int(n), [[int(c), int(s)] for c, s in faces], crest] for n, faces, crest in b.breaches],
            "assumptions": b.assumptions}


def pooled(region_dir: Path, tidal_pools: Path | None) -> set[str]:
    """The areas a tidal pools file (#163) makes pools of: each pool whose
    basin is an area's ground block (its `ground`, ground/<name>.json)."""
    if tidal_pools is None:
        return set()
    pools = tomllib.loads(Path(tidal_pools).read_text(encoding="utf-8")).get("pool", {})
    return {Path(p["ground"]).stem for p in pools.values() if Path(p.get("ground", "")).parent.name == "ground"}


def region_pools(region_dir: Path) -> Path | None:
    """The region's tidal pools file when its dsm2.toml switches them on (`tidal_pools`), else None."""
    p = Path(region_dir) / "dsm2.toml"
    if not p.exists():
        return None
    name = tomllib.loads(p.read_text(encoding="utf-8")).get("tidal_pools")
    return Path(region_dir) / name if name else None


def face_points(b: Block) -> list[tuple[int, int, tuple[float, float]]]:
    """Each bank face's middle, (lon, lat), as (breach index, face index, point)."""
    kx = metres_per_lon(b.lat0 + b.ny * b.dx / KY / 2)
    out = []
    for k, (_, faces, _) in enumerate(b.breaches):
        for m, (c, side) in enumerate(faces):
            i, j = c % b.nx, c // b.nx
            x = (i + 0.5 + {0: -0.5, 1: 0.5}.get(side, 0.0)) * b.dx
            y = (j + 0.5 + {2: -0.5, 3: 0.5}.get(side, 0.0)) * b.dx
            out.append((k, m, (b.lon0 + x / kx, b.lat0 + y / KY)))
    return out


def in_force(works: list[dict], on: date | None) -> list[dict]:
    """The works in force on a date (all of them for None), in date order."""
    return sorted((w for w in works if on is None or w["since"] <= on), key=lambda w: w["since"])


def apply_works(b: Block, works: list[dict], on: date | None, name: str = "") -> Block:
    """The block with each work in force on `on` setting the crests of the bank
    faces nearest its point: round(length_m / dx) faces, at least one, each
    within length_m / 2 + dx of the point (a work no face is near is an error:
    its point is off the block's banks)."""
    if not works:
        return b
    kx = metres_per_lon(b.lat0 + b.ny * b.dx / KY / 2)
    pts = face_points(b)
    crests = [list(cr) for _, _, cr in b.breaches]
    notes = []
    for w in in_force(works, on):
        lon, lat = w["at"]
        d = sorted((float(np.hypot((p[0] - lon) * kx, (p[1] - lat) * KY)), k, m) for k, m, p in pts)
        n = max(1, round(w["length_m"] / b.dx))
        near = [(k, m) for dist, k, m in d[:n] if dist <= w["length_m"] / 2 + b.dx]
        if not near:
            raise ValueError(f"{name}: no bank face within {w['length_m'] / 2 + b.dx:.0f} m of the work at {w['at']}")
        for k, m in near:
            crests[k][m] = float(w["crest_m"])
        nodes = sorted({b.breaches[k][0] for k, _ in near})
        notes.append(f"{name}: since {w['since'].isoformat()}, {w['what']}: {len(near)} bank face(s) to node(s) "
                     f"{', '.join(str(x) for x in nodes)} at {w['crest_m']} m ({w['source']})")
    breaches = [(node, faces, cr) for (node, faces, _), cr in zip(b.breaches, crests)]
    return Block(b.nx, b.ny, b.dx, b.bed, b.manning, breaches, b.lon0, b.lat0, list(b.assumptions) + notes,
                 b.kind, b.cover, b.vegetation)


def load(region_dir: Path, tidal_pools: Path | None | bool = True, on: date | None = None) -> list[tuple[str, Block]]:
    """Each built area's block, by name, in ground.toml's order, with the
    area's works in force on `on` (a run's first day; None for all, the ground
    as it is now). A tract is counted once: an area a tidal pool is made of
    (#163) is left out when the pools are on, since the pool carries it then.
    `tidal_pools`: True for the region's own setting (dsm2.toml
    `tidal_pools`), a pools file, or None/False for none (every area a block)."""
    pools = region_pools(region_dir) if tidal_pools is True else (tidal_pools or None)
    skip = pooled(region_dir, pools)
    cfg = config(region_dir)
    out = []
    for a in (cfg or {}).get("area", []):
        p = Path(region_dir) / "ground" / f"{a['name']}.json"
        if not p.exists() or a["name"] in skip:
            continue
        out.append((a["name"], apply_works(read_block(p), a.get("works", []), on, a["name"])))
    return out


def read_block(p: Path) -> Block:
    """A built block as its builder wrote it (ground/<name>.json), crests as the lidar reads them."""
    d = json.loads(Path(p).read_text(encoding="utf-8"))
    bed = [float("nan") if v is None else v for v in d["bed"]]
    breaches = [(n, [tuple(f) for f in faces], crest) for n, faces, crest in d["breaches"]]
    return Block(d["nx"], d["ny"], d["dx"], bed, [d["manning"]] * len(bed), breaches,
                 d["lon0"], d["lat0"], list(d["assumptions"]))
