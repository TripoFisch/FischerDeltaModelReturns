"""Read the earlier source records without modifying the archived clocks."""

import json
import os
from collections import Counter
from pathlib import Path
from unittest.mock import patch

import az_records
import numpy as np
from az_records import EXPECTED, decode_stamp, hourly
from rr_data import mean
from source_hours import DAY, H, stamp

from rs_source import CACHE, TS, YEARS, digest, inventory

KEYS = ("ORF25", "FRA25", "FTA25", "FOW25", "GRL25")
SOURCE = ("ORF20", "TFB20", "TAB15", "TAB272", "THA85")


def read_history(y):
    assert y in YEARS
    series = {k: {} for k in EXPECTED}
    log = {k: Counter() for k in EXPECTED}
    receipts = {}
    for name, url in inventory(y):
        p = CACHE / (name + ".bin")
        meta = json.loads(p.with_suffix(".receipt").read_bytes())
        assert (
            digest(p) == meta["sha256"] and url == meta["url"] and meta["status"] == 200
        )
        receipts[name] = meta
        rows = json.loads(p.read_bytes())
        assert isinstance(rows, list)
        for r in rows:
            assert r["durCode"].lower() == name[-1]
            k, t, val = decode_stamp(r)
            assert (
                k in series
                and stamp(f"{y}-07-22") <= t <= stamp(f"{y}-11-21")
                and t % 900 == 0
            )
            q = series[k]
            if t in q:
                assert q[t] == val
                log[k]["overlap"] += 1
            q[t] = val
    cnt = Counter()
    for old in (
        Path(os.environ["BIOCACHE"]) / f"fra-{y}-H.bin",
        Path(os.environ["FECACHE"]) / f"season-{y}-H.bin",
    ):
        for r in json.loads(old.read_bytes()):
            name = r["stationId"] + str(r["SENSOR_NUM"])
            if name != "FRA25":
                continue
            k, t, val = decode_stamp(r)
            if t in series[k]:
                cnt["compared"] += 1
                cnt["changed"] += series[k][t] != val
    totals = {}
    for k, q in series.items():
        for t, (value, quality) in q.items():
            if t % H == 0:
                log[k][
                    "missing" if value is None else "flagged" if quality else "valid"
                ] += 1
        totals[k] = {
            **log[k],
            "start": min(q) if q else None,
            "end": max(q) if q else None,
        }
    return series, {"receipts": receipts, "counts": totals, "prior_comparison": cnt}


def panel(y):
    assert y in (*YEARS, 2023)
    if y == 2023:
        with patch.object(az_records, "CACHE", Path(os.environ["AZRAW"])):
            data, _ = az_records.records(y)
        info = {}
    else:
        data, info = read_history(y)
    with np.load(TS / f"water-{y}.npz", allow_pickle=False) as file:
        stamps = file["hours"]
        keep = (stamps >= stamp(f"{y}-07-23")) & (stamps <= stamp(f"{y}-11-21"))
        for name in (*KEYS[2:], "THA85"):
            data[name] = {
                t: (v, str(b))
                for t, v, b in zip(
                    stamps[keep],
                    file[name][keep],
                    file[name + "_flags"][keep],
                    strict=True,
                )
            }
    return data, info


def sample(y, archive, mode):
    t, obs, flags, pivot = hourly(y, archive, mode)
    issue = stamp(f"{y}-08-03") + np.arange(96) * DAY
    j = np.searchsorted(t, issue)
    targets = j[:, None] + np.arange(1, 15)
    np.testing.assert_array_equal(t[j], issue)
    assert np.all(t[targets] > issue[:, None]) and issue[-1] == stamp(f"{y}-11-06")
    readings = {}
    answers = {}
    support = {}
    for key in (*KEYS, *SOURCE):
        a = obs[key]
        previous = a[j].copy()
        late = (mode == "embargo") | ((mode == "civil") & (issue < pivot))
        previous[late, -1] = np.nan
        for n, cut in enumerate(j):
            temporary = a.copy()
            temporary[cut + 1 :] = np.nan
            if late[n]:
                temporary[cut, -1] = np.nan
            np.testing.assert_array_equal(previous[n], temporary[cut])
        last = np.where(
            np.isfinite(previous[:, -1]),
            previous[:, -1],
            np.where(np.isfinite(previous[:, -2]), previous[:, -2], previous[:, -3]),
        )
        daily = mean(previous)
        readings[key] = daily
        support[key] = {
            "days": np.isfinite(daily).sum(),
            "last": np.isfinite(last).sum(),
            "complete_history": (
                np.isfinite(previous).all(-1) & ~flags[key][j].any(-1)
            ).sum(),
        }
        if key in KEYS:
            readings[key + "_last"] = last
            readings[key + "_cycle"] = previous
            values = a[targets]
            answers[key] = {
                "hours": values,
                "daily": mean(values),
                "dates": t[targets],
                "clean": np.isfinite(values).all(-1) & ~flags[key][targets].any(-1),
            }
    return {"start": issue, **readings}, answers, support
