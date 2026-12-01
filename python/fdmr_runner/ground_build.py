"""Build the ground beside the water as flooded-area blocks (#125, #164): each
area in regions/<id>/ground.toml, from USGS 3DEP's ground (fdmr_adapters.usgs3dep,
ref:usgs3dep_image), the network's mapped water (ground.toml `water`,
fdmr_plugins.flooded.ground) and the network's channels, written to
regions/<id>/ground/<name>.json (fdmr_plugins.flooded.ground reads them).

    python -m fdmr_runner.ground_build REGION_DIR --grid SHAPEFILE_PREFIX
        (--tidefile HYDRO_TIDEFILE | --study HYDRO_INP) [--only NAME ...] [--out DIR] [--work DIR]

--grid is DWR's grid shapefiles (the region's dsm2.toml `grid`). The
channels' widths come from a HYDRO tidefile of the region (--tidefile) or
from the study's own cross-sections at ground.toml's `width_level`
(--study, a study's hydro.inp). --only builds the areas named, --out writes
the blocks to another folder than the region's ground/, and --work keeps
3DEP's ground between runs.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from fdmr_adapters import usgs3dep
from fdmr_plugins.flooded import Ground, network_water, square_cells, water_mask
from fdmr_plugins.flooded.ground import block_json, build_area, config, network_channels, network_channels_from_study

# Ground cells, degrees of latitude (about 3.3 m), the ground under each block cell and bank. A levee's crest is a
# few metres wide: on 11 m cells (0.0001) four of New Hope Tract's crests read 0.8 to 1.4 m below 3DEP's own at 1 m,
# on 3.3 m cells within 0.05 m (checked 30 Nov 2026 at 38.206 N 121.48 W, 38.1955 N, 38.200 N and 121.44 W).
CELL_DEG = 0.00003
GROUND = {"usgs3dep": (usgs3dep.grid, "USGS 3DEP (ref:usgs3dep_image)")}  # ground.toml `ground`: the bare-earth source


def _nhd(box: tuple) -> list:
    from fdmr_adapters import nhd

    return [rings for _, rings in nhd.water_areas(box)]


def _top10nl(box: tuple) -> list:
    from fdmr_adapters import top10nl

    return [p["rings"] for p in top10nl.water(box)]


# ground.toml `water`: where the region's open water is mapped as outlines, a function of a box giving polygons
# (each a list of rings of (lon, lat), outline first), and its source.
WATER = {"nhd": (_nhd, "USGS NHD High Resolution's mapped water (ref:nhd)"),
         "top10nl": (_top10nl, "Kadaster's TOP10NL water (ref:pdok_top10nl)")}


def mapped_water(source: str, ground: Ground, channels: list, box: tuple) -> np.ndarray:
    """The network's mapped water on the ground's cells: the source's open
    water over the box, the pieces reaching the network's channels."""
    if source not in WATER:
        raise SystemExit(f"ground.toml water = {source!r}: not one of {sorted(WATER)}")
    return network_water(ground, water_mask(ground, WATER[source][0](box)), channels)


def ground_grid(box: tuple, get=None, source: str = "usgs3dep", tiles: Path | None = None) -> Ground:
    """The ground over a box (west, south, east, north) on cells square at its middle latitude."""
    dlon, dlat = square_cells(CELL_DEG, (box[1] + box[3]) / 2)
    cols, rows = round((box[2] - box[0]) / dlon), round((box[3] - box[1]) / dlat)
    bbox = (box[0], box[3] - rows * dlat, box[0] + cols * dlon, box[3])
    fetch = GROUND[source][0]
    z = fetch(bbox, (dlon, dlat), **({"get": get} if get else {}), **({"tiles": tiles} if tiles else {}))
    return Ground(z, box[0], box[3], dlon, dlat)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region", type=Path)
    ap.add_argument("--grid", required=True, help="DWR's grid shapefiles, the common prefix")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--tidefile", type=Path, help="a HYDRO tidefile, for its channels and widths")
    src.add_argument("--study", type=Path, help="a study's hydro.inp, for its channels and their widths at width_level")
    ap.add_argument("--only", nargs="*", help="build only these areas")
    ap.add_argument("--out", type=Path, help="write the blocks here instead of the region's ground/")
    ap.add_argument("--work", type=Path, help="keep 3DEP's ground here between runs")
    a = ap.parse_args(argv)
    cfg = config(a.region)
    if not cfg:
        raise SystemExit(f"no ground.toml in {a.region}")
    source = cfg.get("ground", "usgs3dep")
    if source not in GROUND:
        raise SystemExit(f"ground.toml ground = {source!r}: not one of {sorted(GROUND)}")
    if a.tidefile:
        channels = network_channels(a.grid, a.tidefile)
    else:
        channels = network_channels_from_study(a.grid, a.study, float(cfg["width_level"]))
    out_dir = a.out or a.region / "ground"
    out_dir.mkdir(parents=True, exist_ok=True)
    for area in cfg["area"]:
        if a.only and area["name"] not in a.only:
            continue
        box = tuple(area["box"])
        cache = a.work / ("ground_" + "_".join(f"{v:.5f}" for v in box) + ".npy") if a.work else None  # areas sharing a box share it
        if cache and cache.exists():
            dlon, dlat = square_cells(CELL_DEG, (box[1] + box[3]) / 2)
            g = Ground(np.load(cache), box[0], box[3], dlon, dlat)
        else:
            g = ground_grid(box, source=source, tiles=a.work / "tiles" if a.work else None)
            if cache:
                cache.parent.mkdir(parents=True, exist_ok=True)
                np.save(cache, g.z)
        water = mapped_water(cfg["water"], g, channels, box) if cfg.get("water") else None
        b = build_area(area, channels, g, water)
        sources = GROUND[source][1] + (f", {WATER[cfg['water']][1]}" if water is not None else "") + " and the network's channels"
        out = out_dir / f"{area['name']}.json"
        out.write_text(json.dumps(block_json(b, area, sources), separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        print(f"{area['name']}: " + "; ".join(b.assumptions), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
