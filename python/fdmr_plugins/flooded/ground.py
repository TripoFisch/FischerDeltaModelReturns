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
"""

from __future__ import annotations

import json
import tomllib
from datetime import date
from pathlib import Path

import numpy as np

from . import Block, Ground, area_from_seed, ground_block, network_water, river_cells, water_mask

# Where a region's open water is mapped as outlines (ground.toml `water`), by source: a function of a box
# (west, south, east, north) giving polygons, each a list of rings of (lon, lat), outline first.
# - "nhd": USGS NHD High Resolution's rivers, canals, bays, lakes and reservoirs (fdmr_adapters.nhd, ref:nhd);
# - "top10nl": Kadaster's TOP10NL running water (fdmr_adapters.top10nl, ref:pdok_top10nl).


def _nhd(box: tuple) -> list:
    from fdmr_adapters import nhd

    return [rings for _, rings in nhd.water_areas(box)]


def _top10nl(box: tuple) -> list:
    from fdmr_adapters import top10nl

    return [p["rings"] for p in top10nl.water(box)]


MAPPED_WATER = {"nhd": _nhd, "top10nl": _top10nl}

def config(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "ground.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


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


def mapped_water(cfg: dict, ground: Ground, channels: list[dict], box: tuple) -> np.ndarray:
    """The network's mapped water on the ground's cells: the region's mapped
    open water (`water` in ground.toml, MAPPED_WATER) over the box, the
    pieces reaching the network's channels."""
    source = cfg.get("water")
    if source not in MAPPED_WATER:
        raise ValueError(f"ground.toml water = {source!r}: not one of {sorted(MAPPED_WATER)}")
    return network_water(ground, water_mask(ground, MAPPED_WATER[source](box)), channels)


def block_json(b: Block, a: dict, sources: str = "USGS 3DEP (ref:usgs3dep_image) and the network's channels") -> dict:
    return {"about": f"Ground beside the water as a flooded-area block (#125), built by fdmr_runner.ground_build on "
                     f"{date.today().isoformat()} from {sources}. "
                     "Breaches name the network's own node numbers; each face's crest is m on the network's datum.",
            "name": a["name"], "nx": b.nx, "ny": b.ny, "dx": round(b.dx, 3), "lon0": round(b.lon0, 6), "lat0": round(b.lat0, 6),
            "bed": [None if v != v else round(v, 3) for v in b.bed], "manning": a["manning"],
            "breaches": [[int(n), [[int(c), int(s)] for c, s in faces], crest] for n, faces, crest in b.breaches],
            "assumptions": b.assumptions}


def load(region_dir: Path) -> list[tuple[str, Block]]:
    """Each built area's block, by name, in ground.toml's order."""
    cfg = config(region_dir)
    out = []
    for a in (cfg or {}).get("area", []):
        p = Path(region_dir) / "ground" / f"{a['name']}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text(encoding="utf-8"))
        bed = [float("nan") if v is None else v for v in d["bed"]]
        breaches = [(n, [tuple(f) for f in faces], crest) for n, faces, crest in d["breaches"]]
        out.append((d["name"], Block(d["nx"], d["ny"], d["dx"], bed, [d["manning"]] * len(bed), breaches,
                                     d["lon0"], d["lat0"], list(d["assumptions"]))))
    return out
