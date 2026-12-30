"""Compare map paths with nominal widths and DWR terrain on the native 10 m grid."""

import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import rasterio
import shapely as sh
from replay import digest
from scipy.ndimage import label
from shapely.geometry import shape
from terrain import DEM, LINES, REGION, UTM, axes

SITES = (117, 120, 121, 264)


def landscape(inputs):
    archive = inputs / "extract.zip"
    dem = inputs / "dem.zip"
    if digest(archive) != LINES or digest(dem) != DEM:
        raise ValueError("Unverified geometry")
    with ZipFile(archive) as bundle:
        info = json.loads(bundle.read("geometry.json"))
    channels = {r["id"]: r for r in info["elements"] if r["id"] in SITES}
    (pool,) = [r for r in info["pools"] if r["id"] == "franks_tract"]
    px, py = UTM(*np.asarray(pool["points"]).T)
    n = next(n for n in info["nodes"] if n["id"] == 102)
    x0, y0 = UTM(n["lon"], n["lat"])
    with (
        ZipFile(dem) as src,
        rasterio.io.MemoryFile(src.read("dem_delta_10m_20250312.tif")) as memory,
        memory.open() as raster,
    ):
        assert raster.res == (10, 10)
        a, b = raster.index(x0 - 6200, y0 + 5000)
        z = raster.read(1, window=rasterio.windows.Window(b, a, 1000, 840))
        x = raster.xy(a, b)[0] + 10 * np.arange(z.shape[1])
        y = raster.xy(a, b)[1] - 10 * np.arange(z.shape[0])
    box = sh.box(x[0], y[-1], x[-1], y[0])
    lines = axes(archive, box)
    source = REGION / "display_water.json"
    shape0 = shape(
        json.loads(source.read_bytes())["geojson"]["features"][0]["geometry"]
    )
    water = sh.transform(shape0, UTM, interleaved=False)
    sh.prepare(water)
    mapped = sh.contains_xy(water, x[None, :], y[:, None])
    return (
        x,
        y,
        z,
        channels,
        pool,
        np.array([px, py]),
        lines,
        mapped,
        (x0, y0),
        digest(source),
    )


def positions(x, y, s, t):
    col = np.rint((s - x[0]) / 10).astype(int)
    row = np.rint((y[0] - t) / 10).astype(int)
    if np.any((col < 0) | (col >= len(x)) | (row < 0) | (row >= len(y))):
        raise ValueError("Outside study window")
    return row, col


def width(below):
    center = len(below) // 2
    if not below[center]:
        return 0, False
    a = b = center
    while a > 0 and below[a - 1]:
        a -= 1
    while b + 1 < len(below) and below[b + 1]:
        b += 1
    return 10 * (b - a + 1), a == 0 or b == len(below) - 1


def transect(line, fraction):
    d = line.length * fraction
    p = line.interpolate(d)
    v = (
        np.array(line.interpolate(d + 30).coords[0])
        - line.interpolate(d - 30).coords[0]
    )
    v = np.array([v[1], -v[0]]) / np.linalg.norm(v)
    return np.array(p.coords[0])[:, None] + v[:, None] * np.arange(-600, 601, 10)


def classify(data):
    x, y, z, ch, p, pp, lines, mapped, origin, sha = data
    masks = {
        "mapped": mapped,
        "below_zero": (z < 0) & (abs(z) < 200),
        "below_half": (z < 0.5) & (abs(z) < 200),
    }
    loc = positions(x, y, *pp)
    h = positions(x, y, *origin)
    points = sh.points(*pp)
    out = {
        "terrain": DEM,
        "archive": LINES,
        "water": sha,
        "pool_points": len(points),
        "junction": list(origin),
        "area_m2": p["area_m2"],
        "openings": p["nodes"],
        "samples": {},
    }
    cover = []
    for n in SITES:
        line = lines[n]
        r = ch[n]
        pts = sh.line_interpolate_point(line, np.arange(5.0, line.length, 10.0))
        path = positions(x, y, *sh.get_coordinates(pts).T)
        ppdist = sh.distance(points, line)
        inside = ppdist <= r["width_m"] / 2.0
        cover.append(inside)
        k = {
            "chain_length_m": line.length,
            "nominal": r,
            "axis_elevation_median_m": float(np.median(z[path])),
            "points_inside_nominal": int(inside.sum()),
            "profiles": {},
        }
        for kind, mask in masks.items():
            b = {
                "axis_fraction": float(mask[path].mean()),
                "width_m": [],
                "censored": [],
            }
            for f in np.arange(0.15, 0.9, 0.1):
                ix = positions(x, y, *transect(line, f))
                w, c = width(mask[ix])
                b["width_m"].append(w)
                b["censored"].append(c)
            k["profiles"][kind] = b
        out["samples"][n] = k
    out["unique_points_in_strips"] = int(np.any(cover, axis=0).sum())
    out["support"] = {}
    for kind, mask in masks.items():
        connected, _ = label(mask)
        cid = connected[h]
        out["support"][kind] = {
            "pool_in_water": int(mask[loc].sum()),
            "junction_wet": bool(cid),
            "pool_reached": int((connected[loc] == cid).sum()) if cid else 0,
        }
    return out


if __name__ == "__main__":
    inputs, out = map(Path, sys.argv[1:3])
    result = classify(landscape(inputs))
    (out / "survey.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result["support"], result["unique_points_in_strips"])
    for n, r in result["samples"].items():
        print(n, round(r["axis_elevation_median_m"], 2), r["points_inside_nominal"])
        for k, m in r["profiles"].items():
            print(k, round(m["axis_fraction"], 3), m["width_m"], sum(m["censored"]))
