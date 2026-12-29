"""Prepare hourly public data, retaining flags and explicit provenance."""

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


def compile_year(year):
    assert year in (2024, 2025)
    if year == 2025:
        assert (HERE / "transfer-lock.json").is_file()
    groups, _ = inputs()
    valid = [item for group in groups.values() for item in group]
    sensor = SENSORS["water_temperature"]
    raw = {s: {} for s in valid}
    duplicate = {s: set() for s in valid}
    flags = {s: Counter() for s in valid}
    units = {s: Counter() for s in valid}
    logs = {}
    pages = []
    lo, hi = sensor.plausible
    for k, url, sites, duration in batches(year):
        with gzip.open(
            Path(os.environ["RESEARCH"]) / "input" / str(year) / (k + ".json.gz")
        ) as f:
            a = f.read()
        data = json.loads(a)
        pages.append(
            {"url": url, "rows": len(data), "sha256": hashlib.sha256(a).hexdigest()}
        )
        for row in data:
            name = row["stationId"]
            assert (
                name in sites
                and int(row["SENSOR_NUM"]) == 25
                and duration == row["durCode"]
            )
            stamp = to_utc(row["date"])
            if stamp % H:
                continue
            x = row["value"]
            if x is None:
                continue
            units[name][row["units"]] += 1
            v = sensor.convert[row["units"]](float(x))
            if not np.isfinite(v) or not lo <= v <= hi:
                continue
            flag = str(row.get("dataFlag") or "").strip()
            flags[name][flag] += 1
            if stamp in raw[name] and raw[name][stamp] != v:
                duplicate[name].add(stamp)
            raw[name][stamp] = v
    archive = {}
    for s in valid:
        rows = sorted((t, v, -1) for t, v in raw[s].items() if t not in duplicate[s])
        a = archive[s] = np.array(rows, dtype=float).reshape(-1, 3)
        logs[s] = {
            "n": len(rows),
            "flag_counts": flags[s],
            "units": units[s],
            "conflicts": sorted(duplicate[s]),
            "max_gap_hours": (np.diff(a[:, 0]).max() / H if len(rows) > 1 else None),
        }
    put(f"weather-{year}.json", {"sites": logs, "pages": pages})
    np.savez_compressed(HERE / f"weather-{year}.npz", **archive)
    print(year, {s: len(a) for s, a in archive.items()})


if __name__ == "__main__":
    compile_year(int(sys.argv[1]))
