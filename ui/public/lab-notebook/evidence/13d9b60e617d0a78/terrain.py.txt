"""Small local windows of the public terrain grids. All distances in metres."""

import json
import zipfile
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import from_bounds
from scipy import ndimage
from shapely.geometry import LineString
from survey import ARCHIVE, ROOT, sha, utm

HERE = Path(__file__).resolve().parent


def axes():
    assert sha(ROOT / "extract.zip") == ARCHIVE
    with zipfile.ZipFile(ROOT / "extract.zip") as z:
        data = json.loads(z.read("geometry.json"))
    nodes = {p["id"]: np.array(utm(p["lon"], p["lat"])) for p in data["nodes"]}
    out = {}
    for r, line in zip(data["elements"], data["lines"], strict=True):
        if len(line) < 2:
            continue
        xy = np.array(utm(*np.array(line).T)).T
        if np.linalg.norm(xy[-1] - nodes[r["up"]]) < np.linalg.norm(
            xy[0] - nodes[r["up"]]
        ):
            xy = xy[::-1]
        out[r["id"]] = (LineString(xy), r)
    return out


def height(file, x, y):
    with rasterio.open(file) as ds:
        assert ds.crs.to_epsg() == 26910 and ds.transform.e < 0
        win = (
            from_bounds(
                x.min() - 12, y.min() - 12, x.max() + 12, y.max() + 12, ds.transform
            )
            .round_offsets()
            .round_lengths()
        )
        z = ds.read(1, window=win, boundless=True, masked=True).filled(np.nan)
        ix, iy = (~ds.window_transform(win)) * (x, y)
        return ndimage.map_coordinates(
            z, [iy - 0.5, ix - 0.5], order=0, mode="constant", cval=np.nan
        )


def terrain(x, y, zone):
    h = height("t" + str(zone) + ".tif", x, y)
    return np.where(np.isfinite(h), h, height("grid.tif", x, y)), np.isfinite(h)
