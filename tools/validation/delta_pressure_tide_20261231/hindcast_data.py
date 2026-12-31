"""Separate observation slices from astronomical predictions before fitting."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np

from marine import GAUGES, digest, plans
HERE = Path(__file__).resolve().parent
BARRIER = HERE.parent / "delta_barrier_clock_20261231"
sys.path.insert(0, str(BARRIER))
from timing import sf

DAY = 86400
STEP = 900
PER_DAY = DAY // STEP
ISSUE = int(datetime(2026, 1, 1, 12, tzinfo=timezone.utc).timestamp())


def cases():
    for index in range(16):
        t = ISSUE + 14 * DAY * index
        yield f"early{index+1:02d}", t, t + 14 * DAY
    marks = sf.read(BARRIER / "forcing-lock.json")["runs"]
    for key in sf.CASES:
        yield key, marks[key]["issue"], marks[key]["end"]


def accepted(folder, site, product):
    inventory = sf.read(HERE / "noaa.json")
    records, count, seen = {}, Counter(), set()
    for key, target, station, url in plans():
        if station != GAUGES[site] or target != product:
            continue
        record = inventory[key]
        blob = gzip.decompress((folder / (key + ".json.gz")).read_bytes())
        sf.require(digest(blob) == record["sha256"] and url == record["url"], "NOAA receipt")
        data = json.loads(blob)
        rows = data["predictions" if product == "predictions" else "data"]
        sf.require(len(rows) == record["count"], "record count")
        for r in rows:
            stamp = int(datetime.fromisoformat(r["t"]).replace(tzinfo=timezone.utc).timestamp())
            if stamp in seen:
                records.pop(stamp, None)
                count["duplicates"] += 1
                continue
            seen.add(stamp)
            if r.get("f") and any(x != "0" for x in r["f"].split(",")):
                count["flags"] += 1
                continue
            if product == "water_level" and r.get("q") != "v":
                count["unverified"] += 1
                continue
            try:
                value = float(r["v"])
            except (TypeError, ValueError):
                value = np.nan
            if not np.isfinite(value) or value <= -9999:
                count["missing"] += 1
                continue
            if product == "air_pressure" and not 800 < value < 1100:
                count["invalid_pressure"] += 1
                continue
            sf.require(stamp % (STEP if product == "predictions" else 360) == 0, "unexpected NOAA time")
            records[stamp] = value
    return records, dict(count, accepted=len(records))


def archive(store):
    file = store / "nov19-frozen" / "gauges.sqlite"
    prior = sf.read(BARRIER / "study.json")["lineage"]
    sf.require(sf.digest(file) == prior["file"], "changed source")
    with sqlite3.connect(file.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as conn:
        query = ("select t, value, qualifier, fetched_at from obs join series on series.id=series_id "
                 "where source=? and site=? and parameter=? and unit='m' order by t")
        rows = conn.execute(query, ("cdec", "MRZ", "gage_height")).fetchall()
        tide = conn.execute(query, ("noaa-tides", "9415102", "tide_prediction")).fetchall()
    sf.require(len(rows) == len(set(t for t, *_ in rows)), "repeated MRZ time")
    field = {t: y for t, y, q, _ in rows if q in (None, "") and y is not None and np.isfinite(y) and t % STEP == 0}
    old = {t: y for t, y, q, _ in tide if q == "MLLW" and y is not None}
    return field, old, dict(file=prior["file"], accepted=len(field), excluded=len(rows)-len(field),
                            received=[min(x[-1] for x in rows), max(x[-1] for x in rows)])


def panel(store, folder, site):
    predictions, a = accepted(folder, site, "predictions")
    pressure, b = accepted(folder, site, "air_pressure")
    if site == "MRZ":
        field, old, c = archive(store)
        keys = sorted(set(old) & set(predictions))
        diff = [abs(old[t] - predictions[t]) for t in keys]
        sf.require(len(diff) > 2000 and max(diff) < 1e-6, "reissued astronomical series differs")
        a.update(overlap=len(diff), max_delta_m=max(diff))
    else:
        field, c = accepted(folder, site, "water_level")
    return (field, pressure, predictions), dict(level=c, pressure=b, astronomy=a)


def extract(series, start, end, step):
    t = np.arange(start, end+1, step)
    y = np.array([series.get(int(x), np.nan) for x in t])
    # Screen the supplied interval only. Future readings do not decide the
    # status of a pre-issue value, even when a stuck sequence crosses issue.
    edges = np.flatnonzero(np.r_[True, y[1:] != y[:-1], True])
    for a, b in zip(edges[:-1], edges[1:]):
        if (b-a)*step >= 12*3600:
            y[a:b] = np.nan
    return t, y


def quarters(records, start, issue, interval):
    ticks, y = extract(records, start, issue, interval)
    # Missing or flagged neighbors propagate NaN. No next-day input.
    return np.interp(np.arange(start, issue + 1, STEP), ticks, y)


def hourly(y):
    sf.require((len(y) - 1) % 4 == 0, "lookback")
    return float(np.isfinite(y[1:]).reshape(-1, 4).any(axis=1).mean())


def past(series, site, issue, end):
    field, pressure, pred = series
    start = issue - 28 * DAY
    y = quarters(field, start, issue, STEP if site == "MRZ" else 360)
    p = quarters(pressure, start, issue, 360)
    tide = np.array([pred.get(t, np.nan) for t in range(start, end+9*STEP, STEP)])
    sf.require(np.isfinite(tide).all(), "astronomical support")
    return y, p, tide


def future(field, site, issue, end):
    dt = STEP if site == "MRZ" else 360
    t, y = extract(field, issue + dt, end, dt)
    return np.array([val for time, val in zip(t, y) if time % STEP == 0])
