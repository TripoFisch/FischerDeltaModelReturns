"""Survey the mouth using local terrain and two independent shoreline products."""

import csv
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import rasterio
import shapely as sh
import terrain
from scipy.ndimage import label
from terrain import UTM, digest

BASE = Path(__file__).resolve().parents[1]
WATER = "a88cf7d04a0e10accf2dc4ba5e200e670305873c0b54b708a0fb0e7570542dbf"
ESI = "aba1b0b708f3413d315f55b7d42868438252b6df8a2bc85c8f91944570281934"
STEP = 10
DEEP = 19 * 0.3048


def survey(inputs, web):
    station = web / "11455780.csv"
    (source,) = [
        r
        for r in json.loads(
            (BASE / "delta_ssc_field_20261230/sources.json").read_bytes()
        )
        if r["file"] == station.name
    ]
    archive = inputs / "extract.zip"
    dem = inputs / "dem.zip"
    water = terrain.REGION / "display_water.json"
    esi = terrain.REGION / "shoreline_esi.json"
    files = {
        station: source["sha256"],
        archive: terrain.LINES,
        dem: terrain.DEM,
        water: WATER,
        esi: ESI,
    }
    for path, value in files.items():
        if digest(path) != value:
            raise ValueError("Unrecognized input " + path.name)
    with station.open() as f:
        sites = {
            (
                r["Location_Identifier"],
                r["Location_Longitude"],
                r["Location_Latitude"],
                r["Location_HorzCoordReferenceSystemDatum"],
            )
            for r in csv.DictReader(f)
        }
    ((site, lon, lat, datum),) = sites
    if site != "USGS-11455780" or datum != "NAD83":
        raise ValueError("Position not established")
    sensor = np.array(UTM(float(lon), float(lat)))
    with ZipFile(archive) as f:
        network = json.loads(f.read("geometry.json"))
    nodes = {r["id"]: r for r in network["nodes"]}
    channels = {r["id"]: r for r in network["elements"]}
    node = nodes[channels[441]["down"]]
    if node["kind"] != "stage_boundary":
        raise ValueError("Mouth not at stage node")
    stage = np.array(UTM(node["lon"], node["lat"]))
    # Cover all three comparison sections plus a margin for adjacent axes.
    with rasterio.open("zip://" + str(dem) + "!dem_delta_10m_20250312.tif") as raster:
        if raster.crs.to_epsg() != 26910 or tuple(raster.res) != (STEP, STEP):
            raise ValueError("Raster projection mismatch")
        rr, cc = raster.index(*stage)
        half = 510
        window = rasterio.windows.Window(cc - half, rr - half, 2 * half, 2 * half)
        z = raster.read(1, window=window).astype(float)
        x0, y0 = raster.xy(rr - half, cc - half)
    xx = x0 + np.arange(z.shape[1]) * STEP
    yy = y0 - np.arange(z.shape[0]) * STEP
    x, y = xx[None, :], yy[:, None]
    bounds = sh.box(xx[0], yy[-1], xx[-1], yy[0])
    axes = terrain.axes(archive, bounds.buffer(5000))
    existing = np.zeros(z.shape, dtype=bool)
    local = {}
    for k, line in axes.items():
        region = line.buffer(channels[k]["width_m"] / 2, cap_style="flat")
        if region.intersects(bounds):
            sh.prepare(region)
            wet = sh.contains_xy(region, x, y)
            existing |= wet
            local[k] = wet
    polygon = sh.geometry.shape(
        json.loads(water.read_bytes())["geojson"]["features"][0]["geometry"]
    )
    shore = sh.transform(polygon, UTM, interleaved=False)
    sh.prepare(shore)
    mapped = sh.contains_xy(shore, x, y)
    point = sh.Point(sensor)
    near_order = sorted(axes, key=lambda k: axes[k].distance(point))
    axis = axes[441]
    axis_start = np.array(axis.coords[0])
    axis_end = np.array(axis.coords[-1])
    assert np.linalg.norm(axis_end - stage) < 1.0
    profiles = {
        "sensor": sensor,
        "to_441_head": axis_start,
        "on_441": np.array(axis.interpolate(axis.project(point)).coords[0]),
        "four_km": stage
        + 4000 * (axis_start - stage) / np.linalg.norm(axis_start - stage),
    }
    # ESI lines are not closed polygons. Use them only to check existing banks.
    coastal = []
    for item in json.loads(esi.read_bytes())["lines"]:
        arr = np.asarray(item["line"])
        if len(arr) >= 2 and np.any(
            (abs(arr[:, 0] - float(lon)) < 0.08) & (abs(arr[:, 1] - float(lat)) < 0.06)
        ):
            line = sh.transform(sh.LineString(arr), UTM, interleaved=False)
            if line.intersects(bounds):
                coastal.append(line.intersection(bounds))
    if not coastal:
        raise ValueError("No independent bank features")
    banks = sh.GeometryCollection(coastal)

    def depths(pt):
        j = int(np.argmin(abs(xx - pt[0])))
        i = int(np.argmin(abs(yy - pt[1])))
        return {
            "terrain_m": z[i, j] if abs(z[i, j]) < 200 else None,
            "mapped": bool(mapped[i, j]),
            "esi_distance_m": banks.distance(sh.Point(pt)),
        }

    report = {
        "files": {p.name: v for p, v in files.items()},
        "site_url": source["url"],
        "station": [float(lon), float(lat)],
        "stage": [node["lon"], node["lat"]],
        "station_support": depths(sensor),
        "stage_support": depths(stage),
        "axis_m": axis.length,
        "projected_station_from_stage_m": axis.length - axis.project(point),
        "stage_to_station_m": np.linalg.norm(sensor - stage),
        "nearest_axes_m": {k: axes[k].distance(point) for k in near_order[:4]},
        "model_width_m": channels[441]["width_m"],
        "model_length_m": channels[441]["end_m"],
        "esi_features": len(coastal),
        "esi_length_km": banks.length / 1000,
    }
    return report, z, mapped, x, y, stage, profiles, existing, local


