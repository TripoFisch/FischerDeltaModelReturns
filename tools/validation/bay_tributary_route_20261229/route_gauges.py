"""Observed USGS and California DWR gauges, source clocks preserved."""

import json
import sys
from collections import Counter
from datetime import datetime, timedelta

import numpy as np
from archive_rain import iso
from gauges_rain import CFS

from route_inputs import DATES, GAUGES, cdec, fetch, loc, read, save


def cover(group):
    start = iso(DATES[group][0]).date() - timedelta(days=31)
    end = iso(DATES[group][-1]).date() + timedelta(days=15)
    return start, end


def acquire(group):
    index = {}
    if group == "fit":
        for y in range(2018, 2023):
            key = f"before-{y}"
            index[key] = cdec(GAUGES[5:8], "D", f"{y}-01-01", f"{y}-12-31", key, 41)
            print(key, index[key]["bytes"])
    else:
        d, end = cover(group)
        while d < end:
            stop = min(d + timedelta(days=29), end)
            for i, stations in enumerate((GAUGES[:6], GAUGES[6:])):
                key = f"{group}-{d}-{i}"
                index[key] = cdec(stations, "H", d.isoformat(), stop.isoformat(), key)
                print(key, index[key]["bytes"])
            d = stop
    save("cdec-" + group, index)


def metadata():
    rec = {}
    rec["sensor"] = cdec(GAUGES, "D", "2024-11-21", "2024-11-28", "sensor", 41)
    for s in ["MLW", "CLW", "TIS", "COL", "WLK"]:
        rec[s] = fetch(
            "https://cdec.water.ca.gov/dynamicapp/staMeta?station_id=" + s,
            s + "-meta.html",
            240000,
        )
    save("crosswalk", rec)


def observations(group):
    daily = group == "fit"
    audit = {k: Counter() for k in GAUGES}
    data = {}
    duplicated = 0
    for item in read("cdec-" + group).values():
        raw = json.loads(loc(item).read_bytes())
        for row in raw:
            site = row["stationId"]
            assert row["SENSOR_NUM"] == (41 if daily else 20) and row["units"] == "CFS"
            assert row["durCode"] == ("D" if daily else "H")
            t = datetime.strptime(row["date"], "%Y-%m-%d %H:%M")
            assert t.minute == 0 and t.year != 2025 and row["date"] == row["obsDate"]
            q = row["value"]
            audit[site][str(row["dataFlag"])] += 1
            if q is None or q < 0 or q >= 1e6:
                audit[site]["excluded"] += 1
                continue
            y = q * CFS
            a = data.setdefault(t, np.full(len(GAUGES), np.nan))
            idx = GAUGES.index(site)
            if np.isfinite(a[idx]):
                assert a[idx] == y
                duplicated += 1
            a[idx] = y
    return data, {"raw_flags": audit, "duplicates": duplicated}


def days(data):
    out = {}
    for d in sorted({t.date() for t in data}):
        block = np.array([v for t, v in data.items() if t.date() == d])
        count = np.isfinite(block).sum(0)
        out[d] = np.where(
            count >= 18, np.nansum(block, 0) / np.maximum(count, 1), np.nan
        )
    return out


def launch(day, obs, means):
    d = iso(day).date()
    empty = np.full(len(GAUGES), np.nan)
    # 02 PST (10 UTC) is two hours before the nominal issue.
    t = datetime(d.year, d.month, d.day, 2)
    last = empty.copy()
    stamps = []
    for j in range(len(GAUGES)):
        for h in range(4):
            z = obs.get(t - timedelta(hours=h), empty)[j]
            if np.isfinite(z):
                last[j] = z
                stamps.append(h)
                break
        else:
            stamps.append(None)
    prior = np.array(
        [means.get(d - timedelta(days=i), empty) for i in range(28, 0, -1)]
    )
    future = np.array([means.get(d + timedelta(days=i), empty) for i in range(1, 15)])
    return prior, last, future, stamps


def check(group):
    data, a = observations(group)
    if group == "fit":
        q = np.array(list(data.values()))[:, 5:8]
        print(group, q.shape, np.isfinite(q).sum(0), np.nanmax(q, axis=0))
    else:
        mean = days(data)
        print(
            group,
            len(mean),
            np.isfinite(list(mean.values())).sum(0),
            np.nanmax(list(mean.values()), axis=0),
        )
        for d in DATES[group]:
            p, x, y, _t = launch(d, data, mean)
            print(
                d,
                int(np.isfinite(p[:, :8]).sum()),
                int(np.isfinite(x[:8]).sum()),
                np.isfinite(y[:, 5:]).sum(0),
            )
    save("clock-" + group, a)


if __name__ == "__main__":
    if sys.argv[1] == "get":
        acquire(sys.argv[2])
    elif sys.argv[1] == "metadata":
        metadata()
    else:
        check(sys.argv[1])
