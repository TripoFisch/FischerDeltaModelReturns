"""Audit observed Humboldt water and independent forecast support without scoring."""

import argparse
import calendar
import csv
import hashlib
import math
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
REGION = HERE.parents[2] / "regions/humboldt-bay"
# Reuse the strict receipt, time and observation checks from the Columbia survey.
sys.path.insert(0, str(HERE.parent / "columbia_thermal_20261227"))
from intake_columbia import (
    DAY,
    MONTHS,
    checked,
    coops,
    distance,
    instant,
    month_summary,
    original_time,
    read,
    save,
    utc,
)

SITES = {"mad": "405219124085601", "hookton": "404038124131801"}
NORTH = "9418767"
CODES = {"00010": "degC", "90860": "None", "00095": "uS/cm"}
STEP = 900


def months():
    for year in range(2016, 2020):
        for mo in range(1, 13):
            start = instant(f"{year}-{mo:02d}-01T00:00Z")
            if 201603 <= year * 100 + mo <= 201909:
                yield f"{year}{mo:02d}", start, start + DAY * calendar.monthrange(year, mo)[1]


def coverage(data):
    counts = {}
    for m, start, end in months():
        if m in ("201603", "201909"):
            continue
        n = (end - start) // STEP
        have = sum(t in data for t in range(start, end, STEP))
        counts[m] = [have, n]
    return dict(
        full_months=len(counts), adequate=sum(5 * x >= 4 * n for x, n in counts.values()), counts=counts
    )


def metadata(folder, site):
    link = "USGS-" + SITES[site]
    info = read(folder / f"{site}-site.json")
    assert info["properties"]["id"] == link and info["geometry"]["type"] == "Point"
    pos = info["geometry"]["coordinates"]
    page = read(folder / f"{site}-meta.json")
    assert not any(k["rel"] == "next" for k in page["links"])
    fields = {}
    for feature in page["features"]:
        p = feature["properties"]
        code = p["parameter_code"]
        if code not in CODES:
            continue
        assert p["monitoring_location_id"] == link and p["statistic_id"] == "00011"
        assert p["unit_of_measure"] == CODES[code] and code not in fields
        if code == "90860":
            assert "practical salinity units" in p["parameter_description"].lower()
        assert p["begin_utc"].startswith("2016-03-05") and p["end_utc"].startswith("2019-09-10")
        fields[code] = {
            key: p[key] for key in ("id", "parameter_description", "begin_utc", "end_utc", "unit_of_measure")
        }
    assert fields.keys() == CODES.keys()
    return pos, fields


def window(url, site, code):
    parsed = urlsplit(url)
    assert parsed.hostname == "api.waterdata.usgs.gov" and parsed.path.endswith("/continuous/items")
    q = parse_qs(parsed.query)
    assert q["monitoring_location_id"] == ["USGS-" + SITES[site]] and q["parameter_code"] == [code]
    assert q["limit"] == ["10000"]
    start, end = map(instant, q["time"][0].split("/"))
    assert start % DAY == 0 and (end + 1) % DAY == 0 and 0 < end + 1 - start <= 92 * DAY
    return start, end + 1


def series(folder, refs, site, code, pos, field):
    data, seen, skip = {}, set(), Counter()
    prev = instant("2016-03-05T00:00Z")
    for name in sorted(k for k in refs if k.startswith(site + "-" + code + "-") and k.endswith(".csv")):
        begin, end = window(refs[name]["url"], site, code)
        assert begin == prev
        prev = end
        p = folder / name
        if not p.stat().st_size:
            other = p.with_suffix(".json")
            assert window(refs[other.name]["url"], site, code) == (begin, end)
            empty = read(other)
            assert empty["numberReturned"] == 0 and empty["features"] == []
            continue
        with p.open(encoding="utf8", newline="") as stream:
            for n, r in enumerate(csv.DictReader(stream), 1):
                assert n < 10000 and r["time_series_id"] == field["id"]
                assert r["monitoring_location_id"] == "USGS-" + SITES[site] and r["parameter_code"] == code
                assert r["statistic_id"] == "00011" and r["unit_of_measure"] == CODES[code]
                assert [float(r[key]) for key in ("x", "y")] == pos
                t = instant(r["time"])
                assert begin <= t < end and t not in seen
                seen.add(t)
                if r["approval_status"] != "Approved" or r["qualifier"] or not r["value"]:
                    skip["unapproved_qualified_or_missing"] += 1
                elif t % STEP:
                    skip["off_clock"] += 1
                else:
                    value = float(r["value"])
                    assert math.isfinite(value)
                    data[t] = value
    assert prev == instant("2019-09-11T00:00Z")
    return data, dict(field, source_rows=len(seen), excluded=dict(skip), accepted=len(data), **coverage(data))


