"""Test whether a mapped entrance wraps dry land in independent water layers."""

import json
import sys
from pathlib import Path

import numpy as np
import shapely as sh
from scipy.ndimage import binary_erosion, label
from terrain import connected, prepare


def holes(wet, rows, cols, step):
    # Water must be edge-connected. Dry land can also connect at a corner.
    tags, _ = label(~wet, structure=np.ones((3, 3)))
    outside = set(np.r_[tags[0, :], tags[-1, :], tags[:, 0], tags[:, -1], 0])
    sampled = tags[rows, cols]
    internal = set(sampled) - outside
    crossed = np.isin(sampled, list(internal))
    return {
        "islands": len(internal),
        "dry_m": int((sampled > 0).sum()) * step,
        "island_crossing_m": int(crossed.sum()) * step,
        "areas_m2": sorted(int((tags == i).sum()) * 100 for i in internal),
    }


def check(info):
    x, y, lines, sites, masks, _, _ = info
    r = lines[172]
    a, b = sh.get_coordinates(
        sh.line_interpolate_point(r, np.arange(r.length / 2, r.length, 5))
    ).T
    i = np.rint((y[0] - b) / 10).astype(int)
    j = np.rint((a - x[0]) / 10).astype(int)
    out = {}
    for name, raw in masks.items():
        wet, _ = connected(raw, x, y, sites["USGS"])
        out[name] = {}
        for cells in (0, 1, 2):
            shrunk = binary_erosion(wet, iterations=cells) if cells else wet
            current, distance = connected(shrunk, x, y, sites["USGS"])
            out[name][str(cells * 10)] = {
                **holes(current, i, j, 5),
                "seed_gap_m": distance,
            }
    return out


if __name__ == "__main__":
    res = check(prepare(Path(sys.argv[1]), Path(sys.argv[2])))
    print(res)
    Path(sys.argv[3]).write_text(json.dumps(res, indent=2) + "\n")
