"""Check data revisions, gauging location and usable temperature starts at Portland."""
import argparse
from collections import Counter
import csv
from datetime import datetime
from math import ceil, isclose, isfinite
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

from portland_timing import START, END, SITE

HERE = Path(__file__).resolve().parent
MORGAN = HERE.parent/"morgan_heat_20261227"
AU = HERE.parent/"auburn_temperature_20261227"
sys.path.insert(0, str(MORGAN))
from morgan_water import H, DAY, support, DELAYS
from intake_columbia import axes, distance, original_time, read, save, checked, instant, utc


def sample(path, url, meta):
    api = urlsplit(url)
    params = parse_qs(api.query)
    assert api.hostname == "api.waterdata.usgs.gov" and api.path.endswith("/continuous/items")
    assert params["limit"] == ["10000"] and params["monitoring_location_id"] == ["USGS-"+SITE]
    assert params["parameter_code"] == ["00010"]
    start, end = map(instant, params["time"][0].split("/"))
    last = start-1
    rows, counts = [], Counter()
    with path.open(newline="", encoding="utf8") as f:
        for i, s in enumerate(csv.DictReader(f), 1):
            assert i < 10000 and s["time_series_id"] == meta["series"]
            assert s["monitoring_location_id"] == "USGS-"+SITE and s["parameter_code"] == "00010"
            assert s["statistic_id"] == "00011" and s["unit_of_measure"] == "degC"
            assert all(isclose(float(s[k]), x, abs_tol=1e-7) for k, x in zip(("x", "y"), meta["xy"]))
            t = instant(s["time"])
            assert start <= t <= end and last < t
            last = t
            if t % H:
                counts["off_hour"] += 1
            elif s["qualifier"] or s["approval_status"] not in ("Provisional", "Approved"):
                counts["flagged"] += 1
            elif not s["value"] or not s["last_modified"]:
                counts["missing"] += 1
            else:
                value = float(s["value"])
                assert isfinite(value) and -2 <= value <= 40
                m = datetime.fromisoformat(s["last_modified"])
                assert m.tzinfo is not None
                counts[s["approval_status"]] += 1
                rows.append([t, value, ceil(m.timestamp())])
    return start, end, dict(counts), rows


def verified_series():
    record = read(AU/"regional.json")["usgs"][SITE]
    code, = record["instruments"]
    assert code == record["selected"]
    return dict(series=code, **record["instruments"][code])


