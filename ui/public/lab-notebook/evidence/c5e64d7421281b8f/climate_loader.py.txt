"""Freeze public thermometer readings separately from the later transfer test."""

import gzip
import hashlib
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from fdmr_adapters.cdec import SENSORS, to_utc

from earlier_data import batches
from thermal_memory import HERE, H, inputs, put


def unpack(year, folder):
    groups, _ = inputs()
    sites = [s for g in groups.values() for s in g]
    raw = {s: {} for s in sites}
    conflicts = {s: set() for s in sites}
    status = {s: Counter() for s in sites}
    units = {s: Counter() for s in sites}
    pages = []
    sensor = SENSORS["water_temperature"]
    lo, hi = sensor.plausible
    for key, url, codes, duration in batches(year):
        path = folder / str(year) / (key + ".json.gz")
        with gzip.open(path) as f:
            payload = f.read()
        records = json.loads(payload)
        pages.append(
            {
                "url": url,
                "records": len(records),
                "sha256": hashlib.sha256(payload).hexdigest(),
            }
        )
        for row in records:
            s = row["stationId"]
            assert (
                s in codes
                and row["durCode"] == duration
                and int(row["SENSOR_NUM"]) == 25
            )
            t = to_utc(row["date"])
            if t % H:
                continue
            if row["value"] is None:
                status[s]["missing"] += 1
                continue
            units[s][row["units"]] += 1
            x = sensor.convert[row["units"]](float(row["value"]))
            if not lo <= x <= hi:
                status[s]["outside"] += 1
                continue
            flag = str(row.get("dataFlag") or "").strip()
            status[s]["flag-" + flag] += 1
            if t in raw[s] and raw[s][t] != x:
                conflicts[s].add(t)
            raw[s][t] = x
    archive = {}
    for s in sites:
        rows = sorted((t, x, -1.0) for t, x in raw[s].items() if t not in conflicts[s])
        a = archive[s] = np.array(rows, dtype=float).reshape(-1, 3)
        status[s]["conflicts"] = len(conflicts[s])
        status[s]["hourly"] = len(rows)
        if len(rows) > 1:
            status[s]["max_gap"] = np.diff(a[:, 0]).max() / H
    put(f"climate-{year}.json", {"pages": pages, "sites": status, "units": units})
    np.savez_compressed(HERE / f"climate-{year}.npz", **archive)
    print(year, [len(a) for a in archive.values()])


if __name__ == "__main__":
    for y in range(2019, 2023):
        unpack(y, Path(os.environ["RESEARCH"]) / "input")
    if sys.argv[1:] == ["confirm"]:
        assert (HERE / "climate-lock.json").is_file()
        unpack(2023, Path(os.environ["RESEARCH"]) / "input")
