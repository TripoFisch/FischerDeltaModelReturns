"""Event timing in a frozen observation archive. No replacement of observed records."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import sqlite3
from statistics import median

import numpy as np


START = 1798675200 - 7*86400
HOUR = 3600
SITES = ("11451800", "11452500")
TIMES = [START + i*HOUR + 900 for i in (73, 91)]


def stamp(second):
    return datetime.fromtimestamp(second, timezone.utc).isoformat()


def series(db, site, param):
    rows = db.execute(
        "SELECT t,value,qualifier FROM obs JOIN series ON series.id=series_id "
        "WHERE source='usgs' AND site=? AND parameter=? AND t>=? AND t<? ORDER BY t",
        (site, param, START, START+7*86400)).fetchall()
    seen = Counter(t for t, v, q in rows)
    by_hour = defaultdict(list)
    for t, v, q in rows:
        if seen[t] == 1 and q in ("Provisional", "Approved") and v is not None and math.isfinite(v):
            by_hour[(t-START)//HOUR].append(v)
    hourly = {k:median(v) for k, v in by_hour.items() if len(v) >= 2}
    return hourly, dict(hours=len(hourly), count=len(rows), kept=sum(map(len, by_hour.values())))


def change(x):
    return {h:x[h] - x[h-3] for h in x if h-3 in x}


def corr(x, y, lag):
    keys = sorted(h for h in x if h+lag in y)
    if len(keys) < 72:
        return None
    a, b = np.array([(x[k], y[k+lag]) for k in keys]).T
    if not np.ptp(a) or not np.ptp(b):
        return None
    return dict(hours=len(keys), lag=lag, r=float(np.corrcoef(a, b)[0,1]))


def lag_scan(x, y):
    rows = [v for d in range(-36, 37) if (v := corr(x, y, d))]
    return dict(lag=max(rows, key=lambda r:r["r"], default=None),
                reverse=max((r for r in rows if r["lag"] <= 0), key=lambda r:r["r"], default=None), all=rows)


def support(series, target):
    k = (target-START)//HOUR
    first = [v for h, v in series.items() if h < 24]
    if len(first) < 12 or k not in series:
        return None
    peak = max(series, key=series.get)
    base = median(first)
    threshold = (base+series[peak]) / 2
    around = [series[h] for h in range(k-2,k+3) if h in series]
    return dict(eventHour=k, readingHourMedian=series[k], peakHour=peak, peakUTC=stamp(START+peak*HOUR),
                peak=series[peak], base=base, high=sum(x > threshold for x in around),
                around=len(around), deltaHours=peak-k)


def run(db):
    fields = {}
    meta = {}
    for p in ("discharge", "gage_height", "specific_conductance", "water_temperature", "turbidity_fnu"):
        a, b = [series(db, s, p) for s in SITES]
        fields[p] = (a[0], b[0])
        meta[p] = dict(stations=[a[1], b[1]], shapes=lag_scan(a[0], b[0]),
                       changes=lag_scan(change(a[0]),change(b[0])))
    station = {}
    for j, site in enumerate(SITES):
        q = fields["discharge"][j]
        station[site] = dict(flow=support(q,TIMES[j]), selected=stamp(TIMES[j]),
                             local={p:corr(q, data[j], 0) for p,data in fields.items() if p != "discharge"})
    return dict(start=stamp(START), station=station, comparisons=meta)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("database", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro", uri=True)) as db:
        report = run(db)
    with args.output.open("x") as out:
        json.dump(report, out, indent=2, allow_nan=False)
        out.write("\n")
