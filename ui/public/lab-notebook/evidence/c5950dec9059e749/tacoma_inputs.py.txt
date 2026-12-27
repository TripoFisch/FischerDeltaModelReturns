"""Extract only the station profiles, weather-independent inputs and observations at Tacoma."""
import argparse
from collections import defaultdict
from math import isclose, isfinite
from pathlib import Path
from statistics import fmean
from urllib.parse import parse_qs, urlsplit

from sound_source import HERE, axes, checked, coops, instant, original_time, read, save
from intake_columbia import locate
from longview_sources import CYCLES, at_sensor, hour_key

SITE = "9446484"


def hours(folder, name, receipt, first, last):
    query = parse_qs(urlsplit(receipt["url"]).query)
    assert query["begin_date"] == [first] and query["end_date"] == [last]
    raw = read(folder/name)
    meta = raw.get("metadata")
    if meta:
        assert meta["name"] == "Tacoma" and abs(float(meta["lat"])-47.2667) <= .001
        assert abs(float(meta["lon"])+122.4133) <= .001
    data, flags = coops(raw, SITE, receipt["url"])
    assert all(instant(first+"T00:00Z") <= t <= instant(last+"T23:00Z") for t in data)
    return data, flags


def thermometer(archive, extra, refs, season):
    normals = defaultdict(list)
    coverage = {}
    july = season == "summer"
    start, boundary, end = ("0725", "0731", "0831") if july else ("1124", "1130", "1225")
    for year in range(2016, 2027):
        key = f"{SITE}-{year}-{season}.json"
        values, flags = hours(extra, key, refs[key], str(year)+start, str(year)+(end if year < 2026 else boundary))
        coverage[str(year)] = dict(n=len(values), flags=flags)
        if year < 2026:
            for t, v in values.items():
                normals[hour_key(t)].append(v)
    assert all(len(v) <= 10 for v in normals.values())
    # Only the pre-month readings of 2026 are in the last section of the loop.
    first = "202608" if july else "202612"
    key = f"{SITE}-{first}-hour.json"
    measured, flags = hours(archive, key, refs[key], first+"01", "2026"+end)
    assert not measured.keys() & values.keys()
    return dict(coverage=coverage, flags=flags, calendar={k: [len(v), fmean(v)] for k, v in normals.items()},
                hourly=[[t, v] for t, v in sorted((values | measured).items())])


def profile(path, month, day, receipt, audit):
    import h5py
    import numpy as np

    cycle = instant(f"2026-{month:02}-{day:02}T03:00Z")
    ready = original_time(receipt)
    assert cycle < ready < receipt["retrieved"]
    assert receipt["url"].endswith(f"/sscofs.t03z.2026{month:02}{day:02}.stations.forecast.nc")
    ref = audit["forecasts"][f"2026{month:02}"]["matches"][SITE]
    assert ref["within"] and ref["bracketed"] and ref["unique"] and ref["code"] == "tccb"
    depth = audit["gauges"][SITE]["immersion_m"]
    assert isclose(depth, 3.465)
    with h5py.File(path) as f:
        times = axes(f, cycle)
        i = locate(f, "tccb")
        assert i == ref["index"] and [float(f["lat"][i]), float(f["lon"][i])] == ref["lat_lon"]
        sigma = f["siglay"][:, i].astype(float)
        assert sigma.tolist() == ref["sigma"] and np.all(np.diff(sigma) < 0)
        assert float(f["h"][i]) == ref["bathymetry_m"]
        height = ref["bathymetry_m"] + f["zeta"][::10, i].astype(float)
        val = f["temp"][::10, :, i].astype(float)
        assert height.shape == (73,) and val.shape == (73, 10)
        estimates = []
        for t, h, v in zip(times, height, val, strict=True):
            if t > ready and isfinite(h) and h > 0:
                point = at_sensor(list(-sigma*h), v.tolist(), depth)
                if point is not None:
                    estimates.append([t, *point])
    return dict(cycle=cycle, available=ready, end=times[-1], immersion=depth,
                predictions=estimates, eligible=sum(t > ready for t in times))


def collect(archive, extra, older):
    audit = read(HERE / "inventory.json")
    assert [k for k, v in audit["gauges"].items() if v["advance"]] == [SITE]
    original = checked(archive, "fetch.jsonl") | checked(older, "netcdf.jsonl")
    assert original == audit["receipts"]
    new = checked(extra, "fetch.jsonl") | checked(older / "extra", "netcdf.jsonl")
    refs = original | new
    inputs = dict(site=SITE, additional=new, seasons={})
    for season, (month, days) in CYCLES.items():
        case = thermometer(archive, extra, refs, season)
        case["profiles"] = []
        for day in days:
            key = f"sscofs-2026{month:02}{day:02}-03.nc"
            folder = older if day == 1 else older/"extra"
            case["profiles"].append(profile(folder/key, month, day, refs[key], audit))
        inputs["seasons"][season] = case
    return inputs


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("archive", "extra", "older"):
        parser.add_argument(key, type=Path)
    data = collect(**vars(parser.parse_args()))
    save(HERE/"windows.json", data)
    for season, case in data["seasons"].items():
        print(season, len(case["hourly"]), len(case["calendar"]),
              [(p["eligible"], len(p["predictions"])) for p in case["profiles"]])
