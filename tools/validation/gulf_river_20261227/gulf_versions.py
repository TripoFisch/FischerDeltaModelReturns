"""Audit exact-hour Louisiana discharge versions. This module never reads a forecast."""

from collections import Counter
import csv
from datetime import datetime
from math import ceil, isfinite
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlsplit

from gulf_products import H, HERE, checked, instant, read, save
from intake_columbia import utc

DAY = 24 * H
IDS = ("07374000", "07381490", "07374525")
STARTS = [instant(f"2026-{m:02d}-{d:02d}T00:00Z") for m in range(9, 13) for d in (1, 11 if m == 12 else 15)]


def load(folder, site, refs):
    observations = {}
    summary = Counter()
    series = set()
    prior = instant("2026-08-28T00:00Z")
    for name in sorted(k for k in refs if k.startswith(site)):
        u = urlsplit(refs[name]["url"])
        q = parse_qs(u.query)
        assert u.hostname == "api.waterdata.usgs.gov" and u.path.endswith("/continuous/items")
        assert q["monitoring_location_id"] == ["USGS-"+site] and q["parameter_code"] == ["00060"]
        start, stop = map(instant, q["time"][0].split("/"))
        assert start == prior and q["limit"] == ["10000"]
        prior = stop+1
        last = start-1
        with (folder/name).open(newline="", encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        assert len(rows) < 10000
        for row in rows:
            series.add(row["time_series_id"])
            assert row["monitoring_location_id"] == "USGS-"+site and row["parameter_code"] == "00060"
            assert row["unit_of_measure"] == "ft^3/s" and row["statistic_id"] == "00011"
            t = instant(row["time"])
            assert last < t <= stop
            last = t
            summary["total"] += 1
            if t % H:
                summary["between_hours"] += 1
            elif row["qualifier"] or row["approval_status"] not in ("Provisional", "Approved"):
                summary["flagged"] += 1
            elif not row["value"] or not row["last_modified"]:
                summary["missing"] += 1
            else:
                update = datetime.fromisoformat(row["last_modified"])
                assert update.tzinfo is not None
                value = float(row["value"])
                assert isfinite(value)
                if value < 0:
                    summary["negative"] += 1
                    continue
                summary[row["approval_status"]] += 1
                observations[t] = (value, ceil(update.timestamp()))
    assert prior == instant("2026-12-26T00:00Z") and len(series) == 1
    return dict(counts=dict(summary), series=series.pop(), units="ft^3/s",
                times=[[k, *v] for k, v in observations.items()])


def earlier(values, origin, delay):
    def usable(t):
        return t in values and values[t][1] <= origin

    t = next((origin-lag*H for lag in range(delay, 13) if usable(origin-lag*H)), None)
    if t is None:
        return dict(ready=False, history=False, reason="last version")
    count = sum(usable(t-i*H) for i in range(1, 13))
    return dict(last=t, age=(origin-t)//H, ready=usable(t-DAY), earlier_hours=count, history=count >= 10)


def gauge(rows):
    values = {t: (v, m) for t, v, m in rows}
    assert len(values) == len(rows)
    cases = {}
    for start in STARTS:
        delays = {str(lag): earlier(values, start, lag) for lag in (2, 6)}
        n = sum(start+d*DAY in values for d in range(1, 15))
        ready = n == 14 and all(x["ready"] for x in delays.values())
        cases[utc(start)[:10]] = dict(targets=n, inputs=delays, ready=ready,
                                      history=ready and all(g["history"] for g in delays.values()))
    return cases


def assess(data):
    cases = {site: gauge(rows["times"]) for site, rows in data.items()}
    shared = {d: dict(ready=cases[IDS[0]][d]["history"] and cases[IDS[-1]][d]["history"]) for d in cases[IDS[0]]}
    result = {}
    for name, records in {**cases, "Baton Rouge to Belle Chasse": shared}.items():
        keep = [d for d, row in records.items() if row["ready"]]
        result[name] = dict(eligible=keep, passed=len(keep) >= 6 and len({s[:7] for s in keep}) >= 3)
    return dict(cases=cases, summary=result)


if __name__ == "__main__":
    path = HERE / "discharge.json"
    if len(sys.argv) == 2:
        folder = Path(sys.argv[1])
        refs = checked(folder, "fetch.jsonl")
        observations = {s: load(folder, s, refs) for s in IDS}
        save(path, dict(receipts=refs, observations=observations, audit=assess(observations)))
    saved = read(path)
    assert assess(saved["observations"]) == saved["audit"]
    for site, info in saved["observations"].items():
        print(site, info["counts"])
    print(saved["audit"]["summary"])