def location(pos, network, water, project):
    from shapely.geometry import LineString, Point

    point = project(Point(pos))
    paths = {c["id"]: project(LineString(c["coords"])) for c in network["channels"]}
    key = min(paths, key=lambda k: paths[k].distance(point))
    line = paths[key]
    along = line.project(point, normalized=True)
    direct = LineString([point, line.interpolate(along, normalized=True)])
    # The map is a conservative screen, not evidence of a physical obstruction.
    allowed = direct.length <= 1500 and water.covers(point) and water.covers(direct)
    return dict(
        lon_lat=pos,
        channel=key,
        fraction=round(along, 5),
        metres=round(direct.length, 1),
        unmapped_metres=round(direct.difference(water).length, 1),
        allowed=bool(allowed),
    )


def map_points(positions):
    from shapely.geometry import shape
    from shapely import transform, union_all
    from pyproj import Transformer

    tf = Transformer.from_crs(4326, 32610, always_xy=True)

    def project(g):
        return transform(g, tf.transform, interleaved=False)

    network = read(REGION / "tidal.json")
    connected = {"ocean-bar"}
    for _ in network["channels"]:
        for c in network["channels"]:
            pair = {c["from"], c["to"]}
            if connected & pair:
                connected.update(pair)
    assert all({c["from"], c["to"]} <= connected for c in network["channels"])
    polygons = read(REGION / "display_water.json")["geojson"]["features"]
    water = project(union_all([shape(f["geometry"]) for f in polygons]))
    return {k: location(v, network, water, project) for k, v in positions.items()}


def offshore(folder, refs, ymd, positions):
    import h5py
    import numpy as np

    file = "wcofs-" + ymd + ".nc"
    ref = refs[file]
    assert ref["url"].endswith(f"/wcofs.t03z.{ymd}.stations.forecast.nc")
    run = instant(f"{ymd[:4]}-{ymd[4:6]}-{ymd[6:]}T03:00Z")
    with h5py.File(folder / file) as g:
        assert g.attrs["title"] == b"wcofs forecast RUN in operational mode"
        assert g["ocean_time"].attrs["units"] == b"seconds since 2016-01-01 00:00:00"
        clock = g["ocean_time"][:] + instant("2016-01-01T00:00Z")
        assert np.allclose(clock, run + np.arange(721) * 360, rtol=0, atol=1)
        assert g["temp"].attrs["units"] == b"Celsius" and g["salt"].attrs["field"] == b"salinity"
        assert g["temp"].shape == g["salt"].shape == (721, 87, 40)
        coords = list(zip(g["lon_rho"][:].tolist(), g["lat_rho"][:].tolist(), strict=True))
        closest = {}
        for key, (lon, lat) in positions.items():
            d, i = min((distance(lat, lon, y, x), index) for index, (x, y) in enumerate(coords))
            # A distant model cell cannot establish a station forecast.
            closest[key] = dict(lon_lat=list(coords[i]), distance_m=d, index=i, within_1500m=d <= 1500)
        return dict(
            cycle=utc(run), published=utc(original_time(ref)), hours=72, points=len(coords), nearest=closest
        )


def inventory(folder):
    refs = {
        k: v
        for k, v in checked(folder, "fetch.jsonl").items()
        if not k.startswith(("north-water-", "north-air-"))
    }
    report = {"receipts": refs}
    (station,) = read(folder / "north-metadata.json")["stations"]
    assert station["id"] == NORTH and station["sensors"]["units"] == "feet"
    (e1,) = [s for s in station["sensors"]["sensors"] if s["sensorID"] == "E1"]
    assert e1["refdatum"] == "MLLW" and e1["name"] == "Water Temperature" and e1["status"] == 1
    positions = {"north": [station["lng"], station["lat"]]}
    report["north"] = {"thermometer_elevation_m_MLLW": round(e1["elevation"] * 0.3048, 3)}
    for m in MONTHS:
        name = f"north-{m}-h.json"
        values, skip = coops(read(folder / name), NORTH, refs[name]["url"])
        assert values
        report["north"][m] = dict(month_summary(m, values), excluded=skip)
    for site in SITES:
        pos, fields = metadata(folder, site)
        positions[site] = pos
        data, details = {}, {}
        for code, field in fields.items():
            data[code], details[code] = series(folder, refs, site, code, pos, field)
        both = data["00010"].keys() & data["90860"].keys()
        report[site] = dict(details, paired=dict(accepted=len(both), **coverage(both)))
    report["locations"] = map_points(positions)
    report["geometry"] = {
        key: hashlib.sha256((REGION / key).read_bytes()).hexdigest()
        for key in ("tidal.json", "display_water.json", "tidal.toml")
    }
    report["wcofs"] = [offshore(folder, refs, d, positions) for d in ("20260801", "20261201")]
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    result = inventory(parser.parse_args().folder)
    save(HERE / "inventory.json", result)
    print(result["locations"], result["north"], result["wcofs"])
    for k in SITES:
        print(k, {q: (v["accepted"], v["adequate"]) for q, v in result[k].items()})
