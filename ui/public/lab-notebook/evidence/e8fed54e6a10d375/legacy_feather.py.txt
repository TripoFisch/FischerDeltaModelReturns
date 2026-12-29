"""Earlier summer panels and overlap checks. Never add these products to issue inputs."""

import json
import sys
from collections import Counter
from datetime import datetime
from urllib.parse import urlencode

import numpy as np
from source_hours import measure, stamp

from feather_data import average, panel
from feather_inputs import CACHE, CDEC, DAY, H, digest, read, retrieve, save
from skill_feather import errors

START = 2002
KEYS = ("FRA25", "THA85", "ORO15")
DAYS = 140


def request(y, j):
    assert START <= y <= 2022 and 0 <= j <= 2
    if j:
        assert 2014 <= y <= 2020
        station, sensor, mode = "FOW", 25, "E"
        first, last = (("05-12", "07-22"), ("07-22", "10-01"))[j - 1]
    else:
        station, sensor, mode = "FRA,THA,ORO", "25,85,15", "D"
        first, last = "05-12", "10-01"
    link = CDEC + urlencode(
        {
            "Stations": station,
            "SensorNums": sensor,
            "dur_code": mode,
            "Start": f"{y}-{first}",
            "End": f"{y}-{last}",
        },
        safe=",",
    )
    name = f"older-{y}-{j}"
    if not (CACHE / (name + ".bin")).exists():
        assert sum(p.stat().st_size for p in CACHE.glob("older-*.bin")) <= 28_000_000
    p, q = retrieve(name, link)
    records = json.loads(p.read_bytes())
    assert all(
        r["durCode"] == mode and r["stationId"] in station.split(",") for r in records
    )
    return {**q, "records": len(records)}


def order():
    archive = {}
    for y in range(2022, START - 1, -1):
        archive[str(y)] = [
            request(y, j) for j in ((0, 1, 2) if 2014 <= y <= 2020 else (0,))
        ]
        print(y, [p["records"] for p in archive[str(y)]], flush=True)
    save("summer-receipts", archive)


def files(y):
    for item in read("summer-receipts")[str(y)]:
        p = CACHE / item["path"]
        assert digest(p) == item["sha256"]
        yield from json.loads(p.read_bytes())


def history(y):
    start = stamp(str(y) + "-05-12")
    a = np.full((DAYS + 3, len(KEYS)), np.nan)
    hourly = {}
    audit = {}
    for v in files(y):
        s = int(v["SENSOR_NUM"])
        k = v["stationId"] + str(s)
        if k not in KEYS and k != "FOW25":
            continue
        stats = audit.setdefault(k, Counter())
        stats["flags_" + str(v["dataFlag"])] += 1
        t = stamp(datetime.strptime(v["date"], "%Y-%m-%d %H:%M").isoformat())
        u = stamp(datetime.strptime(v["obsDate"], "%Y-%m-%d %H:%M").isoformat())
        stats["offset_minutes_" + str((u - t) // 60)] += 1
        value = measure(v, s)
        if value is None:
            stats["invalid"] += 1
            continue
        if k == "FOW25":
            if t % H:
                stats["not_on_hour"] += 1
                continue
            assert t == u
            if t in hourly:
                assert value == hourly[t]
                stats["repeat"] += 1
            hourly[t] = value
        else:
            assert (t - start) % DAY == 0
            j = (t - start) // DAY
            assert 0 <= j < len(a) and not np.isfinite(a[j, KEYS.index(k)])
            a[j, KEYS.index(k)] = value
    return a, hourly, audit


def overlap():
    report = {}
    for civil in (False, True):
        timings = {}
        for offset in (-1, 0, 1):
            weeks = np.arange(1, DAYS)
            splits = {}
            for y in (2021, 2022):
                q, _, _ = history(y)
                t, v, _f, _e, _tag = panel(y, civil)
                assert len(t) == DAYS
                base = average(v)[weeks, 3:][:, [0, 1, 3]]
                splits[y] = q[weeks + offset] - base
            joint = np.stack(list(splits.values()))
            timings[str(offset)] = {
                k: {
                    "both": errors(joint[:, :, j]),
                    "2021": errors(joint[0, :, j]),
                    "2022": errors(joint[1, :, j]),
                }
                for j, k in enumerate(KEYS)
            }
        report["civil" if civil else "main"] = timings
    for mode, c in report.items():
        print(
            mode,
            {
                k: [
                    round(c[s][k]["both"]["rmse"], 3) if c[s][k]["both"] else None
                    for s in c
                ]
                for k in KEYS
            },
        )
    rows = {}
    for y in range(START, 2023):
        a, w, audit = history(y)
        rows[y] = {
            "flags": audit,
            "hourly": len(w),
            "valid_days": np.isfinite(a).sum(0).tolist(),
        }
    save("calendar-overlap", report)
    save("calendar-status", rows)
    print([v["valid_days"] for v in rows.values()])
    print([v["hourly"] for v in rows.values() if v["hourly"]])


if __name__ == "__main__":
    if sys.argv[1:] == ["get"]:
        order()
    elif sys.argv[1:] == ["compare"]:
        overlap()
    else:
        raise ValueError("Specify get or compare")
