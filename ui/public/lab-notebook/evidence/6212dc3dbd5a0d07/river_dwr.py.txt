"""DWR hourly flow sensitivity. Never re-request USGS from this script."""

import datetime as dt
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
from fdmr_adapters import cdec

from atmos import ALTERNATE
from collect_strait import RAW, get
from river import CFS, SITES, origins
from support_strait import dump, number, read, timestamp

GAUGES = ("FPT", "VNS")


def request(day):
    assert day in origins() + ALTERNATE
    target = dt.datetime.strptime(day, "%Y%m%d")

    def label(t):
        return t.strftime("%Y-%m-%dT%H:%M")

    q = {
        "Stations": ",".join(GAUGES),
        "SensorNums": 20,
        "dur_code": "H",
        "Start": label(target - dt.timedelta(hours=24)),
        "End": label(target),
    }
    body = get(day + "-dwr", cdec.BASE + "?" + urlencode(q, safe=","), "CDEC")
    return json.loads(body) if body else []


def inspect(day, code, station, dst):
    rows = read(day + "-dwr") if (RAW / (day + "-dwr")).exists() else []
    clock = 7 if dst and day[4:6] != "12" else 8
    issue = timestamp(day) + 9 * 3600
    hours = defaultdict(list)
    status = Counter()
    for row in rows:
        assert row["stationId"] in GAUGES
        if row["stationId"] != code:
            continue
        assert (row["durCode"], row["SENSOR_NUM"], row["sensorType"], row["units"]) == (
            "H",
            20,
            "FLOW",
            "CFS",
        )
        local = dt.datetime.strptime(row["date"], "%Y-%m-%d %H:%M").replace(
            tzinfo=dt.UTC
        )
        t = int(local.timestamp()) + clock * 3600
        value = number(row["value"])
        if t <= issue - 26 * 3600 or t > issue - 3600 or local.minute != 0:
            status["outside"] += 1
        elif row["date"] != row["obsDate"]:
            status["other_stamp"] += 1
        elif not np.isfinite(value) or value in cdec.MISSING:
            status["missing"] += 1
        elif str(row.get("dataFlag") or "").strip():
            status["flagged"] += 1
        else:
            status["observed"] += 1
            hours[t].append(value * CFS)
    admitted = len(hours) >= 20 and all(len(v) == 1 for v in hours.values())
    mean = float(np.mean([v[0] for v in hours.values()])) if admitted else None
    stats = {
        "gauge": code,
        "offset": clock,
        "hours": len(hours),
        "status": dict(status),
        "mean_m3_s": mean,
        "eligible": bool(admitted and mean > 0),
    }
    key = f"river-{day}-{station}"
    if not (RAW / key).exists() or not admitted:
        return stats
    usgs = read(key)
    exact = {}
    for row in usgs["features"]:
        val = row["properties"]
        assert val["time"].endswith("+00:00")
        t = timestamp(val["time"])
        if t in hours:
            assert t not in exact
            if np.isfinite(number(val["value"])):
                exact[t] = float(val["value"]) * CFS
    alias = json.loads(Path("river.json").read_text())[day][station]
    if alias["eligible"] and exact:
        delta = [hours[t][0] - q for t, q in exact.items()]
        stats["overlap"] = {
            "hours": len(delta),
            "usgs_mean_m3_s": alias["mean_m3_s"],
            "delta_mean_pct": 100 * (mean / alias["mean_m3_s"] - 1),
            "hourly_rmse_m3_s": float(np.sqrt(np.mean(np.square(delta)))),
            "hourly_bias_m3_s": float(np.mean(delta)),
        }
    return stats


def compare(dst):
    out = {}
    summary = {}
    for day in origins():
        out[day] = {s: inspect(day, c, s, dst) for s, c in zip(SITES, GAUGES)}
    for s in SITES:
        matched = [v[s]["overlap"] for v in out.values() if "overlap" in v[s]]
        median = (
            float(np.median([abs(x["delta_mean_pct"]) for x in matched]))
            if matched
            else None
        )
        gaps = sum(not row[s]["eligible"] for row in out.values())
        n = sum(x["hours"] for x in matched)
        summary[s] = {
            "valid": len(out) - gaps,
            "comparisons": len(matched),
            "median_abs_mean_pct": median,
            "max_abs_mean_pct": max(abs(x["delta_mean_pct"]) for x in matched)
            if matched
            else None,
            "paired_hours": n,
            "hourly_rmse_m3_s": float(
                np.sqrt(
                    sum(x["hours"] * x["hourly_rmse_m3_s"] ** 2 for x in matched) / n
                )
            )
            if n
            else None,
            "eligible": bool(matched and median <= 10),
        }
    tag = "daylight" if dst else "fixed"
    dump("dwr-" + tag, out)
    dump("dwr-" + tag + "-support", summary)
    print(tag, summary)


if __name__ == "__main__":
    if "collect" in sys.argv:
        for day in origins():
            request(day)
    for dst in (False, True):
        compare(dst)
