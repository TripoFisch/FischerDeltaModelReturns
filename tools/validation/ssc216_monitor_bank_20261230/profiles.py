"""Terrain-only monitoring support. Uses location columns from the old field archive."""

import csv
import json
import sys
import tomllib
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import rasterio
import section
import shapely as sh
import terrain

IDS = {"OH4": "11313315", "HOL": "11313431", "TRN": "11311300"}
X = np.arange(-1000, 1001, 10, dtype=float)
CENTER = 100


def locations(web):
    base = section.BASE
    manifest = json.loads((base / "delta_ssc_field_20261230/sources.json").read_bytes())
    previous = json.loads((base / "delta_ssc_checks_20261230/gauges.json").read_bytes())
    overlay = terrain.REGION / "overlays.toml"
    if terrain.digest(overlay) != previous["overlays_sha256"]:
        raise ValueError("Overlay changed")
    result = {}
    for site, number in IDS.items():
        path = web / (number + ".csv")
        (item,) = [z for z in manifest if z["file"] == path.name]
        if terrain.digest(path) != item["sha256"]:
            raise ValueError("Changed field archive")
        with path.open(encoding="utf-8-sig", newline="") as f:
            places = {
                tuple(
                    r[k]
                    for k in (
                        "Location_Identifier",
                        "Location_Longitude",
                        "Location_Latitude",
                        "Location_HorzCoordReferenceSystemDatum",
                    )
                )
                for r in csv.DictReader(f)
            }
        ((i, lon, lat, datum),) = places
        if i != "USGS-" + number or datum != "NAD83":
            raise ValueError("Location not established")
        position = previous["stations"][site]
        result[site] = {
            "sample": (float(lon), float(lat)),
            "overlay": position["station_xy"],
            "source": item["sha256"],
            "site_id": i,
            "reference": position,
        }
    return result


def section_slice(z, wet, level, marker):
    """Width and normalized uniform-roughness velocity for the connected strip."""
    depth = level - z
    valid = wet & (depth > 0) & (abs(z) < 200.0)
    seed = np.flatnonzero(valid & (abs(X) <= 30.0))
    if not len(seed):
        return {"status": "no_wet_axis"}
    mid = seed[np.argmin(abs(X[seed]))]
    left = right = mid
    while left and valid[left - 1]:
        left -= 1
    while right < len(z) - 1 and valid[right + 1]:
        right += 1
    if not left or right == len(z) - 1:
        return {"status": "unbounded"}
    band = depth[left : right + 1]
    area = 10 * band.sum()
    factor = (band ** (5 / 3)).sum() / band.sum()
    slot = int(np.argmin(abs(X - marker)))
    inside = bool(left <= slot <= right and abs(marker - X[slot]) <= 5)
    return {
        "status": "usable",
        "width_m": 10 * len(band),
        "section_m2": area,
        "depth_mean_m": band.mean(),
        "depth_max_m": band.max(),
        "seed_m": X[mid],
        "marker_cross_m": float(marker),
        "inside": inside,
        "velocity_ratio": depth[slot] ** (2 / 3) / factor if inside else None,
        "section_bank_m": min(marker - X[left] + 5, X[right] + 5 - marker)
        if inside
        else None,
    }


def coordinates(axis, s, reach):
    p = np.array(axis.interpolate(s).coords[0])
    high = np.array(axis.interpolate(min(axis.length, s + reach)).coords[0])
    low = np.array(axis.interpolate(max(0, s - reach)).coords[0])
    delta = high - low
    if np.linalg.norm(delta) < 1.0:
        raise ValueError("Vanishing tangent")
    normal = np.array([-delta[1], delta[0]]) / np.linalg.norm(delta)
    return p, normal


def profile(axis, s, location, dem, shore):
    results = {}
    for reach in (50, 100):
        for shift in (-50, 0, 50):
            key = f"{reach}_{shift}"
            if not 0 <= s + shift <= axis.length:
                results[key] = {"status": "outside"}
                continue
            p, normal = coordinates(axis, s + shift, reach)
            mark = (location - p) @ normal
            coords = p + X[:, None] * normal
            z = np.array([v[0] for v in dem.sample(coords)], float)
            water = sh.contains_xy(shore, *coords.T)
            results[key] = {
                f"{name}_{h}": section_slice(z, mask, h, mark)
                for name, mask in (("ground", np.ones_like(water)), ("mapped", water))
                for h in (0.0, 0.5, 1.0)
            }
    return results


def stable(data):
    base = [
        v for name, table in data.items() if name.endswith("_0") for v in table.values()
    ]
    nominal = data["50_0"]["mapped_0.5"].get("velocity_ratio")
    usable = [v["velocity_ratio"] for v in base if v.get("inside")]
    if nominal is None or len(usable) < 12:
        return "incomplete"
    if nominal > 1.20 and min(usable) > 1.0:
        return "faster"
    if nominal < 0.80 and max(usable) < 1.0:
        return "slower"
    return "unsupported"


