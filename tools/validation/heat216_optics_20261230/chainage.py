"""Compare public instrument coordinates and registered hydraulic stations."""

import hashlib
import json
import os
import tomllib
from pathlib import Path
from zipfile import ZipFile

import shapely as sh
from pyproj import Transformer

HERE = Path(__file__).resolve().parent
REGION = HERE.parents[2] / "regions/sf-bay-delta"
SETTINGS = REGION / "dsm2.toml"
AXIS = REGION / "overlays.toml"
EARLIER = HERE.parent / "delta_turner_maps_20261230/map.json"
UTM = Transformer.from_crs(4326, 32610, always_xy=True).transform


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def station_list():
    cfg = tomllib.loads(SETTINGS.read_text())
    stations = {
        name: {row["site"]: row for row in records}
        for name, records in [
            ("ec", cfg["assimilation"]["stations"]),
            ("temperature", cfg["temp_checks"]),
            ("sediment", cfg["sediment_checks"]),
        ]
    }
    coords = {
        v["site"]: (v["lon"], v["lat"])
        for i in tomllib.loads(AXIS.read_text())["isohalines"]
        if i["id"] == "x2"
        for v in i["anchors"]
    }
    coords["TRN"] = json.loads(EARLIER.read_bytes())["sites"]["CDEC"]["coordinates"]
    return stations, coords


def points(file):
    assert digest(file) == json.loads(EARLIER.read_bytes())["archive_sha256"]
    with ZipFile(file) as bundle:
        geo = json.loads(bundle.read("geometry.json"))
    nodes = {n["id"]: sh.Point(*UTM(n["lon"], n["lat"])) for n in geo["nodes"]}
    paths = {}
    lengths = {}
    for ch, line in zip(geo["elements"], geo["lines"], strict=True):
        if len(line) < 2:
            continue
        water = sh.transform(sh.LineString(line), UTM, interleaved=False)
        top = nodes[ch["up"]]
        if top.distance(sh.Point(water.coords[0])) > top.distance(
            sh.Point(water.coords[-1])
        ):
            water = sh.reverse(water)
        i = ch["id"]
        assert i not in paths
        paths[i] = water
        lengths[i] = float(ch["end_m"] - ch["start_m"])
    return paths, lengths


def compare(site, all_sites, coords, paths, lengths):
    registered = {
        name: sites[site] for name, sites in all_sites.items() if site in sites
    }
    channel = registered["temperature"]["channel"]
    assert all(
        x["channel"] == channel and x["source"] == "cdec" for x in registered.values()
    )
    axis = paths[channel]
    length = lengths[channel]
    result = {
        "channel": channel,
        "axis_m": axis.length,
        "hydraulic_m": length,
        "distances_ft": {k: r["distance"] for k, r in registered.items()},
    }
    if site in coords:
        point = sh.Point(*UTM(*coords[site]))
        near = min(paths, key=lambda n: paths[n].distance(point))
        fraction = axis.project(point, normalized=True)
        result["anchor"] = {
            "lonlat": coords[site],
            "nearest": near,
            "axis_gap_m": axis.distance(point),
            "nearest_gap_m": paths[near].distance(point),
            "projected_fraction": fraction,
            "projected_ft": fraction * length / 0.3048,
        }
    for field, denominator in (("scaled", length), ("absolute", axis.length)):
        samples = {}
        for key, value in registered.items():
            fraction = value["distance"] * 0.3048 / denominator
            samples[key] = (
                axis.interpolate(fraction, normalized=True)
                if 0 <= fraction <= 1
                else None
            )
        temp, ec = samples["temperature"], samples["ec"]
        details = {
            "separation_m": temp.distance(ec)
            if temp is not None and ec is not None
            else None,
            "unsupported": [k for k, v in samples.items() if v is None],
        }
        if site in coords:
            details["offsets_m"] = {
                k: p.distance(point) if p is not None else None
                for k, p in samples.items()
            }
        result[field] = details
    return result


def run():
    archive = Path(os.environ["OPTICS_MAP"])
    paths, lengths = points(archive)
    registry, coords = station_list()
    rows = {
        s: compare(s, registry, coords, paths, lengths) for s in registry["temperature"]
    }
    return {
        "archive": digest(archive),
        "settings": digest(SETTINGS),
        "anchors": digest(AXIS),
        "turner": digest(EARLIER),
        "sites": rows,
    }


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, allow_nan=False, indent=2))
    (Path(os.environ["U"]) / "chainage.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
