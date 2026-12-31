"""Corroboration only. Never replace the registered 10 m terrain selections."""
import argparse
from pathlib import Path

import numpy as np
import rasterio
from rasterio.windows import Window

from sections import CRS, LEVELS, cross_section, digest, locate, read, require, write


def measure(raster, line, marker):
    require(raster.crs.to_epsg() == 26910 and raster.res == (2., 2.), "other coordinate basis")
    row, col = raster.index(*marker)
    record = {"bounds": list(raster.bounds), "resolution": raster.res}
    if not (0 <= row < raster.height and 0 <= col < raster.width):
        return dict(record, status="outside grid")
    # Read just the station neighbourhood. Do not fill dry or missing pixels.
    point, normal, at, length = locate(line, marker)
    x = np.arange(-1200., 1201., .5)
    xy = point + x[:, None] * normal
    rows = np.floor((raster.bounds.top - xy[:, 1]) / 2).astype(int)
    cols = np.floor((xy[:, 0] - raster.bounds.left) / 2).astype(int)
    valid = (rows >= 0) & (rows < raster.height) & (cols >= 0) & (cols < raster.width)
    lo_x, hi_x = min(col, cols[valid].min()), max(col, cols[valid].max())
    lo_y, hi_y = min(row, rows[valid].min()), max(row, rows[valid].max())
    window = Window(lo_x, lo_y, hi_x - lo_x + 1, hi_y - lo_y + 1)
    bed = raster.read(1, window=window, masked=True).astype(float).filled(np.nan)
    z = np.full(len(x), np.nan)
    z[valid] = bed[rows[valid] - lo_y, cols[valid] - lo_x]
    cells = rows * raster.width + cols
    offset = float((marker - point) @ normal)
    marker_z = bed[row - lo_y, col - lo_x]
    profile = {}
    for label, height in LEVELS.items():
        row_data = cross_section(x, z, cells, offset, height)
        if row_data["status"] == "accepted" and row_data["bank_margin_m"] < -2.:
            row_data["status"] = "outside span"
        profile[label] = row_data
    local = z[abs(x - offset) <= 10]
    return dict(record, status="in grid", planes=profile, line_fraction=at / length,
                marker_bed_m=float(marker_z) if np.isfinite(marker_z) else None,
                local_min_m=float(np.nanmin(local)) if np.isfinite(local).any() else None,
                local_finite=int(np.isfinite(local).sum()))


def corroborate(cycle, survey, main, extra, output):
    base = cycle / "versions/ours/geometry/delta.json"
    src = read(survey)
    require(src["fields"][1] == digest(base), "different sampling axis")
    grid = read(base)
    rows = {}
    for tag, directory in (("initial", main), ("supplement", extra)):
        for site, receipt in read(directory / "source.json").items():
            path = directory / Path(receipt["url"]).name
            require(receipt["sha256"] == digest(path), "changed terrain")
            station = src["cross_sections"][site]
            marker = np.array(CRS.transform(*station["marker_lonlat"]))
            j, = [n for n, e in enumerate(grid["elements"]) if e["id"] == station["id"]]
            line = np.column_stack(CRS.transform(*np.asarray(grid["lines"][j]).T))
            tif, = receipt["geotiffs"]
            with rasterio.open("zip://" + str(path.resolve()) + "!" + tif) as raster:
                record = measure(raster, line, marker)
            rows[tag + "_" + site] = dict(record, source=receipt)
    write(output, rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("cycle", "survey", "main", "extra", "output"):
        p.add_argument(name, type=Path)
    corroborate(**vars(p.parse_args()))
