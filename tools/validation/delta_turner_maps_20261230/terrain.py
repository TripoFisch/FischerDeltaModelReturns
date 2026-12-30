"""Assign connected map cells to the nearest archived channel without overlap."""

import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import rasterio
import shapely as sh
from pyproj import Transformer
from scipy.ndimage import distance_transform_edt, label
from shapely.geometry import shape
from water import HERE, LOCAL, digest

REGION = HERE.parents[2] / "regions/sf-bay-delta"
DEM = "6cdda568e4d5ecd7d42d3c425a1e108fe487417eb8ca6b13319e967df3c7d06a"
LINES = "f6688061a9652f22e9724947c50f14d38b72a279355635c71a6ad5d2491c406b"
UTM = Transformer.from_crs(4326, 26910, always_xy=True).transform
SCALE = 10
NX, NY = 780, 680
TRNFRAC = 1571 * 0.3048 / 1178.3568
BRANCH = (172, 173, 174)


def metadata(directory):
    web = directory / "web"
    provenance = {}
    for file in ("sites.json", "trn.htm"):
        path = web / file
        receipt = json.loads(path.with_suffix(path.suffix + ".meta").read_bytes())
        if digest(path) != receipt["sha256"]:
            raise ValueError("Station record differs")
        provenance[file] = {k: receipt[k] for k in ("sha256", "url", "at")}
    s = " ".join(re.sub("<[^>]*>", " ", (web / "trn.htm").read_text()).split())
    if "Station ID TRN" not in s:
        raise ValueError("Wrong CDEC station")
    xy = {
        k: float(re.search(k + r" (-?[0-9.]+)", s).group(1))
        for k in ("Latitude", "Longitude")
    }
    (site,) = [
        f
        for f in json.loads((web / "sites.json").read_bytes())["features"]
        if f["properties"]["id"] == "USGS-11311300"
    ]
    return (
        {
            "CDEC": (xy["Longitude"], xy["Latitude"]),
            "USGS": tuple(site["geometry"]["coordinates"][:2]),
        },
        provenance,
        site["properties"]["horizontal_positional_accuracy"],
    )


def axes(archive, box):
    with ZipFile(archive) as f:
        g = json.loads(f.read("geometry.json"))
    coords = {x["id"]: sh.Point(*UTM(x["lon"], x["lat"])) for x in g["nodes"]}
    traces = {}
    for rec, line in zip(g["elements"], g["lines"], strict=True):
        if len(line) < 2:
            continue
        projected = sh.transform(sh.LineString(line), UTM, interleaved=False)
        if not projected.intersects(box):
            continue
        ref = coords[rec["up"]]
        if ref.distance(sh.Point(projected.coords[-1])) < ref.distance(
            sh.Point(projected.coords[0])
        ):
            projected = sh.reverse(projected)
        traces[rec["id"]] = projected
    return traces