def reach(stage, target, x, y, half_width):
    unit = (target - stage) / np.linalg.norm(target - stage)
    long = unit[0] * (x - stage[0]) + unit[1] * (y - stage[1])
    cross = unit[0] * (y - stage[1]) - unit[1] * (x - stage[0])
    return (
        (long >= 0)
        & (long < np.linalg.norm(target - stage))
        & (abs(cross) <= half_width),
        long,
        cross,
    )


def linked(wet, along, cross, length):
    """The first 50 m is the source. Never select an arbitrary distant patch."""
    labels, _ = label(wet)
    seed = wet & (along < 50) & (abs(cross) < 100)
    arrival = wet & (along > length - 50)
    if not seed.any():
        return np.zeros_like(wet), False
    start = labels.flat[np.argmin(np.where(seed, along**2 + cross**2, np.inf))]
    connected = labels == start
    return connected, bool((connected & arrival).any())


def measure(z, mapped, x, y, stage, end, existing, local, half_width):
    length = float(np.linalg.norm(end - stage))
    bound, u, v = reach(stage, end, x, y, half_width)
    valid = np.abs(z) < 200
    if any(edge.any() for edge in (bound[0], bound[-1], bound[:, 0], bound[:, -1])):
        raise ValueError("Section outside map")
    measures = {
        "span_m": length,
        "half_width_m": half_width,
        "missing_m2": int((bound & ~valid).sum()) * 100,
        "cuts": {},
    }
    for elev in (0.0, 0.5, 1.0):
        broad = bound & valid & (z < elev)
        depth = np.where(broad, elev - z, 0.0)
        table = measures["cuts"][str(elev)] = {}
        for tag, wet in (("terrain", broad), ("shore", broad & mapped)):
            whole, crosses = linked(wet, u, v, length)
            lower, reaches = linked(wet & (depth > DEEP), u, v, length)
            bank = whole & ~existing
            counts = np.bincount(
                (u[whole] // 50).astype(int), minlength=int(length // 50)
            )
            widths = counts[: int(length // 50)] * STEP**2 / 50

            def volume(mask, threshold=0.0, depth=depth):
                return np.maximum(depth[mask] - threshold, 0.0).sum() * STEP**2

            table[tag] = {
                "area_m2": int(whole.sum()) * 100,
                "connected_m3": volume(whole),
                "through": crosses,
                "water_below_sensor_height_m3": volume(lower, DEEP),
                "deep_through": reaches,
                "uncounted_nearby_m3": volume(bank),
                "uncounted_deep_m3": volume(lower & bank, DEEP),
                "lower_half_m3": volume(whole) / 2,
                "new_lower_half_m3": volume(bank) / 2,
                "elevation_water_off_map_m2": int((broad & ~mapped).sum()) * 100,
                "mapped_but_high_m2": int((mapped & bound & valid & ~broad).sum())
                * 100,
                "footprints_overlap_m3": {
                    k: volume(whole & ix)
                    for k, ix in local.items()
                    if np.any(whole & ix)
                },
                "width_min_med_max_m": np.percentile(widths, [0, 50, 100]).tolist(),
                "measured_section_m2": volume(whole) / length,
            }
    return measures


def run(inputs, web):
    out, z, mapped, x, y, stage, ends, existing, local = survey(inputs, web)
    out["sections"] = {
        k: measure(z, mapped, x, y, stage, end, existing, local, 2500.0)
        for k, end in ends.items()
    }
    out["sections"]["narrow"] = measure(
        z,
        mapped,
        x,
        y,
        stage,
        ends["to_441_head"],
        existing,
        local,
        out["model_width_m"] / 2,
    )
    return out


if __name__ == "__main__":
    data = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    print({k: v for k, v in data.items() if k not in ("sections", "files", "site_url")})
    for k, v in data["sections"].items():
        for cut in ("0.0", "0.5", "1.0"):
            s = v["cuts"][cut]["shore"]
            print(
                k,
                cut,
                int(v["span_m"]),
                *(
                    round(s[f] / 1e6, 2)
                    for f in (
                        "connected_m3",
                        "lower_half_m3",
                        "new_lower_half_m3",
                        "water_below_sensor_height_m3",
                    )
                ),
                s["through"],
                s["deep_through"],
            )
