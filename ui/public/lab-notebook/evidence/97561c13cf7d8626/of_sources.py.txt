"""Document the new stations without hiding missing water-quality records."""

from __future__ import annotations

import html
import json
import re
import sys
from collections import Counter
from datetime import datetime
from unittest.mock import patch

import hp_sources as hp
import numpy as np
from prepare_spawn import records
from source_hours import H, measure, stamp

from of_acquire import GOALS, STATIONS, sites, sources
from of_fetch import CACHE, digest, save

CFS = 0.028316846592
AF = 1233.48183754752
NAMES = (
    "TFB20",
    "TFB46",
    "TAB272",
    "TAB15",
    "ORF20",
    "ORF25",
    "WQ425",
    "WQ525",
    "WQ461",
    "WQ561",
)
UNITS = {20: "CFS", 46: "AF", 272: "AF", 15: "AF", 25: "DEG F", 61: "MG/L"}


def cells(src):
    return [
        [
            html.unescape(re.sub("<.*?>", "", c, flags=re.DOTALL)).strip()
            for c in re.findall(
                r"<td[^>]*>(.*?)</td>", r, flags=re.DOTALL | re.IGNORECASE
            )
        ]
        for r in re.findall("<tr[^>]*>(.*?)</tr>", src, flags=re.DOTALL | re.IGNORECASE)
    ]


def inputs(group):
    result = {}
    for key, url, limit in sites() if group == "sites" else sources(group):
        p = CACHE / (key + ".bin")
        item = json.loads(p.with_suffix(".receipt").read_bytes())
        assert item["url"] == url and item["status"] == 200
        assert item["bytes"] == p.stat().st_size <= limit and item["sha256"] == digest(
            p
        )
        result[key] = item
    return result


def identity():
    result = {"receipts": inputs("sites"), "stations": {}, "search": {}}
    for k in STATIONS:
        src = (CACHE / ("station-" + k.lower() + ".bin")).read_text()
        name = next(
            re.sub("<.*?>", "", l).strip() for l in src.splitlines() if "<h2>" in l
        )
        t = cells(src)
        assert t[3][0] == "Latitude"
        result["stations"][k] = {
            "name": name,
            "position": t[3],
            "operator": t[4],
            "sensors": [
                r for r in t if len(r) == 6 and r[1].isdigit() and int(r[1]) in UNITS
            ],
            "notes": [r for r in t if len(r) == 2 and "Real-time FLOW" in r[1]],
        }
    for key in ("bbox", "sensor-25", "sensor-20", "sensor-85"):
        table = cells((CACHE / (key + ".bin")).read_text())
        result["search"][key] = sorted(
            r[0] for r in table if len(r) > 4 and "FEATHER RIVER" in r
        )
    return result


def decode(r, n):
    # No oxygen values in this study. Track non-missing stamps only.
    v = r["value"]
    if v is None or v in (-9999, -9998, -9997):
        return None
    if n == 61:
        return 1
    if n in (46, 272):
        return v * AF / H
    return measure(r, n)


def unpack(y, civil=False):
    assert y in GOALS
    receipts = inputs(y)
    rows = {s: {} for s in NAMES}
    meta = {s: Counter() for s in NAMES}
    for key in receipts:
        for r in json.loads((CACHE / (key + ".bin")).read_bytes()):
            n = int(r["SENSOR_NUM"])
            name = r["stationId"] + str(n)
            clock = r["date"]
            assert clock == r["obsDate"] and r["units"].strip() == UNITS[n]
            assert r["durCode"].lower() == key[-1]
            t = (
                stamp(datetime.strptime(clock, "%Y-%m-%d %H:%M").isoformat())
                - int(civil) * H
            )
            assert t % 900 == 0 and stamp(f"{y}-05-11") <= t <= stamp(f"{y}-08-01")
            values = rows[name]
            meta[name]["rows"] += 1
            item = (decode(r, n), (r["dataFlag"] or "").strip())
            if t in values:
                assert values[t] == item
                meta[name]["duplicate"] += 1
            values[t] = item
    with patch.object(hp.collect_spawn, "CACHE", hp.OBS):
        dates, raw, flags = records(y, "civil" if civil else "main")
    hours = dates[:, None] - H * np.arange(23, -1, -1)
    info = {}
    series = {}
    for k, values in rows.items():
        times = sorted(values)
        cnt = meta[k]
        if times:
            cnt["start"] = times[0]
            cnt["end"] = times[-1]
            cnt["mode_seconds"] = int(Counter(np.diff(times)).most_common(1)[0][0])
            for v, flag in values.values():
                cnt["flag-" + (flag or "blank") if v is not None else "missing"] += 1
        valid = [values.get(t, (None, "")) for t in hours.ravel()]
        a = np.array([v for v, _ in valid], float).reshape(hours.shape)
        q = np.array([bool(f) for _, f in valid]).reshape(hours.shape)
        info[k] = dict(
            cnt,
            valid_hours=np.isfinite(a).sum(),
            complete_days=np.all(np.isfinite(a) & ~q, axis=1).sum(),
            flagged_hours=q.sum(),
        )
        if k.endswith("61"):
            paired = k[:-2] + "25"
            info[k]["paired_events"] = sum(
                v is not None and rows[paired].get(t, (None, ""))[0] is not None
                for t, (v, _) in values.items()
                if hours.min() <= t <= hours.max()
            )
            info[k]["paired_hours"] = np.isfinite(series[paired] + a).sum()
            continue
        series[k] = a
        series[k + "flag"] = q
    for k, i in (
        ("FRA", 12),
        ("FTA", 5),
        ("FOW", 6),
        ("GRL", 7),
        ("THA", 10),
        ("GQ", 11),
    ):
        series[k] = raw[:, i]
        series[k + "flag"] = flags[:, i]
    return dates, series, {"receipts": receipts, "coverage": info}


if __name__ == "__main__":
    (mode,) = sys.argv[1:]
    if mode == "identity":
        save("identity", identity())
    else:
        y = int(mode)
        if y == 2026:
            from of_lock import selected

            selected()
        dates, a, receipt = unpack(y)
        save("support-" + mode, receipt)
        print(mode, {k: int(v["valid_hours"]) for k, v in receipt["coverage"].items()})