def run(inputs, web):
    meta = locations(web)
    water = terrain.REGION / "display_water.json"
    shorefile = terrain.REGION / "shoreline_esi.json"
    archive = inputs / "extract.zip"
    surface = inputs / "dem.zip"
    files = {
        water: section.WATER,
        shorefile: section.ESI,
        archive: terrain.LINES,
        surface: terrain.DEM,
    }
    if any(terrain.digest(path) != expected for path, expected in files.items()):
        raise ValueError("Changed geography")
    with ZipFile(archive) as stream:
        channel = {
            r["id"]: r for r in json.loads(stream.read("geometry.json"))["elements"]
        }
    setup = tomllib.loads((terrain.REGION / "dsm2.toml").read_text())
    specs = {s["site"]: s for s in setup["sediment_checks"]}
    center = sh.MultiPoint([terrain.UTM(*v["overlay"]) for v in meta.values()])
    bounds = center.envelope.buffer(4000)
    traces = terrain.axes(archive, bounds)
    polygon = sh.geometry.shape(
        json.loads(water.read_bytes())["geojson"]["features"][0]["geometry"]
    )
    shore = sh.transform(polygon, terrain.UTM, interleaved=False)
    sh.prepare(shore)
    edges = shore.boundary
    bank = []
    for item in json.loads(shorefile.read_bytes())["lines"]:
        line = item["line"]
        if len(line) >= 2:
            ll = sh.transform(sh.LineString(line), terrain.UTM, interleaved=False)
            if ll.intersects(bounds):
                bank.append(ll)
    # Sensitivity shoreline lines do not cover the whole Delta.
    esi = sh.GeometryCollection(bank) if bank else None
    report = {}
    with rasterio.open("zip://" + str(surface) + "!dem_delta_10m_20250312.tif") as dem:
        if dem.crs.to_epsg() != 26910 or tuple(dem.res) != (10, 10):
            raise ValueError("Raster registration")
        for s, spec in meta.items():
            k = specs[s]["channel"]
            r = channel[k]
            length = r["end_m"] - r["start_m"]
            position = 0.3048 * specs[s]["distance"]
            assert 0 <= position <= length and k == spec["reference"]["channel"]
            assert abs(position - spec["reference"]["output_distance_m"]) < 0.001
            axis = traces[k]
            modeled = position / length * axis.length
            pts = {
                tag: sh.Point(terrain.UTM(*spec[tag])) for tag in ("overlay", "sample")
            }
            direct = pts["overlay"].distance(pts["sample"])
            data = report[s] = {
                "locations": spec,
                "channel": k,
                "width_m": r["width_m"],
                "length_m": length,
                "mapped_length_m": axis.length,
                "nominal_m": position,
                "separation_m": direct,
            }
            pts["nominal"] = axis.interpolate(modeled)
            for label, pt in pts.items():
                at = axis.project(pt)
                loc = np.array(pt.coords[0])
                z = float(next(dem.sample([loc]))[0])
                closest = min(traces, key=lambda j: traces[j].distance(pt))
                cuts = profile(axis, at, loc, dem, shore)
                data[label] = {
                    "axis_distance_m": pt.distance(axis),
                    "along_m": at,
                    "hydraulic_m": at * length / axis.length,
                    "offset_m": at * length / axis.length - position,
                    "closest": closest,
                    "closest_distance_m": pt.distance(traces[closest]),
                    "terrain_m": z if abs(z) < 200 else None,
                    "mapped": bool(shore.contains(pt)),
                    "bank_distance_m": pt.distance(edges),
                    "esi_m": pt.distance(esi) if esi is not None else None,
                    "support": stable(cuts),
                    "cuts": cuts,
                }
            errors = np.array([data[v]["offset_m"] for v in ("sample", "overlay")])
            data["both_directional_100m"] = bool(
                min(errors) > 100 or max(errors) < -100
            )
            data["longitudinal_separation_m"] = abs(
                data["sample"]["along_m"] - data["overlay"]["along_m"]
            )
    return {"sources": {p.name: h for p, h in files.items()}, "stations": report}


if __name__ == "__main__":
    report = run(*map(Path, sys.argv[1:3]))
    Path(sys.argv[3]).write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    for site, z in report["stations"].items():
        print(site, z["separation_m"], z["length_m"], z["mapped_length_m"])
        for kind in ("overlay", "sample", "nominal"):
            a = z[kind]
            print(
                kind,
                *(
                    round(a[k], 2) if a[k] is not None else None
                    for k in (
                        "axis_distance_m",
                        "offset_m",
                        "terrain_m",
                        "bank_distance_m",
                        "esi_m",
                    )
                ),
                a["mapped"],
                a["support"],
                a["cuts"]["50_0"]["mapped_0.5"].get("velocity_ratio"),
            )
