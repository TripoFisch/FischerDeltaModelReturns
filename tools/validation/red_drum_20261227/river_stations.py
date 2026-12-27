"""Locate water observations independently of any red drum or forecast scores."""
import argparse
from collections import defaultdict
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
REGION = HERE.parents[2] / "regions/mississippi-atchafalaya"
sys.path.insert(0, str(HERE.parent / "columbia_thermal_20261227"))
from intake_columbia import checked, read, save

CODES = {"00010": "degC", "00095": "uS/cm", "90860": None}
BOUNDARY = ("8760922", "8761927", "8761305", "8764227", "8761724")
RIVER = ("07374000", "07381490", "07374525", "07381590", "07381600")


def positions(folder, refs):
    coords = {}
    channels = defaultdict(dict)
    metadata = {}
    for site in BOUNDARY:
        row, = read(folder / f"noaa-{site}.json")["stations"]
        assert row["id"] == site
        coords[site] = [row["lng"], row["lat"]]
        metadata[site] = dict(name=row["name"], sensors=row["sensors"]["sensors"])
    for code, unit in CODES.items():
        filename = "usgs-" + code + ".json"
        url = urlsplit(refs[filename]["url"])
        q = parse_qs(url.query)
        assert url.hostname == "api.waterdata.usgs.gov" and q["parameter_code"] == [code]
        assert q["bbox"] == ["-92.05,28.8,-88.8,31.22"]
        page = read(folder / filename)
        assert page["numberReturned"] == len(page["features"]) and not any(k["rel"] == "next" for k in page["links"])
        for obj in page["features"]:
            r = obj["properties"]
            assert r["parameter_code"] == code
            if r["statistic_id"] != "00011" or (r.get("end_utc") and r["end_utc"] < "2024-01-01"):
                continue
            assert r["unit_of_measure"] == unit and obj["geometry"]["type"] == "Point"
            site = r["monitoring_location_id"].removeprefix("USGS-")
            point = obj["geometry"]["coordinates"]
            assert coords.setdefault(site, point) == point
            item = {k: r[k] for k in ("id", "begin_utc", "end_utc", "unit_of_measure", "sublocation_identifier",
                                        "web_description", "primary")}
            channels[site].setdefault(code, []).append(item)
    return coords, dict(channels), metadata


def distances(coords):
    from shapely.geometry import LineString, Point, shape
    from shapely import transform, union_all
    from pyproj import Transformer

    projector = Transformer.from_crs(4326, 32615, always_xy=True)

    def project(g):
        return transform(g, projector.transform, interleaved=False)

    polygons = read(REGION / "display_water.json")["geojson"]["features"]
    # Six input rings cross themselves. Require a connection without relying
    # on a topological repair or a choice of which side represents water.
    shapes = [shape(f["geometry"]) for f in polygons]
    usable = [g for g in shapes if g.is_valid]
    assert len(shapes) - len(usable) == 6
    water = union_all(usable)
    assert water.is_valid
    inverse = Transformer.from_crs(32615, 4326, always_xy=True)
    raw = read(REGION / "tidal.json")
    channels = {c["id"]: project(LineString(c["coords"])) for c in raw["channels"]}
    out = {}
    for site, xy in coords.items():
        point = project(Point(xy))
        key = min(channels, key=lambda k: channels[k].distance(point))
        line = channels[key]
        nearest = line.interpolate(line.project(point))
        path = LineString([point, nearest])
        check = transform(path, inverse.transform, interleaved=False)
        ok = path.length <= 1000 and water.covers(Point(xy)) and water.covers(check)
        out[site] = dict(channel=key, metres=round(path.length, 1), uncovered=round(project(check.difference(water)).length, 1),
                         lon_lat=xy, eligible=bool(ok))
    return out


def scan(folder):
    refs = checked(folder, "fetch.jsonl")
    coords, series, noaa = positions(folder, refs)
    return dict(receipts=refs, usgs=series, noaa=noaa, points=distances(coords),
                no_recent_series=sorted(set(RIVER)-series.keys()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    sample = scan(parser.parse_args().folder)
    save(HERE / "sites.json", sample)
    print("No recent USGS series", sample["no_recent_series"])
    for site, point in sorted(sample["points"].items()):
        if point["metres"] <= 2500 or site in RIVER + BOUNDARY:
            print(site, point["channel"], point["metres"], point["uncovered"], point["eligible"],
                  {k: len(v) for k, v in sample["usgs"].get(site, {}).items()}, sample["noaa"].get(site, {}).get("name"))
