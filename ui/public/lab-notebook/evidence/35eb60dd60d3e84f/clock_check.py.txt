"""Measure sample, hour and simultaneous support from the same six stations."""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
from datetime import datetime, timezone
import json
import math
from pathlib import Path
from statistics import mean

import numpy as np

from fdmr_runner import contest, isohaline

DAY = 86400
HOUR = 3600
OFFSET = 8*HOUR
END = 1798675200 - 16*HOUR
SITES = {"MRZ": 56.0, "PCT": 67.72, "MAL": 74.0, "CLL": 81.0, "EMM": 92.0, "RVB": 100.0}
LIMIT = 2640.0


def date(t):
    return datetime.fromtimestamp(t-OFFSET, timezone.utc).date().isoformat()


def reduce_hours(rows):
    buckets = defaultdict(list)
    for stamp, value in rows:
        buckets[stamp // HOUR].append(value)
    return {hour: mean(group) for hour, group in buckets.items()}


def average(values):
    return float(np.mean(list(values))) if len(values) >= 18 else math.nan


def position(means):
    return isohaline.crossing(np.array(list(SITES.values())), np.array(means), LIMIT)


def paired(hourly):
    """Check the stations that bracket the first crossing, rejecting absent neighbors."""
    values = [average(h.values()) for h in hourly]
    if not np.isfinite(values[0]):
        return None, "missing"
    if values[0] < LIMIT:
        return None, "seaward"
    for i in range(1, len(values)):
        if not np.isfinite(values[i]):
            return None, "missing"
        if values[i] >= LIMIT:
            continue
        left, right = hourly[i-1:i+1]
        both = left.keys() & right.keys()
        if len(both) < 18:
            return None, "missing"
        y = [mean(series[k] for k in both) for series in [left, right]]
        if not y[0] >= LIMIT > y[1]:
            return None, "unstable"
        return isohaline.crossing(np.array(list(SITES.values())[i-1:i+1]), np.array(y), LIMIT)
    return None, "landward"


def window(db, end, days):
    start = end - DAY * days
    group = defaultdict(list)
    audit = Counter()
    stations = {s: Counter() for s in SITES}
    for site in SITES:
        for ts, value, flag, unit in db.execute(
                "SELECT t, value, qualifier, unit FROM obs JOIN series ON series_id=series.id "
                "WHERE source='cdec' AND parameter='specific_conductance' AND site=? AND t>=? AND t<? "
                "AND value IS NOT NULL ORDER BY t", (site, start, end)):
            if unit != "uS/cm" or not math.isfinite(value):
                raise ValueError("unit or reading mismatch")
            group[site, (ts-start)//DAY].append((ts, value))
            audit["flaggedReadings"] += int(bool(flag))
    result = []
    for d in range(days):
        series = [group[s, d] for s in SITES]
        daily = [reduce_hours(rows) for rows in series]
        sparse = []
        for site, rows, hours in zip(SITES, series, daily):
            station = stations[site]
            station["readings"] += len(rows)
            station["hours"] += len(hours)
            station["empty"] += int(not rows)
            station["supported"] += int(len(hours) >= 18)
            if len(rows) >= 18 > len(hours):
                station["insufficient"] += 1
                sparse.append([site, len(rows), len(hours)])
            if rows:
                first = (start + d*DAY)//HOUR
                present = sorted(hours)
                gaps = np.diff([first-1, *present, first+24]) - 1
                station["gapAtLeast6Hours"] += int(max(gaps) >= 6)
        raw = position([average([x[1] for x in rows]) for rows in series])
        per_hour = position([average(values.values()) for values in daily])
        together = paired(daily)
        for key, (km, why) in [("raw", raw), ("hour", per_hour), ("both", together)]:
            audit[key+"_"+(why or "inside")] += 1
        audit["rawHourChange"] += int(raw[1] != per_hour[1])
        audit["rawPairedChange"] += int(raw[1] != together[1])
        delta = None if raw[1] or per_hour[1] else abs(raw[0] - per_hour[0])
        if sparse or delta is not None or raw[1] != per_hour[1] or raw[1] != together[1]:
            result.append(dict(day=date(start+d*DAY), insufficient=sparse, raw=raw, hourly=per_hour,
                               paired=together, magnitude=delta))
    shifts = [r["magnitude"] for r in result if r["magnitude"] is not None]
    audit["commonDays"] = len(shifts)
    audit["maxKm"] = max(shifts, default=None)
    audit["meanKm"] = mean(shifts) if shifts else None
    return dict(start=date(start), last=date(end-DAY), audit=dict(audit), stations=stations, checks=result)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("db", type=Path)
    ap.add_argument("report", type=Path)
    args = ap.parse_args()
    with closing(contest._read_only(args.db)) as db:
        report = {"recent": window(db, END, 30), "prior": window(db, END-30*DAY, 365)}
    with args.report.open("x") as f:
        json.dump(report, f, indent=2, allow_nan=False)
        f.write("\n")
