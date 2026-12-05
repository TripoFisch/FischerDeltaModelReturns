"""The radar's water maps over the north Delta for the February 2025 flood
(#125), for judging the model's flooded ground against what was seen.

NASA JPL's OPERA DSWx-S1 (ref:opera_dswx_s1; fdmr_adapters.opera, #14), 30 m,
every few days, over BOX, in three windows:
- the flood: 15 January to 31 March 2025 (the Cosumnes at Michigan Bar peaked
  at 8,240 cfs on 14 February, the Yolo Bypass near Woodland at 81,400 cfs on
  8 February; USGS daily values);
- the next wet season's high water: 15 December 2025 to 15 February 2026
  (the Cosumnes at 6,310 cfs on 4 January 2026);
- a dry reference before them: 1 September to 15 November 2024 (DSWx-S1
  begins in August 2024).

Downloading needs the Earthdata token, so this runs where the token is (the
model runner). It keeps its tiles in its own cache (`--cache`, never the live
one: the adapter drops tiles outside the windows it is given) and writes one
compressed file: each pass laid on one UTM grid over BOX (1 water, 0 not,
255 not seen), with the grid's zone, origin and cell size.

    python fetch_water.py --cache /srv/fdmr-data/scratch/opera-125 --out /tmp/water_125.npz
"""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "python"))  # this checkout's code first

from fdmr_adapters import http
from fdmr_adapters.opera import CLASSIFICATION_VERSION, OperaAdapter, current_tile
from fdmr_runner import water_extent
from fdmr_store.tiles import TileCache

# The north Delta from Lisbon to Rio Vista's latitude, the Mokelumne's forks,
# McCormack-Williamson Tract and the Cosumnes' join (west, south, east, north).
BOX = (-121.72, 38.14, -121.36, 38.50)


def utc(s: str) -> int:
    return int(datetime.fromisoformat(s).replace(tzinfo=UTC).timestamp())


WINDOWS = [(utc("2025-01-15"), utc("2025-04-01")), (utc("2025-12-15"), utc("2026-02-16")), (utc("2024-09-01"), utc("2024-11-16"))]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cache", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    adapter = OperaAdapter(a.cache)
    for _ in range(40):  # the adapter takes PER_RUN tiles a call, newest first
        try:
            kept = adapter.fetch(BOX, WINDOWS)
        except http.PartialFetch as e:
            print("some tiles failed:", e, file=sys.stderr)
            kept = 1
        print("kept", kept, "tiles", flush=True)
        if kept == 0:
            break
    tiles = []
    for _, z in TileCache(a.cache).items():  # noqa: PERF102 TileCache is not a dict
        if not current_tile(z):
            raise ValueError("Stale OPERA classification: complete the version-2 refetch before making a mosaic")
        tiles.append({"t": int(z["t"]), "water": z["water"], "row0": int(z["row0"]), "col0": int(z["col0"]),
                      "x0": float(z["x0"]), "y0": float(z["y0"]), "dx": float(z["dx"]), "zone": int(z["zone"])})
    zone, dx = tiles[0]["zone"], tiles[0]["dx"]
    x0, y0, rows, cols = water_extent._grid(BOX, zone, dx)
    passes = water_extent.mosaics(tiles, BOX, zone, dx)
    np.savez_compressed(a.out, t=np.array([t for t, _ in passes], np.int64), water=np.stack([g for _, g in passes]),
                        zone=zone, x0=x0, y0=y0, dx=dx, box=np.array(BOX), classification_version=CLASSIFICATION_VERSION)
    print(f"{len(passes)} passes, {rows} x {cols} cells, written to {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
