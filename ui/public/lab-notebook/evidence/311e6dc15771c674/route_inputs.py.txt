"""Small archive adapters for the follow-up. Keep the prior study read-only."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlencode

import archive_rain as first
import issued_rain as qine
from supply import CACHE, digest, fetch

EARLY = first.DATES
HERE = Path(__file__).resolve().parent
RAIN = HERE.parent / "bay_tributary_rain_20261229"
SOURCE = Path(os.environ["RAINCACHE"])
DATES = {
    "dev": EARLY["dev"],
    "check": EARLY["check"],
    "test": ["20231205", "20231219", "20240116", "20240130", "20240206", "20240220"],
}
PICKS = {"dev": [0, 3, 6], "check": [0, 1, 7], "test": [0, 3, 5]}
GAUGES = ("KWK", "IGO", "COW", "CWA", "BAT", "BND", "COL", "WLK", "MLW", "CLW", "TIS")
IDS = {
    "BND": "BDBC1",
    "COL": "CLUC1",
    "WLK": "WLKC1",
    "MLW": "CLSC1",
    "CLW": "CLAC1",
    "TIS": "TISC1",
}


def save(name, record):
    (HERE / (name + ".json")).write_text(
        json.dumps(record, indent=1, allow_nan=False) + "\n"
    )


def read(name):
    path = HERE / (name + ".json")
    if not path.exists():
        path = RAIN / path.name
    return json.loads(path.read_bytes())


def loc(item):
    if not hasattr(loc, "index"):
        loc.index = {}
        for root in [SOURCE, CACHE]:
            for p in root.glob("*.receipt"):
                f = p.with_suffix("")
                if not f.exists():
                    continue
                k = json.loads(p.read_bytes())
                loc.index[k["sha256"]] = f
    f = loc.index[item["sha256"]]
    assert digest(f) == item["sha256"]
    return f


def rain_dates(group):
    return [DATES[group][i] for i in PICKS[group]]


def native(day, group, kind):
    # Reuse the four-point reader in two overlapping blocks.
    import numpy as np

    blocks = []
    for pos in ((0, 1, 2, 3), (0, 1, 4, 5)):
        subset = {list(IDS)[j]: list(IDS.values())[j] for j in pos}
        with patch.multiple(qine, read=read, loc=loc, IDS=subset):
            arr, meta = qine.native(day, group, kind)
            if arr is None:
                return arr, meta
            blocks.append(arr)
    assert np.array_equal(blocks[0][:, :2], blocks[1][:, :2], equal_nan=True)
    values = np.concatenate((blocks[0], blocks[1][:, 2:]), axis=1)
    can = np.isfinite(values[20:]).reshape(14, 24, 6, -1).all((1, 3))
    meta["supported_days_by_point"] = can.sum(0).tolist()
    return values, meta


def rain(day, group):
    with patch.multiple(qine, read=read, loc=loc):
        return qine.weather(day, group)


def acquire(mode):
    # The earlier collector takes fixed calendar and file-provider globals.
    # Redefine them only inside this process. Never write to the former study.
    with patch.multiple(
        first, DATES=DATES, WET=PICKS, save=lambda name, q: save(name[:-5], q)
    ):
        if mode == "rain":
            first.rain("test")
        if mode == "water":
            first.water("test")


def cdec(stations, dur, start, end, tag, sensor=20):
    assert start[:4] != "2025" and end[:4] != "2025"
    suffix = urlencode(
        {
            "Stations": ",".join(stations),
            "SensorNums": sensor,
            "dur_code": dur,
            "Start": start,
            "End": end,
        }
    )
    return fetch(
        "https://cdec.water.ca.gov/dynamicapp/req/JSONDataServlet?" + suffix,
        tag + ".json",
        11000000,
    )


def pilot():
    from collections import Counter

    out = {}
    for dur in ["H", "E", "D"]:
        name = "trial-" + dur
        item = cdec(GAUGES, dur, "2024-11-21", "2024-11-23", name)
        out[name] = item
        rows = json.loads((CACHE / (name + ".json")).read_bytes())
        print(dur, Counter((r["stationId"], r["units"]) for r in rows))
        if rows:
            print(rows[0])
    save("pilot", out)


if __name__ == "__main__":
    if sys.argv[1] == "pilot":
        pilot()
    else:
        acquire(sys.argv[1])
