"""The ground beside the water as flooded-area blocks (#125): region data.

A region lists, in regions/<id>/ground.toml, each area of ground beside its
network that a high enough level would flood: a seed on it, the level below
which its ground is the area's (`top`, m on the network's datum), the block's
cell size and its Manning's n, each with its source. `build` makes each
area's block from USGS 3DEP's ground (fdmr_adapters.usgs3dep) and the
network's channels (lines, half-widths, end nodes), and writes it to
regions/<id>/ground/<name>.json; `load` reads them back as blocks whose
breaches name the network's own node numbers, and
`fdmr_plugins.tidal_network.add_ground` puts them in a network.

    python -m fdmr_plugins.flooded.ground REGION_DIR --grid SHAPEFILE_PREFIX --tidefile HYDRO_TIDEFILE [--work DIR]

The channels come from DWR's grid shapefiles and a HYDRO tidefile's own
widths (fdmr_plugins.dsm2.grid), as the map's network does.
"""

from __future__ import annotations

import argparse
import json
import tomllib
from datetime import date
from pathlib import Path

import numpy as np

from . import Block, Ground, area_from_seed, ground_block, river_cells, square_cells

CELL_DEG = 0.0001  # ground cells, degrees of latitude (about 11 m), the ground under each block cell and bank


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


def ground_grid(box: tuple, get=None) -> Ground:
    """3DEP's ground over a box (west, south, east, north) on square cells."""
    from fdmr_adapters import usgs3dep

    dlon, dlat = square_cells(CELL_DEG)
    cols, rows = round((box[2] - box[0]) / dlon), round((box[3] - box[1]) / dlat)
    bbox = (box[0], box[3] - rows * dlat, box[0] + cols * dlon, box[3])
    z = usgs3dep.grid(bbox, (dlon, dlat), **({"get": get} if get else {}))
    return Ground(z, box[0], box[3], dlon, dlat)


def build_area(a: dict, channels: list[dict], ground: Ground) -> Block:
    river = river_cells(ground, channels)
    area = area_from_seed(ground, river, tuple(a["seed"]), a["top"])
    return ground_block(ground, area, channels, a["dx"], a["manning"], name=a["name"])


def block_json(b: Block, a: dict) -> dict:
    return {"about": f"Ground beside the water as a flooded-area block (#125), built by fdmr_plugins.flooded.ground on "
                     f"{date.today().isoformat()} from USGS 3DEP (ref:usgs3dep_image) and the network's channels. "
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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region", type=Path)
    ap.add_argument("--grid", required=True, help="DWR's grid shapefiles, the common prefix")
    ap.add_argument("--tidefile", type=Path, required=True, help="a HYDRO tidefile, for its channels and widths")
    ap.add_argument("--work", type=Path, help="keep 3DEP's ground here between runs")
    a = ap.parse_args(argv)
    cfg = config(a.region)
    if not cfg:
        raise SystemExit(f"no ground.toml in {a.region}")
    channels = network_channels(a.grid, a.tidefile)
    (a.region / "ground").mkdir(exist_ok=True)
    for area in cfg["area"]:
        box = tuple(area["box"])
        cache = a.work / f"{area['name']}.npy" if a.work else None
        if cache and cache.exists():
            dlon, dlat = square_cells(CELL_DEG)
            g = Ground(np.load(cache), box[0], box[3], dlon, dlat)
        else:
            g = ground_grid(box)
            if cache:
                cache.parent.mkdir(parents=True, exist_ok=True)
                np.save(cache, g.z)
        b = build_area(area, channels, g)
        out = a.region / "ground" / f"{area['name']}.json"
        out.write_text(json.dumps(block_json(b, area), separators=(",", ":")) + "\n", encoding="utf-8")
        print(f"{area['name']}: " + "; ".join(b.assumptions), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