def prepare(inputs, folder):
    archive = inputs / "extract.zip"
    terrain = inputs / "dem.zip"
    if digest(archive) != LINES or digest(terrain) != DEM:
        raise ValueError("Unexpected geometry vintage")
    ll, provenance, accuracy = metadata(folder)
    stations = {k: sh.Point(*UTM(*p)) for k, p in ll.items()}
    c = stations["CDEC"]
    # A local window, broad enough for both the channel and three inland reaches.
    x0, y0 = (int(c.x // 10) * 10 - 4200, int(c.y // 10) * 10 + 3200)
    x = x0 + 5 + 10 * np.arange(NX)
    y = y0 - 5 - 10 * np.arange(NY)
    window = sh.box(x[0] - 5, y[-1] - 5, x[-1] + 5, y[0] + 5)
    traces = axes(archive, window)
    with (
        ZipFile(terrain) as zipfile,
        rasterio.io.MemoryFile(zipfile.read("dem_delta_10m_20250312.tif")) as memory,
        memory.open() as raster,
    ):
        assert tuple(raster.transform)[:6] == (
            10.0,
            0.0,
            561975.0,
            0.0,
            -10.0,
            4297615.0,
        )
        row, col = raster.index(x0 + 5, y0 - 5)
        grid = raster.read(1, window=rasterio.windows.Window(col, row, NX, NY))
        x = raster.xy(row, col)[0] + 10 * np.arange(NX)
        y = raster.xy(row, col)[1] - 10 * np.arange(NY)
    source = REGION / "display_water.json"
    water = shape(json.loads(source.read_bytes())["geojson"]["features"][0]["geometry"])
    reach = sh.transform(water, UTM, interleaved=False)
    sh.prepare(reach)
    wet = sh.contains_xy(reach, x[None, :], y[:, None])
    valid = np.abs(grid) < 200
    masks = {
        "mapped": wet,
        "dem_zero": valid & (grid < 0),
        "dem_half": valid & (grid < 0.5),
    }
    summary = {
        "sites": {},
        "sources": provenance,
        "usgs_accuracy": accuracy,
        "water_sha256": digest(source),
        "water_grid": [float(x[0]), float(y[0]), NX, NY],
        "terrain_sha256": DEM,
        "archive_sha256": LINES,
        "position_separation_m": c.distance(stations["USGS"]),
    }
    line = traces[172]
    projected = line.interpolate(TRNFRAC, normalized=True)
    for k, p in stations.items():
        summary["sites"][k] = {
            "coordinates": ll[k],
            "distance_to_axis_m": line.distance(p),
            "nearest": min(traces, key=lambda n: traces[n].distance(p)),
            "along_fraction": line.project(p, normalized=True),
            "configured_gap_m": p.distance(projected),
            "on_mapped_water": bool(reach.covers(p)),
        }
    return x, y, traces, stations, masks, summary, grid


def assign(x, y, traces):
    seed = np.zeros((len(y), len(x)), int)
    landward = np.zeros_like(seed, bool)
    for key, line in sorted(traces.items()):
        fraction = np.linspace(0, 1, 1 + int(np.ceil(line.length / 4)))
        a, b = sh.get_coordinates(
            sh.line_interpolate_point(line, fraction, normalized=True)
        ).T
        i = np.rint((y[0] - b) / 10).astype(int)
        j = np.rint((a - x[0]) / 10).astype(int)
        keep = (i >= 0) & (j >= 0) & (i < len(y)) & (j < len(x))
        seed[i[keep], j[keep]] = key
        if key == 172:
            landward[i[keep], j[keep]] = fraction[keep] <= TRNFRAC
    dist, index = distance_transform_edt(seed == 0, sampling=10, return_indices=True)
    nearest = seed[tuple(index)]
    interior = ((nearest == 172) & landward[tuple(index)]) | np.isin(
        nearest, [173, 174]
    )
    return nearest, dist, interior


def connected(mask, x, y, point, selection=None):
    labels, _ = label(mask)
    # A listed station can be ashore. Retain the distance to the nearest wet pixel.
    d2 = (x[None, :] - point.x) ** 2 + (y[:, None] - point.y) ** 2
    chosen = np.argmin(
        np.where(mask if selection is None else mask & selection, d2, np.inf)
    )
    if not labels.flat[chosen] or d2.flat[chosen] > 100**2:
        raise ValueError("No common water within 100 m")
    return labels == labels.flat[chosen], float(np.sqrt(d2.flat[chosen]))


def count_area(x, y, traces, stations, masks, summary, grid):
    key, dist, landward = assign(x, y, traces)
    cells = {}
    for name, (layer, station, shared) in {
        "mapped": ("mapped", "CDEC", False),
        "dem_zero": ("dem_zero", "CDEC", False),
        "dem_half": ("dem_half", "CDEC", False),
        "usgs_zero": ("dem_zero", "USGS", False),
        "usgs_half": ("dem_half", "USGS", False),
        "joint_zero": ("dem_zero", "CDEC", True),
        "joint_half": ("dem_half", "CDEC", True),
    }.items():
        wet, gap = connected(
            masks[layer], x, y, stations[station], masks["mapped"] if shared else None
        )
        record = {"distance_to_water_m": gap}
        for radius in (300, 600):
            active = wet & (dist <= radius)
            areas = {str(k): int((active & (key == k)).sum()) * 100 for k in LOCAL}
            record[str(radius)] = {
                "channel_m2": areas,
                "branch_m2": sum(areas[str(k)] for k in BRANCH),
                "inland_m2": int((active & landward).sum()) * 100,
            }
        cells[name] = record
    summary["areas"] = cells
    summary["axis_lengths_m"] = {str(k): traces[k].length for k in LOCAL}
    parts = {}
    for code in LOCAL:
        line = traces[code]
        coords = np.asarray(line.coords)
        first, last = np.linalg.norm(np.diff(coords, axis=0), axis=1)[[0, -1]]
        samples = sh.get_coordinates(
            sh.line_interpolate_point(line, np.arange(0, line.length, 10))
        )
        cols = np.rint((samples[:, 0] - x[0]) / 10).astype(int)
        rows = np.rint((y[0] - samples[:, 1]) / 10).astype(int)
        ok = (cols >= 0) & (cols < len(x)) & (rows >= 0) & (rows < len(y))
        mapped = masks["mapped"][rows[ok], cols[ok]]
        parts[str(code)] = {
            "first_m": first,
            "last_m": last,
            "inside_length_m": line.length - first - last,
            "samples": len(mapped),
            "inside_water": int(mapped.sum()),
        }
    summary["axis_ends"] = parts
    raw = sh.LineString(list(traces[172].coords)[1:-1])
    marker = raw.interpolate(TRNFRAC, normalized=True)
    summary["without_terminal_segments_m"] = {
        k: marker.distance(p) for k, p in stations.items()
    }
    if abs(raw.length - 1178.3568) > 1:
        raise ValueError("A display path no longer matches this reach")
    alt = raw.interpolate(1270 * 0.3048 / 1178.3568, normalized=True)
    summary["alternate_position_m"] = {k: alt.distance(p) for k, p in stations.items()}
    summary["inner_projection_m"] = {k: raw.project(p) for k, p in stations.items()}
    return summary


if __name__ == "__main__":
    info = prepare(Path(sys.argv[1]), Path(sys.argv[2]))
    summary = count_area(*info)
    print(summary["inner_projection_m"], summary["alternate_position_m"])
    Path(sys.argv[3]).write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
