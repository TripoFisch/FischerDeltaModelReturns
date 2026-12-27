"""Verify station identities, hours and history before testing upstream heat."""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "columbia_thermal_20261227"
sys.path.insert(0, str(PRIOR))
from intake_columbia import DAY, H, checked, instant, read, save, utc
from thermal_changes import DATES, start, unpack

SITE = "USGS-453630122021400"
HISTORY = PRIOR / "seasonal-inputs.json"


def parse(source, receipt, begin, end):
    """Reject unknown identities and duplicate times, even on discarded records."""
    url = urlsplit(receipt["url"])
    assert url.hostname == "api.waterdata.usgs.gov"
    query = parse_qs(url.query)
    assert query["monitoring_location_id"] == [SITE] and query["parameter_code"] == ["00010"]
    assert list(map(instant, query["time"][0].split("/"))) == [begin, end - 1]
    assert not any(link["rel"] == "next" for link in source["links"])
    assert source["numberReturned"] == len(source["features"])
    values = {}
    quality = Counter()
    series, times, dates = set(), set(), []
    for item in source["features"]:
        row = item["properties"]
        assert row["monitoring_location_id"] == SITE and row["parameter_code"] == "00010"
        assert row["statistic_id"] == "00011" and row["unit_of_measure"] == "degC"
        series.add(row["time_series_id"])
        t = instant(row["time"])
        assert begin <= t < end and t not in times
        times.add(t)
        if t % H:
            quality["off_hour"] += 1
        elif row["qualifier"]:
            quality["qualified"] += 1
        elif row["approval_status"] != "Approved":
            quality[row["approval_status"]] += 1
        elif row["value"] is None or not -2 <= float(row["value"]) <= 40:
            quality["missing_or_invalid"] += 1
        else:
            values[t] = float(row["value"])
            assert math.isfinite(values[t])
            dates.append(instant(row["last_modified"]))
            quality["used"] += 1
    assert len(series) <= 1
    return dict(begin=begin, hours=[values.get(t) for t in range(begin, end, H)],
                quality=dict(quality), ids=sorted(series), absent_hours=(end - begin) // H - len(values),
                last_modified=[min(dates), max(dates)] if dates else None)


def intake(folder):
    refs = checked(folder, "fetch.jsonl")
    parts = {}
    for season, (first, last, _, __) in DATES.items():
        parts[season] = {}
        for year in range(2014, 2027):
            name = f"{year}-{season}.json"
            parts[season][str(year)] = parse(read(folder / name), refs[name], start(year, first), start(year, last) + DAY)
    return dict(receipts=refs, series=parts, local_sha256=hashlib.sha256(HISTORY.read_bytes()).hexdigest())


def origins(year, season):
    _, __, first, last = DATES[season]
    return range(start(year, first) + 3 * H, start(year, last) + DAY, 3 * DAY)


def recent(series, cutoff):
    times = [cutoff - i * H for i in range(72) if cutoff - i * H in series]
    latest = sum(t > cutoff - DAY for t in times)
    return dict(hours=len(times), day=latest, last=utc(times[0]) if times else None,
                usable=len(times) >= 58 and latest >= 19 and times[0] >= cutoff - 2 * H)


def window(down, up, cycle, delay):
    cutoff = cycle - delay * H
    d, u = recent(down, cutoff), recent(up, cutoff)
    targets = [sum(cycle + day * DAY + hour * H in down for hour in range(1, 25)) for day in range(14)]
    return dict(cycle=cycle, cutoff=cutoff, dodson=u, longview=d, targets=targets,
                include=d["usable"] and u["usable"] and min(targets) >= 20)


def evaluate(archive):
    assert hashlib.sha256(HISTORY.read_bytes()).hexdigest() == archive["local_sha256"]
    obs = read(HISTORY)["series"]
    result = {}
    for season in DATES:
        earlier = []
        later = []
        years = {}
        for year in range(2014, 2027):
            d = obs[season][str(year)]
            u = archive["series"][season][str(year)]
            assert (d["begin"], len(d["hours"])) == (u["begin"], len(u["hours"]))
            down, up = unpack(d), unpack(u)
            pairs = len(down.keys() & up.keys())
            out = dict(hours=len(d["hours"]), longview=len(down), dodson=len(up), pairs=pairs)
            if year < 2022:
                if pairs >= 0.8 * out["hours"]:
                    earlier.append(year)
            else:
                out["runs"] = {str(delay): [window(down, up, c, delay) for c in origins(year, season)]
                               for delay in (2, 6)}
                if min(sum(x["include"] for x in batch) for batch in out["runs"].values()) >= 6:
                    later.append(year)
            years[str(year)] = out
        result[season] = dict(reference=earlier, evaluation=later, years=years,
                              supported=len(earlier) >= 4 and len(later) >= 3)
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path, nargs="?")
    args = p.parse_args()
    if args.folder:
        save(HERE / "dodson.json", intake(args.folder))
    study = evaluate(read(HERE / "dodson.json"))
    save(HERE / "coverage.json", study)
    for name, s in study.items():
        print(name, s["reference"], s["evaluation"], s["supported"])
        for yr, y in s["years"].items():
            if "runs" in y:
                print(yr, y["pairs"], [sum(x["include"] for x in runs) for runs in y["runs"].values()])