def mismatch(earlier):
    key = SITE+".csv"
    ref = checked(earlier, "fetch.jsonl")[key]
    prev = read(AU/"regional.json")
    assert ref == prev["receipts"][key]
    start, end, counts, sample_rows = sample(earlier/key, ref["url"], verified_series())
    assert start == START and end == END-1
    assert counts == verified_series()["flags"]
    versions = {t: m for t, v, m in sample_rows}
    local = read(HERE/"timing.json")
    assert local["site"] == SITE and local["start"] == START and local["end_exclusive"] == END
    stamps = {t: f for t, f, flag, valid in local["hours"] if flag in ("Approved", "Provisional") and valid}
    assert len(stamps) == len(local["hours"])
    assert all(START <= t < END and t % H == 0 and t <= f <= local["captured"] for t, f in stamps.items())
    comparison = prev["regions"]["columbia"]["requested"][SITE]
    missing = sorted(versions.keys()-stamps.keys())
    absent = sorted(stamps.keys()-versions.keys())
    assert [(t-START)//H for t in missing] == comparison["agency_only"]
    assert [(t-START)//H for t in absent] == comparison["store_only"]
    later = []
    for t in missing:
        after = min(t0 for t0 in stamps if t0 > t)
        before = max(t0 for t0 in stamps if t0 < t)
        later.append(dict(observation=utc(t), previous=utc(before), next=utc(after), modified=utc(versions[t]),
                          next_retrieved=utc(stamps[after]), later_version=versions[t] > stamps[after]))
    return dict(agency=len(versions), stored=len(stamps), common=len(versions.keys() & stamps.keys()),
                missing=later, modified_after=sum(s["later_version"] for s in later),
                local_only=[utc(t) for t in absent], receipt=ref)


def location(folder):
    from fdmr_geo import nearest_on_line
    refs = checked(folder, "fetch.jsonl")
    station = read(folder/(SITE+".json"))
    p = station["properties"]
    assert p["id"] == "USGS-"+SITE and p["site_type_code"] == "ST-TS"
    assert p["monitoring_location_name"] == "WILLAMETTE RIVER AT PORTLAND, OR"
    assert station["geometry"]["coordinates"] == verified_series()["xy"]
    network = read(HERE.parents[2]/"regions/columbia/tidal.json")
    lines = {c["id"]: c["coords"] for c in network["channels"]}
    def nearest(pos):
        d, name = min((nearest_on_line(line, tuple(pos))[2], key) for key, line in lines.items())
        return dict(offset_m=round(d, 2), reach=name)
    xy = verified_series()["xy"]
    station_pos = nearest(xy)
    assert station_pos["reach"] == "willamette-milwaukie-multnomah" and station_pos["offset_m"] <= 250
    fc = read(folder/"PRTO3-fc.json")
    assert fc["primaryName"] == "Stage" and fc["secondaryName"] == "Flow"
    return dict(site=SITE, name=p["monitoring_location_name"], category=p["site_type_code"],
                xy=xy, elevation_ft=p["altitude"], datum=p["vertical_datum"], station=station_pos,
                nwps={k: v for k, v in fc.items() if k != "data"},
                receipts={k: v for k, v in refs.items() if k.endswith(".json")})


def coast(root):
    import h5py
    refs = checked(root, "netcdf.jsonl")
    lon, lat = verified_series()["xy"]
    result = {}
    for m in ("08", "12"):
        start = instant(f"2026-{m}-01T03:00Z")
        key = f"sscofs-2026{m}01-03.nc"
        ref = refs[key]
        ready = original_time(ref)
        assert start < ready < ref["retrieved"]
        assert ref["url"].endswith(f"/sscofs.t03z.2026{m}01.stations.forecast.nc")
        with h5py.File(root/key) as f:
            times = axes(f, start)
            assert "temp" in f
            pts = [(float(y), (float(x)+180)%360-180) for y, x in zip(f["lat"][:], f["lon"][:], strict=True)]
            d, i = min((distance(lat, lon, *pos), j) for j, pos in enumerate(pts))
            assert d <= 500 and b"".join(f["name_station"][i]).decode().strip() == "wrap"
            result[key] = dict(receipt=ref, count=len(pts), ready=ready, end=times[-1],
                               code=b"".join(f["name_station"][i]).decode().strip(),
                               nearest_m=d, index=i, lat_lon=list(pts[i]), within=True, immersion_verified=False,
                               bathymetry_m=float(f["h"][i]), sigma=f["siglay"][:, i].tolist())
    return result


def overlap(path, start, end):
    """Check off-hour times and flags too, independently of usable temperatures."""
    with path.open(newline="", encoding="utf8") as stream:
        return [(instant(row["time"]), row["approval_status"], row["qualifier"])
                for row in csv.DictReader(stream) if start <= instant(row["time"]) <= end]


def extract(folder, earlier):
    refs = checked(folder, "fetch.jsonl")
    meta = verified_series()
    data, flags = [], Counter()
    prev = instant("2015-01-01T00:00Z")
    files = sorted(k for k in refs if k.endswith(".csv"))
    for key in files:
        start, end, status, water = sample(folder/key, refs[key]["url"], meta)
        assert start == prev and (end+1) % DAY == 0
        prev = end+1
        flags.update(status)
        data.extend(water)
    if len(files) < 48:
        print("incomplete capture", len(files), "through", utc(prev-1))
        return None
    assert len(files) == 48 and prev == END
    k = SITE+".csv"
    ref = checked(earlier, "fetch.jsonl")[k]
    start, end, _, water = sample(earlier/k, ref["url"], meta)
    stamps = overlap(earlier/k, start, end)
    assert stamps == overlap(folder/files[-1], start, end), "December time or status revision"
    assert water == [s for s in data if start <= s[0] <= end], "December revision"
    return dict(receipts={k: refs[k] for k in files}, site=SITE, series=meta["series"], status=dict(flags),
                checked_overlap=dict(records=len(stamps), exact_hours=len(water)),
                columns=["time_utc", "degrees_C", "changed_utc_ceiling"], observations=data)


def match(archive):
    assert archive["site"] == SITE and archive["series"] == verified_series()["series"]
    report = support(archive)
    versions = {t: m for t, v, m in archive["observations"]}
    records = read(MORGAN/"air.json")["runs"]
    runs = {r["start"]: r for r in records}
    assert len(runs) == len(records) == 25
    counts = [0]*4
    for row in report["starts"]:
        issue = row["issue"]
        for lag in DELAYS:
            prev = row["prior"][str(lag)]
            last = prev["latest"]
            prev["change_available"] = (last is not None and last-DAY in versions and versions[last-DAY] <= issue)
        row["weather"] = issue in runs
        row["shared"] = row["weather"] and row["ok"] and all(v["change_available"] for v in row["prior"].values())
        if row["weather"]:
            run = runs[issue]
            assert run["issue"] == issue-12*H and run["complete"] and run["issue"] < run["ready"] <= issue
            row["weather_cycle"] = run["issue"]
            counts[(int(row["date"][5:7])-1)//3] += int(row["shared"])
    assert sum(r["weather"] for r in report["starts"]) == 25
    years = [y for y in range(2015, 2022) if report["years"][str(y)]["ok"]]
    eligible = len(years) >= 6 and sum(counts) >= 18 and min(counts[1:]) >= 4
    report["shared"] = dict(quarters=counts, training=years, eligible=eligible)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("earlier", type=Path)
    p.add_argument("sscofs", type=Path)
    args = p.parse_args()
    gaps = mismatch(args.earlier)
    sites = location(args.folder)
    sites["sscofs"] = coast(args.sscofs)
    save(HERE/"mismatch.json", gaps)
    save(HERE/"site.json", sites)
    print(sites["station"], gaps["modified_after"], gaps["local_only"])
    print(gaps["missing"][0], gaps["missing"][-1])
    capture = extract(args.folder, args.earlier)
    if capture is not None:
        save(HERE/"temperatures.json", capture)
        result = match(capture)
        save(HERE/"clocks.json", result)
        print(result["quarters"], result["qualified"], result["shared"])
        print(capture["status"])
