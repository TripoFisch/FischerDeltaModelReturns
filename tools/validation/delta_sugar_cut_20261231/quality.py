"""CDEC JSON labels are fixed PST. CSV labels use Pacific civil time."""
from __future__ import annotations

from collections import Counter
import csv
from datetime import datetime
from itertools import groupby
import math

import numpy as np
from fdmr_adapters.cdec import to_utc

from capture import CIVIL, SENSORS
from entrance import digest, read, require


def parse(file, item):
    require(digest(file) == item["sha256"], "retrieval receipt")
    sensor = item["sensor"]
    records = []
    omitted = Counter()
    if item["format"] == "JSON":
        for r in read(file):
            require((r["stationId"], r["durCode"], r["SENSOR_NUM"], r["units"].lower()) ==
                    ("SGA", "E", sensor, SENSORS[sensor].lower()), "source metadata JSON")
            records.append((to_utc(r["date"]), r["date"] == r["obsDate"], r["value"], r["dataFlag"]))
    else:
        with file.open(encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                require((r["STATION_ID"], r["DURATION"], int(r["SENSOR_NUMBER"]), r["UNITS"].lower()) ==
                        ("SGA", "E", sensor, SENSORS[sensor].lower()), "source metadata CSV")
                at = datetime.strptime(r["DATE TIME"], "%Y%m%d %H%M").replace(tzinfo=CIVIL)
                if at.utcoffset() != at.replace(fold=1).utcoffset():
                    omitted["ambiguous"] += 1
                    continue
                records.append((int(at.timestamp()), r["DATE TIME"] == r["OBS DATE"], r["VALUE"], r["DATA_FLAG"]))
    require(len(records) + omitted["ambiguous"] == item["records"], "new record count")
    times = Counter(r[0] for r in records)
    accepted = {}
    flags = Counter()
    for t, same, v, flag in records:
        try:
            value = float(v)
        except (TypeError, ValueError):
            value = math.nan
        if times[t] > 1:
            omitted["duplicate"] += 1
        elif not same:
            omitted["observation_time"] += 1
        elif (flag or "").strip():
            flags[flag] += 1
            omitted["flag"] += 1
        elif not math.isfinite(value) or value <= -9999 or (sensor == 100 and value < 0):
            omitted["invalid"] += 1
        elif t % 900:
            omitted["off_clock"] += 1
        else:
            accepted[t] = value
    return accepted, dict(records=item["records"], accepted=len(accepted), flags=dict(flags), excluded=dict(omitted))


def drop_plateaus(values, stamps):
    """Withhold a 12-hour flat run at exactly equal instrument precision."""
    stuck = []
    cursor = 0
    for x, chunk in groupby(values):
        n = sum(1 for _ in chunk)
        if np.isfinite(x) and n >= 48:
            stuck.append(dict(first=int(stamps[cursor]), last=int(stamps[cursor+n-1]), samples=n))
            values[cursor:cursor+n] = np.nan
        cursor += n
    return stuck


def paired(dirpath, requests, case, sensor, meta):
    grid = np.arange(meta["issue"] - 6 * 3600, meta["end"] + 1, 900)
    x = []
    report = {}
    for fmt in ("json", "csv"):
        name = f"{case}-{sensor}.{fmt}"
        entry = requests[name]
        require((sensor, case, fmt) == (entry["sensor"], entry["case"], entry["format"].lower()), "mixed source")
        table, report[fmt] = parse(dirpath / name, entry)
        x.append(np.array([table.get(t, np.nan) for t in grid]))
    a, b = x
    both = np.isfinite(a) & np.isfinite(b)
    same = both & np.isclose(a, b, atol=.0001, rtol=0)
    y = np.where(same, a, np.nan)
    withheld = drop_plateaus(y, grid)
    prior = y[:25]
    hold = float(prior[np.isfinite(prior)][-1]) if np.isfinite(prior).any() else None
    values = y[25:]
    require(len(values) == meta["targets"], "target length")
    gaps = [sum(1 for _ in group) for live, group in groupby(np.isfinite(values)) if not live]
    missing = sorted(set((grid[25:] - meta["issue"] - 1) // 86400) -
                     set((grid[25:][np.isfinite(values)] - meta["issue"] - 1) // 86400))
    report.update(unsupported=int(np.sum(np.isfinite(a) != np.isfinite(b))),
                  disagreement=int((both & ~same).sum()), paired=int(np.isfinite(values).sum()),
                  withheld=withheld, longest_gap_quarters=max(gaps or [0]), absent_days=[int(k + 1) for k in missing],
                  baseline=hold is not None)
    return values, hold, report
