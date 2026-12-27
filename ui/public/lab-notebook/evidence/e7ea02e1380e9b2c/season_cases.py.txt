"""Check the independent six-month sample without consulting any forecast errors."""

from collections import Counter, defaultdict
import csv
from datetime import datetime
from math import ceil, isfinite
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent / "willamette_extension_20261227"
sys.path.insert(0, str(STUDY))
from upper_reaches import H, LINKS, STEP, checked, read, save, travel
from gulf_products import FT3, instant
from intake_columbia import utc

MONTHS = range(6, 12)
ISSUES = [instant(f"2026-{m:02d}-{d:02d}T18:00Z") for m in MONTHS for d in (1, 15)]
LEADS = range(STEP, 14*24*H+1, STEP)


def observations(folder, refs):
    included = {}
    totals = Counter()
    series = set()
    for m in MONTHS:
        name = f"newberg{m:02d}.csv"
        url = urlsplit(refs[name]["url"])
        query = parse_qs(url.query)
        assert url.hostname == "api.waterdata.usgs.gov" and url.path.endswith("/continuous/items")
        assert query["monitoring_location_id"] == ["USGS-14197900"] and query["parameter_code"] == ["00060"]
        begin, end = map(instant, query["time"][0].split("/"))
        assert begin == instant(f"2026-{m:02d}-01T00:00Z")
        assert end+1 == instant(f"2026-{m+1:02d}-01T00:00Z")
        with (folder/name).open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        assert len(rows) < int(query["limit"][0])
        totals["raw"] += len(rows)
        prior = begin-1
        for row in rows:
            assert row["monitoring_location_id"] == "USGS-14197900" and row["parameter_code"] == "00060"
            assert row["unit_of_measure"] == "ft^3/s" and row["statistic_id"] == "00011"
            t = instant(row["time"])
            series.add(row["time_series_id"])
            assert prior < t <= end
            prior = t
            if t % H:
                totals["not_hour"] += 1
            elif row["qualifier"] or row["approval_status"] not in ("Provisional", "Approved"):
                totals["flagged"] += 1
            elif not row["value"] or not row["last_modified"]:
                totals["missing"] += 1
            else:
                stamp = datetime.fromisoformat(row["last_modified"])
                assert stamp.tzinfo is not None
                flow = float(row["value"])
                assert isfinite(flow)
                totals[row["approval_status"]] += 1
                included[t] = (flow, ceil(stamp.timestamp()))
    assert len(series) == 1
    return dict(series=series.pop(), unit="ft^3/s", hours=[[k, *v] for k, v in included.items()], counts=dict(totals))


def bulletins(folder, refs, issues=ISSUES):
    curves = defaultdict(list)
    for m in (6, 8, 10):
        name = f"hml{m}.csv"
        url = urlsplit(refs[name]["url"])
        query = parse_qs(url.query)
        assert url.hostname == "mesonet.agron.iastate.edu" and query["tz"] == ["UTC"]
        assert query["kind"] == ["forecasts"] and set(query["station"][0].split(",")) == set(LINKS)
        with (folder/name).open(encoding="utf-8-sig", newline="") as stream:
            for row in csv.DictReader(stream):
                lid = row["station"]
                assert lid in LINKS and (row["secondaryname"], row["secondaryunits"]) == ("Flow", "kcfs")
                issued = travel.stamp(row["issued[UTC]"])
                t = travel.stamp(row["forecast_valid[UTC]"])
                q = row["secondary_value"]
                curves[lid, issued].append([t, float(q) if q else -999.])
    return [dict(lid=k[0], issued=k[1], kcfs=sorted(g)) for k, g in sorted(curves.items())
            if any(H <= issue-k[1] <= travel.DAY for issue in issues)]


def anchor(values, origin, age):
    for lag in range(age, 13):
        t = origin-lag*H
        if t in values and values[t][1] <= origin:
            return dict(t=t, delay=lag, modified=values[t][1], held=values[t][0]*FT3)
    return None


def analyze(data, drivers):
    values = {t: (q, mod) for t, q, mod in data["hours"]}
    assert len(values) == len(data["hours"])
    summary = []
    for origin in ISSUES:
        stops = {str(age): anchor(values, origin, age) for age in (2, 6)}
        n = sum(origin+lead in values for lead in LEADS)
        dates = {}
        for age in (1, 6):
            for lid in LINKS:
                choice = travel.select(drivers, lid, origin, age)
                dates[f"{lid}-{age}"] = choice[0] if choice else None
        ready = bool(n == 56 and all(stops.values()) and all(dates.values()))
        summary.append(dict(date=utc(origin)[:10], origin=origin, measured=n, initial=stops,
                            bulletins=dates, ready=ready))
    counts = [sum(row["ready"] for row in block) for block in (summary[:6], summary[6:])]
    return dict(rows=summary, counts=counts, supported=min(counts) >= 4)


if __name__ == "__main__":
    path = HERE / "support.json"
    if len(sys.argv) == 2:
        raw = Path(sys.argv[1])
        receipts = checked(raw, "fetch.jsonl")
        gauges, forecasts = observations(raw, receipts), bulletins(raw, receipts)
        save(path, dict(receipts=receipts, gauge=gauges, issued=forecasts, support=analyze(gauges, forecasts)))
    doc = read(path)
    assert doc["support"] == analyze(doc["gauge"], doc["issued"])
    print(doc["gauge"]["counts"], len(doc["issued"]), doc["support"]["counts"])
    for r in doc["support"]["rows"]:
        print(r["date"], r["measured"], [v["delay"] if v else None for v in r["initial"].values()],
              sum(bool(x) for x in r["bulletins"].values()), r["ready"])
