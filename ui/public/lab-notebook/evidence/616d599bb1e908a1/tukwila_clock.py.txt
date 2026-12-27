"""Match genuine water versions at Tukwila to previously archived weather starts."""
import argparse
from collections import Counter
from pathlib import Path
import sys

from other_gauges import HERE, MONTHS, SITE, sample, read, save, checked, instant
from intake_columbia import axes, distance, original_time

MORGAN = HERE.parent/"morgan_heat_20261227"
sys.path.insert(0, str(MORGAN))
from morgan_water import H, DAY, support, DELAYS


def extract(folder, earlier):
    refs = checked(folder, "fetch.jsonl")
    meta = read(HERE/"alternate.json")
    assert meta["eligible"] and meta["selected"]["site"] == SITE
    data, flags = [], Counter()
    prev = instant("2015-01-01T00:00Z")
    for key in sorted(refs):
        start, end, status, water = sample(folder/key, refs[key]["url"], meta["selected"])
        assert start == prev and (end+1) % DAY == 0
        prev = end+1
        flags.update(status)
        data.extend(water)
    assert len(refs) == 48 and prev == instant("2026-12-26T00:00Z")
    older = checked(earlier, "fetch.jsonl")
    for month in MONTHS:
        k = f"golf-{month}.csv"
        assert older[k] == meta["receipts"][k]
        start, end, _, water = sample(earlier/k, older[k]["url"], meta["selected"])
        assert water == [s for s in data if start <= s[0] <= end], f"revision in {month}"
    return dict(receipts=refs, site=SITE, series=meta["selected"]["series"], status=dict(flags),
                columns=["time_utc", "degrees_C", "changed_utc_ceiling"], observations=data)


def coast(root):
    import h5py
    refs = checked(root, "netcdf.jsonl")
    lon, lat = read(HERE/"alternate.json")["selected"]["xy"]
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
            assert d > 500, "check water and immersion before accepting a close match"
            result[key] = dict(receipt=ref, count=len(pts), ready=ready, end=times[-1],
                               code=b"".join(f["name_station"][i]).decode().strip(),
                               nearest_m=d, index=i, lat_lon=list(pts[i]), within=False)
    return result


def match(archive):
    assert archive["site"] == SITE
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
        if row["weather"]:
            run = runs[issue]
            assert run["issue"] == issue-12*H and run["complete"] and run["issue"] < run["ready"] <= issue
            row["weather_cycle"] = run["issue"]
            counts[(int(row["date"][5:7])-1)//3] += int(row["ok"])
    assert sum(r["weather"] for r in report["starts"]) == 25
    years = all(report["years"][str(y)]["ok"] for y in range(2015, 2022))
    report["shared"] = dict(quarters=counts, training=years, eligible=years and sum(counts) >= 18 and min(counts[1:]) >= 4)
    return report


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("earlier", type=Path)
    p.add_argument("sscofs", type=Path)
    args = p.parse_args()
    capture = extract(args.folder, args.earlier)
    save(HERE/"temperatures.json", capture)
    result = match(capture)
    result["sscofs"] = coast(args.sscofs)
    save(HERE/"clocks.json", result)
    print(result["quarters"], result["qualified"], result["shared"])
    print([(r["code"], r["nearest_m"]) for r in result["sscofs"].values()])
    print(capture["status"])
