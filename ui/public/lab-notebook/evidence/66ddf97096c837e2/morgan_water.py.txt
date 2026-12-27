"""Test bounds, source dates and complete historical clocks before any temperature replay."""
import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from math import ceil, isclose, isfinite
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "columbia_thermal_20261227"))
from intake_columbia import H, DAY, checked, instant, read, save

SITE = "07381600"
SOURCE = HERE.parent / "red_drum_20261227/sites.json"
TRIAL = instant("2026-01-01T00:00Z")
DELAYS = (2, 6)


def extract(folder):
    raw = read(SOURCE)
    series, = raw["usgs"][SITE]["00010"]
    point = raw["points"][SITE]
    assert point["eligible"] and point["channel"] == "mc-to-bay"
    refs = checked(folder, "fetch.jsonl")
    data = []
    flags = Counter()
    prev = instant("2015-01-01T00:00Z")
    for file in sorted(refs):
        url = urlsplit(refs[file]["url"])
        query = parse_qs(url.query)
        assert url.hostname == "api.waterdata.usgs.gov" and url.path.endswith("/continuous/items")
        assert query["monitoring_location_id"] == ["USGS-" + SITE] and query["parameter_code"] == ["00010"]
        start, end = map(instant, query["time"][0].split("/"))
        assert start == prev and (end + 1) % DAY == 0 and query["limit"] == ["10000"]
        prev = end + 1
        last = start - 1
        with (folder / file).open("r", newline="", encoding="utf8") as stream:
            for n, row in enumerate(csv.DictReader(stream), 1):
                assert n < 10000 and row["time_series_id"] == series["id"]
                assert row["monitoring_location_id"] == "USGS-" + SITE and row["parameter_code"] == "00010"
                assert row["statistic_id"] == "00011" and row["unit_of_measure"] == "degC"
                assert all(isclose(float(row[k]), x, abs_tol=1e-7) for k, x in zip(("x", "y"), point["lon_lat"]))
                t = instant(row["time"])
                assert start <= t <= end and last < t
                last = t
                if t % H:
                    flags["off_hour"] += 1
                elif row["qualifier"] or row["approval_status"] not in ("Provisional", "Approved"):
                    flags["flagged"] += 1
                elif not row["value"] or not row["last_modified"]:
                    flags["missing"] += 1
                else:
                    v = float(row["value"])
                    assert isfinite(v) and -2 <= v <= 40
                    m = datetime.fromisoformat(row["last_modified"])
                    assert m.tzinfo is not None
                    flags[row["approval_status"]] += 1
                    data.append([t, v, ceil(m.timestamp())])
    assert prev == instant("2026-12-26T00:00Z") and len(refs) == 48
    return dict(receipts=refs, series=series["id"], site=SITE, status=dict(flags),
                columns=["time_utc", "degrees_C", "changed_utc_ceiling"], observations=data)


def origin(year, month, day):
    return int(datetime(year, month, day, tzinfo=timezone.utc).timestamp())


def prior(data, issue, delay):
    stop = issue-delay*H
    values = {t: data[t] for t in range(stop-71*H, stop+H, H) if t in data}
    available = {t: v for t, (v, m) in values.items() if m <= issue}
    qualified = len(available) >= 58 and max(available) >= stop-2*H
    return dict(present=len(values), revised=len(values)-len(available), available=len(available),
                latest=max(available, default=None), ok=qualified)


def targets(data, issue):
    return [sum(t in data for t in range(start, start+DAY, H))
            for start in range(issue, issue+14*DAY, DAY)]


def support(archive):
    data = {t: (v, m) for t, v, m in archive["observations"]}
    assert len(data) == len(archive["observations"])
    years, attempts, by_quarter = {}, [], [0]*4
    for year in range(2015, 2026):
        hours = range(origin(year, 1, 1), origin(year+1, 1, 1), H)
        present = sum(t in data for t in hours)
        count = sum(t in data and data[t][1] <= TRIAL for t in hours)
        years[str(year)] = dict(total=len(hours), present=present, revised=present-count,
                                available=count, ok=count >= .8*len(hours))
    for month in range(1, 13):
        for day in ((1, 8, 15) if month < 12 else (1, 8)):
            issue = origin(2026, month, day)
            earlier = {str(k): prior(data, issue, k) for k in DELAYS}
            days = targets(data, issue)
            ok = min(days) >= 20 and all(g["ok"] for g in earlier.values())
            attempts.append(dict(date=f"2026-{month:02d}-{day:02d}", issue=issue, prior=earlier, targets=days, ok=ok))
            by_quarter[(month-1)//3] += int(ok)
    qualified = sum(y["ok"] for y in years.values()) >= 6 and sum(by_quarter) >= 24 and min(by_quarter) >= 4
    return dict(years=years, starts=attempts, quarters=by_quarter, qualified=qualified)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?")
    args = parser.parse_args()
    if args.folder:
        save(HERE / "temperatures.json", extract(args.folder))
    result = support(read(HERE / "temperatures.json"))
    save(HERE / "support.json", result)
    print(result["quarters"], result["qualified"])
    for year, block in result["years"].items():
        print(year, block)
    print("complete targets", sum(min(s["targets"]) >= 20 for s in result["starts"]))
    for k in DELAYS:
        print("complete history", k, sum(s["prior"][str(k)]["ok"] for s in result["starts"]))
