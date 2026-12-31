"""Separate timing and instrument checks. No measurements leave the private archive."""
from collections import Counter
from contextlib import closing
import csv
import json
from pathlib import Path
import sys

import numpy as np

from analog import COAST
from capture import COLUMNS, METRICS, URL
from fdmr_plugins.salinity import from_conductance
from grid import HOUR, check, clock, db, digest, save
from verify import measured


BEGIN = clock("2026-12-01T00:00Z")
END = clock("2026-12-09T00:00Z")
SENSOR = "374811122235001"


def stats(x):
    result = dict(n=len(x))
    if len(x) >= 24:
        y = np.asarray(x)
        result.update(mean=float(y.mean()), rmse=float(np.sqrt((y**2).mean())),
                      median=float(np.median(y)), abs90=float(np.percentile(np.abs(y), 90)))
    return result


def archive(conn, name, source, field, units):
    return measured(conn, name, source, field, units, BEGIN, END)


def pairs(bay, pier, ec):
    schedule = [t for t in bay if t % HOUR == 17*60 and t-120 in pier]
    offsets = (-60, -30, -15, 0, 15, 30, 60)
    common = [t for t in schedule if all(t-120+60*k in pier for k in offsets)]
    y = np.array([bay[t] for t in common])
    raw = np.array([[pier[t-120+60*k] for t in common] for k in offsets])
    regular = from_conductance(raw) if ec else raw
    at15 = regular[offsets.index(0)]
    at30 = regular[offsets.index(15)]
    closer = at15+(at30-at15)*2/15
    result = dict(paired=len(schedule), available=len(bay), common=len(common),
                  at_15=stats(y-at15), match_17=stats(y-closer),
                  correction=stats(closer-at15),
                  offsets_minutes={str(k):stats(y-z) for k, z in zip(offsets, regular)})
    if ec:
        x = raw[offsets.index(0)]
        error = x*.005+1.
        result["conductance"] = {
            "lower":stats(y-from_conductance(np.maximum(0., x-error))),
            "higher":stats(y-from_conductance(x+error)),
            "span":stats(from_conductance(x+error)-from_conductance(np.maximum(0., x-error)))}
    return result


def compare_water(pressure, level):
    paired = []
    for t, v in pressure.items():
        nearest = min(level, key=lambda x:abs(x-t), default=None)
        if nearest is not None and abs(nearest-t) <= 180:
            paired.append((v, level[nearest]))
    result = dict(pairs=len(paired), variation_supported=False)
    if len(paired) >= 48:
        y, x = np.array(paired).T
        if np.ptp(x) > 0 and np.ptp(y) > 0:
            slope = float((x-x.mean())@(y-y.mean())/((x-x.mean())@(x-x.mean())))
            correlation = float(np.corrcoef(x, y)[0, 1])
            result.update(slope=slope, correlation=correlation,
                          variation_supported=.8 <= slope <= 1.2 and correlation > .9)
    return result


def verify_direct(dest, archive_fields, levels):
    request = json.loads((dest/"request.json").read_bytes())
    check(request["url"] == URL, "other dataset")
    result = {"request":request}
    if request.get("http") != 200:
        return result
    file = dest/"sensor.csv"
    check(digest(file) == request["sha256"], "direct file changed")
    with file.open() as stream:
        reader = csv.reader(stream)
        check(next(reader) == COLUMNS, "schema")
        units = next(reader)
        check(units[0] == "UTC" and units[1].lower() in ("decibars", "dbar"), "unit")
        rows = list(reader)
    times = [clock(r[0]) for r in rows]
    check(len(set(times)) == len(times) and min(times) >= BEGIN and max(times) < END, "clock")
    result.update(rows=len(times), units=units, minutes=Counter(t % HOUR // 60 for t in times))
    for index, metric in enumerate(METRICS):
        data, flags = {}, {}
        for t, r in zip(times, rows):
            v = float(r[1+index*2] or "nan")
            flag = float(r[2+index*2] or "nan")
            flags[t] = int(flag) if np.isfinite(flag) else 9
            if np.isfinite(v) and v != -9999:
                data[t] = v
        entry = result[metric] = dict(finite=len(data), flags=Counter(flags.values()))
        for key, allowed in (("pass", (1,)), ("unevaluated", (2,)), ("all", (1, 2, 3, 4, 9))):
            usable = {t:v for t, v in data.items() if flags[t] in allowed}
            if metric == METRICS[0]:
                entry[key] = dict(dbar=stats(list(usable.values())), tide=compare_water(usable, levels))
            else:
                cached = archive_fields[metric]
                entry[key] = stats([v-cached[t] for t, v in usable.items() if t in cached])
    return result


def study(base, dest):
    report, originals = {}, {}
    with closing(db(base/"mesh-history/store/fdmr.sqlite")) as conn:
        for name, pier_name, unit, metric, ec in (
                ("salinity", "specific_conductance", "uS/cm", METRICS[1], True),
                ("water_temperature", "water_temperature", "degC", METRICS[2], False)):
            values = archive(conn, COAST, "erddap:erddap.cencoos.org", name, "psu" if ec else unit)
            other = archive(conn, SENSOR, "usgs", pier_name, unit)
            originals[metric] = values
            report[name] = pairs(values, other, ec)
        level = archive(conn, "9414290", "noaa-tides", "water_level", "m")
        report["direct"] = verify_direct(dest, originals, level)
    return report


if __name__ == "__main__":
    root, private = map(Path, sys.argv[1:3])
    data = study(root, private)
    save(private/"support.json", data)
    print(data["salinity"]["common"], data["direct"].get("rows"))
