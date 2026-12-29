"""Geographic support at named stations. Never snap a measurement to nearby water."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path

import h5py
import numpy as np
import pyproj
import shapely
from shapely.geometry import LineString, MultiLineString, Point, box, shape

from collect_strait import LEVELS, METERS, RAW, sha
from support_strait import REGION, dump, read

PROJ = pyproj.Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)
SITES = LEVELS + METERS + ("SFB1202",)


def geodata():
    water = json.loads((REGION / "display_water.json").read_bytes())["geojson"]
    clip = box(-123.12, 37.35, -121.83, 38.28)
    # Clip before projection so distant Delta land cannot affect local widths.
    wet = shape(water["features"][0]["geometry"])
    if not wet.is_valid:
        wet = shapely.make_valid(wet, method="structure", keep_collapsed=False)
    local = shapely.transform(wet.intersection(clip), PROJ.transform, interleaved=False)
    coast = json.loads((REGION / "shoreline_esi.json").read_bytes())["lines"]
    state = shapely.transform(
        MultiLineString([i["line"] for i in coast]).intersection(clip),
        PROJ.transform,
        interleaved=False,
    )
    assert (
        local.geom_type in ("Polygon", "MultiPolygon")
        and not local.is_empty
        and not state.is_empty
    )
    return local, state


def metadata():
    rows = read("curr")["stations"] + read("water")["stations"]
    rows += [r for r in read("currpred")["stations"] if r["id"] == "SFB1202"]
    return {
        i["id"]: {"place": i["name"], "lat": i["lat"], "lon": i["lng"]}
        for i in rows
        if i["id"] in SITES
    }


def forecast_names(f):
    labels = [
        s.tobytes().decode().strip().replace("-", "").removeprefix("x")
        for s in f["name_station"][:]
    ]
    return {s: labels.index(s) for s in SITES if labels.count(s) == 1}


def section():
    wet, state = geodata()
    pools = json.loads((REGION / "marsh_storage.json").read_bytes())["areas"]
    local = {
        i["id"]: i
        for i in tomllib.loads((REGION / "marsh.toml").read_text())["station"]
    }
    first = next(
        i["day"] for i in json.loads(Path("cycles.json").read_bytes()) if i["eligible"]
    )
    with h5py.File(RAW / f"forecast-{first}.nc") as f:
        stations = forecast_names(f)
        report = {}
        for s, row in metadata().items():
            p = Point(PROJ.transform(row["lon"], row["lat"]))
            shore = {
                "land_to_wet_m": p.distance(wet),
                "mapped_edge_m": p.distance(wet.boundary),
                "atlas_m": p.distance(state),
                "water_fraction_500m": wet.intersection(p.buffer(500)).area
                / p.buffer(500).area,
            }
            if s in stations:
                j = stations[s]
                lat = float(f["lat"][j])
                lon = (float(f["lon"][j]) + 180) % 360 - 180
                q = Point(PROJ.transform(lon, lat))
                segment = LineString([p, q])
                dry = segment.difference(wet).length
                shore.update(
                    cell_lat=lat,
                    cell_lon=lon,
                    cell_distance_m=segment.length,
                    cell_to_wet_m=q.distance(wet),
                    dry_path_m=dry,
                    within_500m=segment.length <= 500,
                    fully_wet=wet.covers(segment),
                )
            info = {}
            if s in LEVELS:
                raw = read(f"{s}-datum")
                assert raw["OrthometricDatum"] == "NAVD88" and raw["units"] == "meters"
                vals = {i["name"]: float(i["value"]) for i in raw["datums"]}
                offset = vals["MLLW"] - vals["NAVD88"]
                delta = offset - local[s]["mllw"] if s in local else None
                selected = [a for a in pools if a["station"].split()[1] == s]
                components = [unit for a in selected for unit in a.get("units", [])]
                for u in components:
                    assert np.all(np.diff(u["levels"]) > 0) and np.all(
                        np.diff(u["volumes"]) >= 0
                    )
                low, high = [
                    sum(
                        float(
                            np.interp(level - vals["NAVD88"], u["levels"], u["volumes"])
                        )
                        for u in components
                    )
                    for level in [vals["MLLW"], vals["MHHW"]]
                ]
                info = {
                    "mllw_navd88_m": offset,
                    "regional_offset_error_m": delta,
                    "areas": len(selected),
                    "skipped": sum("units" not in a for a in selected),
                    "pools": len(components),
                    "prism_m3": sum(u["prism_m3"] for u in components),
                    "volume_at_MLLW_m3": low,
                    "volume_at_MHHW_m3": high,
                    "eligible": bool(
                        components and delta is not None and abs(delta) <= 0.01
                    ),
                }
            report[s] = dict(**row, **shore, storage=info)
    assert set(report) == set(SITES)
    dump("shore", report)
    dump(
        "geodata",
        {
            n: sha((REGION / n).read_bytes())
            for n in (
                "marsh_storage.json",
                "marsh.toml",
                "display_water.json",
                "shoreline_esi.json",
            )
        },
    )
    for s, r in report.items():
        print(
            s,
            *[
                round(r.get(k, -1), 1)
                for k in ("cell_distance_m", "land_to_wet_m", "dry_path_m", "atlas_m")
            ],
            r.get("fully_wet"),
            r["storage"].get("pools"),
            r["storage"].get("prism_m3"),
        )


if __name__ == "__main__":
    section()
