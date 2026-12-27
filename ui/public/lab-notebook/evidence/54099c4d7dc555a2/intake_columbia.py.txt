"""Verify fixed Columbia gauge and NOAA forecast coverage. No forecast errors here."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
import json
import math
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
H = 3600
DAY = 24 * H
MONTHS = ("202308", "202408", "202508", "202608", "202612")
SITES = {
    "9440581": "cpdp",
    "9439040": "asto",
    "9440569": "skam",
    "9439099": "waun",
    "9440422": "long",
    "9440357": "temc",
    "9439201": "sthe",
    "9440083": "vanc",
}
TARGET = "9440422"


def instant(stamp):
    parsed = datetime.fromisoformat(stamp)
    assert parsed.tzinfo is not None
    return int(parsed.timestamp())


def utc(t):
    return datetime.fromtimestamp(int(t), timezone.utc).isoformat()


def checked(folder, manifest):
    result = {}
    for row in map(json.loads, (folder / manifest).read_bytes().splitlines()):
        key = row["name"]
        assert key == Path(key).name and key not in result
        assert hashlib.sha256((folder / key).read_bytes()).hexdigest() == row["sha256"]
        result[key] = {k: row[k] for k in ("url", "sha256", "retrieved", "modified")}
    return result


def read(path):
    return json.loads(path.read_bytes())


def save(path, obj):
    if path.exists():
        assert read(path) == obj
    else:
        with path.open("xb") as stream:
            stream.write((json.dumps(obj, indent=2, allow_nan=False) + "\n").encode())


def coops(data, site, url, hourly=True):
    params = parse_qs(urlsplit(url).query)
    assert params["station"] == [site] and params["product"] == ["water_temperature"]
    assert params["time_zone"] == ["gmt"] and params["units"] == ["metric"]
    assert params.get("interval") == (["h"] if hourly else None)
    if "error" in data:
        assert data["error"]["message"].startswith("No data was found")
        return {}, {"empty_product": 1}
    assert data["metadata"]["id"] == site
    found, excluded = {}, Counter()
    seen = set()
    for item in data["data"]:
        t = instant(item["t"] + "+00:00")
        assert t not in seen
        seen.add(t)
        if t % H:
            continue
        if item.get("f") != "0,0,0" or not item.get("v"):
            excluded["flagged_or_empty"] += 1
            continue
        value = float(item["v"])
        assert math.isfinite(value) and -2 <= value <= 40
        found[t] = value
    return found, dict(excluded)


def dodson(page):
    assert not any(link["rel"] == "next" for link in page["links"])
    assert page["numberReturned"] == len(page["features"])
    data, quality, ids = {}, Counter(), set()
    for x in page["features"]:
        p = x["properties"]
        assert p["monitoring_location_id"] == "USGS-453630122021400" and p["parameter_code"] == "00010"
        assert p["unit_of_measure"] == "degC" and p["statistic_id"] == "00011"
        ids.add(p["time_series_id"])
        t = instant(p["time"])
        assert t % H == 0 and t not in data and not p["qualifier"]
        assert p["approval_status"] in ("Approved", "Provisional")
        value = float(p["value"])
        assert math.isfinite(value) and -2 <= value <= 40
        data[t] = value
        quality[p["approval_status"]] += 1
    assert len(ids) == 1
    return data, dict(quality)


def month_summary(m, values):
    begin = instant(m[:4] + "-" + m[4:] + "-01T00:00Z")
    n = (25 if m == "202612" else 31) * 24
    assert all(begin <= t < begin + n * H and t % H == 0 for t in values)
    longest = gap = 0
    for i in range(n):
        gap = 0 if begin + i * H in values else gap + 1
        longest = max(longest, gap)
    return dict(expected=n, present=len(values), largest_gap=longest, adequate=len(values) >= n * 0.8)


def distance(lat1, lon1, lat2, lon2):
    x, y = math.radians(lat1), math.radians(lat2)
    a = math.sin((x - y) / 2) ** 2 + math.cos(x) * math.cos(y) * math.sin(math.radians(lon1 - lon2) / 2) ** 2
    return round(12742000 * math.asin(math.sqrt(a)), 1)


def original_time(ref):
    times = ref["modified"]
    assert len(times) == 1
    return int(parsedate_to_datetime(times[0]).timestamp())


def locate(f, code):
    codes = [b"".join(r).decode("ascii").strip() for r in f["name_station"]]
    (i,) = [j for j, value in enumerate(codes) if value == code]
    return i


def axes(g, cycle):
    import numpy as np

    assert g.attrs["title"] == b"SSCOFS"
    assert g["time"].attrs["units"] == b"seconds since 2018-01-01 00:00:00"
    times = g["time"][:] + instant("2018-01-01T00:00Z")
    assert len(times) == 721 and np.all(np.abs(times - cycle - np.arange(721) * 360) <= 1)
    assert g["temp"].attrs["standard_name"] == b"sea_water_temperature"
    assert g["temp"].attrs["units"] == b"degrees_C"
    assert g["temp"].attrs["coordinates"] == b"time siglay station"
    assert g["siglay"].attrs["positive"] == b"up"
    assert g["h"].attrs["positive"] == b"down" and g["zeta"].attrs["positive"] == b"up"
    return [cycle + i * H for i in range(73)]


def forecast_info(path, receipt, cycle, sites):
    import h5py
    import numpy as np

    lastwrite = original_time(receipt)
    assert cycle <= lastwrite < receipt["retrieved"] and path.name.endswith("-03.nc")
    assert receipt["url"].endswith(".stations.forecast.nc")
    with h5py.File(path) as f:
        times = axes(f, cycle)
        rows = {}
        for site, code in SITES.items():
            idx = locate(f, code)
            point = sites[site]
            lon = float(f["lon"][idx])
            if lon > 180:
                lon -= 360
            lat = float(f["lat"][idx])
            depths = f["siglay"][:, idx]
            assert np.all(np.diff(depths) < 0) and -1 < min(depths) < max(depths) < 0
            rows[site] = dict(
                code=code,
                index=idx,
                lat=lat,
                lon=lon,
                bathymetry_m=float(f["h"][idx]),
                separation_m=distance(point["lat"], point["lon"], lat, lon),
            )
        return dict(
            origin=utc(cycle),
            available=utc(lastwrite),
            end=utc(times[-1]),
            full_hours_after_write=sum(t > lastwrite for t in times),
            sites=rows,
            longview_sigma=list(map(float, f["siglay"][:, locate(f, "long")])),
        )


def audit(folder):
    records = checked(folder, "fetch.jsonl")
    stations = {}
    for site in SITES:
        obj = read(folder / (site + "-meta.json"))["stations"][0]
        assert obj["id"] == site and obj["sensors"]["units"] == "meters"
        measurements = [s for s in obj["sensors"]["sensors"] if s["name"] == "Water Temperature"]
        assert len(measurements) <= 1
        monthly = {}
        for m in MONTHS:
            key = f"{site}-{m}-hour.json"
            values, q = coops(read(folder / key), site, records[key]["url"])
            row = dict(hourly=q)
            if not values:
                key = f"{site}-{m}-six.json"
                values, q = coops(read(folder / key), site, records[key]["url"], False)
                row["six_minute"] = q
            monthly[m] = dict(**row, **month_summary(m, values))
        supported = sum(r["adequate"] for m, r in monthly.items() if m.endswith("08"))
        stations[site] = dict(
            name=obj["name"],
            lat=obj["lat"],
            lon=obj["lng"],
            thermometer=measurements[0] if measurements else None,
            months=monthly,
            advance=supported >= 2,
        )
    usgs = {}
    for m in MONTHS:
        values, status = dodson(read(folder / ("dodson-" + m + ".json")))
        usgs[m] = dict(**month_summary(m, values), status=status)
    vertical = read(folder / "9440422-datums.json")
    assert vertical["units"] == "meters"
    levels = {x["name"]: x["value"] for x in vertical["datums"]}
    info = read(folder / "9440422-info.json")["stations"][0]
    assert info["id"] == TARGET
    receipts = checked(folder, "netcdf.jsonl")
    fo = {}
    for m in MONTHS[-2:]:
        name = f"sscofs-{m}01-03.nc"
        cycle = instant(f"{m[:4]}-{m[4:]}-01T03:00Z")
        fo[m] = forecast_info(folder / name, receipts[name], cycle, stations)
    prev = read(HERE.parent / "field_outlook_20261227" / "inventory.json")["regions"]["columbia"]
    return dict(
        coops=stations,
        dodson=usgs,
        forecast=fo,
        datum_epoch=vertical["epoch"],
        longview_msl_above_mllw=levels["MSL"] - levels["MLLW"],
        navd88=levels.get("NAVD88"),
        sturgeon_issue=prev["issue"],
        tidal_quality=prev["reaches"]["tidal"]["quality"],
        receipts=records | receipts,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    result = audit(p.parse_args().folder)
    save(HERE / "inventory.json", result)
    for k, x in result["coops"].items():
        print(k, x["advance"], [m["present"] for m in x["months"].values()])
    print("Dodson", [m["present"] for m in result["dodson"].values()])
    for k, x in result["forecast"].items():
        print(k, x["available"], x["full_hours_after_write"], x["sites"][TARGET])
