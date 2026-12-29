"""The only river observations admitted are before the launch. No future-flow reconstruction."""

from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlencode

import numpy as np

from atmos import DATES
from collect_strait import RAW, get
from support_strait import civil, dump, number, timestamp

SITES = ("11447650", "11303500")
CFS = 0.028316846592


def origins():
    named = [
        q[:10].replace("-", "")
        for q in json.loads(Path("cycles-matched.json").read_bytes())["issues"]
    ]
    return DATES + named


def url(date, site):
    assert date in origins() and site in SITES
    launch = timestamp(date) + 9 * 3600
    a, b = [civil(launch - i * 3600).replace("+00:00", "Z") for i in (26, 1)]
    return (
        "https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items?"
        + urlencode(
            {
                "monitoring_location_id": "USGS-" + site,
                "f": "json",
                "limit": 2000,
                "parameter_code": "00060",
                "time": a + "/" + b,
            }
        )
    )


def decode(rows, date, site):
    launch = timestamp(date) + 9 * 3600
    by_time = defaultdict(list)
    counts = Counter()
    tags = Counter()
    for r in rows:
        i = r["properties"]
        assert (
            i["parameter_code"] == "00060"
            and i["monitoring_location_id"] == "USGS-" + site
        )
        assert i["unit_of_measure"] == "ft^3/s"
        assert i["time"].endswith("+00:00")
        t = timestamp(i["time"])
        assert launch - 26 * 3600 <= t <= launch - 3600
        # Right-closed time intervals end at 08 UTC.
        if t == launch - 26 * 3600 or not np.isfinite(number(i["value"])):
            continue
        by_time[t].append(float(i["value"]) * CFS)
        counts[str(i.get("time_series_id"))] += 1
        tags[str(i.get("qualifier"))] += 1
    hourly = defaultdict(list)
    for t, values in by_time.items():
        hourly[(launch - t) // 3600].append(values[0])
    status = (
        len(hourly) >= 20
        and len(counts) == 1
        and all(len(v) == 1 for v in by_time.values())
    )
    q = float(np.mean([np.mean(v) for v in hourly.values()])) if status else None
    return {
        "station": site,
        "hours": len(hourly),
        "points": len(by_time),
        "series": dict(counts),
        "flags": dict(tags),
        "mean_m3_s": q,
        "eligible": bool(status and q > 0),
    }


def collect(days):
    report = {}
    for day in days:
        tasks = {}
        for site in SITES:
            key = f"river-{day}-{site}"
            failure = RAW / (key + ".unavailable")
            if (
                "fetch" not in sys.argv
                and not (RAW / key).exists()
                and not failure.exists()
            ):
                raise RuntimeError(
                    "Missing raw snapshot. Collect windows separately respecting API limits."
                )
            data = None if failure.exists() else get(key, url(day, site), "USGS")
            if (
                failure.exists()
                and "429" in failure.read_text()
                and "fetch" in sys.argv
            ):
                raise RuntimeError("Archive rate-limited. Retain unavailable records.")
            rows = json.loads(data).get("features", []) if data else []
            tasks[site] = decode(rows, day, site)
        report[day] = tasks
        print(
            day,
            [(r["hours"], round(r["mean_m3_s"] or 0, 1)) for r in tasks.values()],
            flush=True,
        )
    if len(days) > 1:
        dump("river", report)
    else:
        print(report)


if __name__ == "__main__":
    collect(origins()[:1] if "probe" in sys.argv else origins())
