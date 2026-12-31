"""Read the signed historical records with common, conservative exclusions."""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import sys

import numpy as np

from panel_files import DAY, bounds, count, levels, requests
from pressure_messages import BASE, ECMWF, GOOGLE, HERE, SITES, TIMES, confirm, digest, epoch, proof, read, require
from pressure_guard import PRODUCT, Weather

STUDY = HERE.parent/"delta_pressure_tide_20261231"
sys.path.insert(0, str(STUDY))
from hindcast_data import extract, hourly, quarters


def one_cycle(base, day, site):
    folder = base/"raw"/day
    listed = read(folder/"native.json")
    require(set(listed) == set(map(str, TIMES)), "complete lead catalog")
    station = SITES[site][0]
    rows = []
    for lead in TIMES:
        file = folder/f"{lead:03}.json"
        require(digest(file.read_bytes()) == listed[str(lead)], "weather receipt")
        record = read(file)
        proof(day, lead, record)
        require(record["field"] in ("PRES", "PRMSL"), "pressure")
        rows.append(record)
    sources = {r.get("source", BASE) for r in rows}
    if len(sources) > 1:
        require(sources == {BASE, GOOGLE} and confirm(folder.parent,day), "mixed source")
    require(sources <= {ECMWF, BASE, GOOGLE}, "unidentified source")
    coords = {(x["points"][site]["lat"], x["points"][site]["lon"]) for x in rows}
    require(len(coords) == 1, "same weather cell")
    return Weather(PRODUCT, site, station, "hPa", epoch(day),
                   tuple(x["valid"] for x in rows),
                   max(x[k]["modified"] for x in rows for k in ("index", "message")),
                   max(x["received"] for x in rows),
                   tuple(x["points"][site]["hpa"] for x in rows),
                   digest((folder/"native.json").read_bytes()),
                   max(x["points"][site]["km"] for x in rows))


def noaa(file, product):
    raw = read(file)
    if "error" in raw:
        return {}, dict(missing=True)
    rows = raw["predictions" if product == "predictions" else "data"]
    items, discarded, seen = {}, Counter(), set()
    for r in rows:
        stamp = int(datetime.fromisoformat(r["t"]).replace(tzinfo=timezone.utc).timestamp())
        require(stamp % (900 if product == "predictions" else 360) == 0, "station time")
        if stamp in seen:
            items.pop(stamp, None)
            discarded["duplicate"] += 1
            continue
        seen.add(stamp)
        if r.get("f") and any(x != "0" for x in r["f"].split(",")):
            discarded["flag"] += 1
            continue
        if product == "water_level" and r.get("q") != "v":
            discarded["unverified"] += 1
            continue
        try:
            v = float(r["v"])
        except (TypeError, ValueError):
            v = np.nan
        if not np.isfinite(v) or v <= -9999 or (product == "air_pressure" and not 800 < v < 1100):
            discarded["invalid"] += 1
            continue
        items[stamp] = v
    return items, dict(accepted=len(items), discarded=dict(discarded))


def series(base, day, site, target, sealed=0):
    station = SITES[site][0]
    start, stop = bounds(day, target)
    folder = base/("targets" if target else "history")/day/station
    fields, reports, received, keys = {}, {}, [], {}
    for product, url in requests(day, site, target):
        file, manifest = folder/product, folder/(product+".receipt")
        row = read(manifest)
        keys[product] = digest(manifest.read_bytes())
        require(row["site"] == site and row["target"] == target and row["station"] == station and
                row["url"] == url and row["format"] == product, "station receipt")
        require(row["requested"] >= sealed and row["received"] >= row["requested"], "source clock")
        received.append(row["received"])
        require(digest(file.read_bytes()) == row["sha256"] and
                count(file.read_bytes(), product, station) == row["records"], "source bytes")
        if product in ("CSV", "JSON"):
            data, reports[product] = levels.series(file, row)
        else:
            data, reports[product] = noaa(file, product)
        limit = stop+14*DAY+3*3600 if product == "predictions" else stop
        fields[product] = {t: x for t,x in data.items() if start <= t <= limit}
    if site == "MRZ":
        a, b = fields["JSON"], fields["CSV"]
        water = {t: x*.3048 for t,x in a.items() if t in b and abs(x-b[t]) <= .0001}
        reports["paired"] = len(water)
    else:
        water = fields["water_level"]
    meta = dict(first=min(received), last=max(received), receipts=keys, qc=reports,
                digest=digest("".join(keys[k] for k in sorted(keys)).encode()))
    return water, fields["air_pressure"], fields.get("predictions"), meta


def past(base, day, site):
    water, air, tide, meta = series(base, day, site, False)
    start, stop = bounds(day, False)
    y = quarters(water, start, stop, 900 if site == "MRZ" else 360)
    _, p = extract(air, start, stop, 360)
    a = np.array([tide.get(t, np.nan) for t in range(start, stop+14*DAY+9*900, 900)])
    meta["level_hours"] = hourly(y)
    meta["cutoff_level"] = bool(np.isfinite(y[-1]))
    meta["cutoff_pressure"] = bool(np.isfinite(p[-1]))
    meta["astronomy"] = bool(np.isfinite(a).all())
    return y, p, a, meta


def targets(base, day, site, sealed):
    water, air, _, meta = series(base, day, site, True, sealed)
    start, end = bounds(day, True)
    times = np.array(TIMES[1:])*3600 + epoch(day)
    arrays = []
    for values, step in [(water, 900 if site == "MRZ" else 360), (air, 360)]:
        ticks, y = extract(values, start, end, step)
        idx = (times-start)//step
        require(np.array_equal(ticks[idx], times), "exact target time")
        arrays.append(y[idx])
    return *arrays, meta
