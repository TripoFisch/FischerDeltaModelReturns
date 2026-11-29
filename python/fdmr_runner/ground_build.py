"""Build the ground beside the water as flooded-area blocks (#125): each area
in regions/<id>/ground.toml, from USGS 3DEP's ground (fdmr_adapters.usgs3dep,
ref:usgs3dep_image) and the network's channels, written to
regions/<id>/ground/<name>.json (fdmr_plugins.flooded.ground reads them).

    python -m fdmr_runner.ground_build REGION_DIR --grid SHAPEFILE_PREFIX --tidefile HYDRO_TIDEFILE [--work DIR]

--grid is DWR's grid shapefiles (the region's dsm2.toml `grid`), --tidefile
any HYDRO tidefile of the region (for its channels and their widths), --work
a folder keeping 3DEP's ground between runs.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from fdmr_adapters import usgs3dep
from fdmr_plugins.flooded import Ground, square_cells
from fdmr_plugins.flooded.ground import block_json, build_area, config, network_channels

CELL_DEG = 0.0001  # ground cells, degrees of latitude (about 11 m), the ground under each block cell and bank


def ground_grid(box: tuple, get=None) -> Ground:
    """3DEP's ground over a box (west, south, east, north) on square cells."""
    dlon, dlat = square_cells(CELL_DEG)
    cols, rows = round((box[2] - box[0]) / dlon), round((box[3] - box[1]) / dlat)
    bbox = (box[0], box[3] - rows * dlat, box[0] + cols * dlon, box[3])
    z = usgs3dep.grid(bbox, (dlon, dlat), **({"get": get} if get else {}))
    return Ground(z, box[0], box[3], dlon, dlat)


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
        out.write_text(json.dumps(block_json(b, area), separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
        print(f"{area['name']}: " + "; ".join(b.assumptions), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
