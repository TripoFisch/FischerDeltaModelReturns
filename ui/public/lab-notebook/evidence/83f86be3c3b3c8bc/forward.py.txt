"""Verify the frozen extension with later receipts. Never regenerate a fitted issue."""
import json
from pathlib import Path
import sys
import time
import tomllib

import numpy as np

from grid import HOUR, check, clock, digest, iso, save
from seal import CANDIDATES, NAMES
from verification import aligned, observed_depth, sealed, sensors, series, values


def actual(data, private, asof):
    receipt, cases = sealed(private, "issued")
    published = Path(__file__).with_name("issued.json")
    if published.exists():
        check(json.loads(published.read_bytes()) == receipt, "archived receipt differs")
    issued, start = clock(receipt["sealed"]), clock(receipt["through"])+HOUR
    check(issued < start and issued <= asof <= time.time(), "verification time")
    end = clock(receipt["last_flow"])//HOUR*HOUR
    links = receipt["stations"]
    limits = tomllib.loads((data/"model/regions/sf-bay-delta/fishing.toml").read_text())[
        "green_sturgeon"]["temperature_c"]
    seen = sensors(data, links, start, min(asof, end), asof)
    path = data/"china219/SCQC1.ocean"
    depth, counts = observed_depth(path, seen["SCQC1"])
    result = dict(sha256=receipt["sha256"], first=iso(start), last=iso(end), asof=iso(asof),
                  elapsed=asof >= end, methods=CANDIDATES, ndbc=digest(path), depths=counts,
                  thermal_limits=limits)
    for (key, site, radius), rows in cases.items():
        if key not in ("prospective", "prospective_corrected"):
            continue
        row, = rows
        info = links[site]
        series_time = row["anchor"]+np.arange(1, row["steps"]+1)*HOUR
        check(series_time[0] == start and series_time[-1] == end, "branch hour")
        obs = seen[site]
        sample = dict(time=series_time, lead=np.arange(1, row["steps"]+1), candidate=values(row),
                      target=np.array([obs.get(t, [np.nan, np.nan]) for t in series_time]),
                      immersion=np.array([depth.get(t, np.nan) for t in series_time]))
        if site == "exploratorium-seabird":
            sample = aligned(sample, obs)
        group = result.setdefault(key, {}).setdefault(str(radius), {}).setdefault(site, {})
        for name in info["fields"]:
            group[name] = series(sample, "target", NAMES.index(name), limits, radius == 5000,
                                 site == "SCQC1", hindsight=False)
    return result


if __name__ == "__main__":
    root, locked, cutoff, output = sys.argv[1:]
    save(Path(output), actual(Path(root), Path(locked), clock(cutoff)))
