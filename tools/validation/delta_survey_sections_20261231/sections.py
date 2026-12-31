"""Transverse connected sections on the assigned waterway in UTM zone 10N."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

import numpy as np
from pyproj import Transformer
import rasterio

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "delta_channel_sampling_20261231"))
from seal import STATIONS, digest, read, require, write

DEM = "6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a"
LEVELS = {"mid": .5, "low": 0., "high": 1.}
CRS = Transformer.from_crs(4326, 26910, always_xy=True)


def locate(line, point):
    """Nearest point on the named line, with a tangent averaged over a 100 m chord."""
    delta = np.diff(line, axis=0)
    lens = np.linalg.norm(delta, axis=1)
    f = np.clip(np.divide(np.sum((point - line[:-1]) * delta, axis=1), lens * lens,
                          out=np.zeros_like(lens), where=lens > 0), 0, 1)
    q = line[:-1] + delta * f[:, None]
    slot = int(np.argmin(np.linalg.norm(q - point, axis=1)))
    axis = np.r_[0., np.cumsum(lens)]
    at = float(axis[slot] + f[slot] * lens[slot])
    def vertex(pos):
        return np.array([np.interp(pos, axis, k) for k in line.T])
    chord = vertex(at + 50.) - vertex(at - 50.)
    require(np.linalg.norm(chord) > 0., "empty chord")
    vector = chord / np.linalg.norm(chord)
    normal = np.array([-vector[1], vector[0]])
    return q[slot], normal, at, float(axis[-1])


def cross_section(x, z, cells, offset, plane):
    """One connected wetted span. Subpixel steps are not independent terrain samples."""
    width = x[1] - x[0]
    centre = int(np.argmin(abs(x)))
    wet = z < plane
    if not wet[centre] or not np.isfinite(z[centre]):
        return dict(status="axis dry or missing")
    left = np.flatnonzero(~wet & (x < 0))
    right = np.flatnonzero(~wet & (x > 0))
    if not len(left) or not len(right):
        return dict(status="truncated")
    lo, hi = left[-1] + 1, right[0]
    if not np.isfinite(z[lo - 1:hi + 1]).all():
        return dict(status="missing bed or bank")
    pixels = len(np.unique(cells[lo:hi]))
    start, stop = x[lo] - width / 2, x[hi - 1] + width / 2
    edge = float(min(offset - start, stop - offset))
    row = dict(status="accepted", span_m=float(stop - start), pixels=pixels, bank_margin_m=edge,
               area_m2=float(np.sum(plane - z[lo:hi]) * width), deepest_m=float(plane - z[lo:hi].min()),
               minimum_offset_m=float(start), maximum_offset_m=float(stop))
    if pixels < 3:
        row.update(status="sparse")
    elif edge < -10.:
        row.update(status="outside span")
    return row


def verify(cycle, terrain, output):
    require(digest(terrain) == DEM, "unexpected terrain")
    paths = [d / "geometry/delta.json" for d in (cycle, cycle / "versions/ours")]
    controls, model = [read(f) for f in paths]
    mapping = read(STATIONS)["mapping"]
    records = {}
    with rasterio.open("zip://" + str(terrain.resolve()) + "!dem_delta_10m_20250312.tif") as raster:
        require(raster.crs.to_epsg() == 26910 and raster.res == (10., 10.), "terrain axis")
        bed = raster.read(1)
        for site, station in mapping.items():
            if not station["eligible"] or max(station[k]["assignment_m"] for k in ("model", "reference")) > 300:
                continue
            i, j = station["model"]["index"], station["reference"]["index"]
            elem = model["elements"][i]
            require(station["channel"] == elem["id"] == controls["elements"][j]["id"], "identity")
            require(model["lines"][i] == controls["lines"][j], "different centreline")
            poly = np.column_stack(CRS.transform(*np.asarray(model["lines"][i]).T))
            point = np.array(CRS.transform(*station["point"]))
            origin, normal, at, length = locate(poly, point)
            offset = float((point - origin) @ normal)
            vec = np.arange(-2500., 2501., 2.)
            points = origin + vec[:, None] * normal
            rows, cols = (
                np.floor((raster.bounds.top - points[:, 1]) / 10).astype(int),
                np.floor((points[:, 0] - raster.bounds.left) / 10).astype(int))
            inside = (rows >= 0) & (cols >= 0) & (rows < bed.shape[0]) & (cols < bed.shape[1])
            z = np.full(len(rows), np.nan)
            z[inside] = bed[rows[inside], cols[inside]]
            z[z == raster.nodata] = np.nan
            cells = rows * bed.shape[1] + cols
            py, px = raster.index(*point)
            gauge = float(bed[py, px]) if 0 <= py < bed.shape[0] and 0 <= px < bed.shape[1] else np.nan
            stations = {k: cross_section(vec, z, cells, offset, h) for k, h in LEVELS.items()}
            adjacent = {k: [e["id"] for e in model["elements"] if elem[k] in (e["up"], e["down"])]
                        for k in ("up", "down")}
            records[site] = dict(id=elem["id"], connected=adjacent, at_m=at, marker_lonlat=station["point"],
                                 line_length_m=length, offset_left_m=offset, assigned_m=station["distance_m"],
                                 model_width_m=elem["width_m"], projected_fraction=at / length,
                                 bed_at_marker_m=gauge if np.isfinite(gauge) and gauge != raster.nodata else None,
                                 registered_cohort=station["cohort"], planes=stations)
    require(len(records) == 34, "unexpected qualified count")
    write(output, dict(elevations_navd88_m=LEVELS, dem=DEM, stations=digest(STATIONS),
                       fields=[digest(f) for f in paths], cross_sections=records))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("cycle", "terrain", "output"):
        p.add_argument(arg, type=Path)
    verify(**vars(p.parse_args()))
