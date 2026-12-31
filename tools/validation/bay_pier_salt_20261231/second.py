"""Pressure plausibility and constrained shape comparisons after the second seal."""
from contextlib import closing
import csv
import gzip
import json
from pathlib import Path
import sys

import numpy as np

from depth import BEGIN, END, archive, stats
from grid import check, clock, db, digest, save
from shape import TRIAL
from verify import score_panel, support


def atmosphere(base, dest):
    known = json.loads((dest/"request.json").read_bytes())
    check(digest(dest/"sensor.csv") == known["sha256"], "sensor checksum")
    with closing(db(base/"mesh-history/store/fdmr.sqlite")) as conn:
        pressure = archive(conn, "9414290", "noaa-tides", "air_pressure", "hPa")
    pairs = []
    with (dest/"sensor.csv").open() as stream:
        reader = csv.reader(stream)
        next(reader)
        next(reader)
        for row in reader:
            t = clock(row[0])
            check(BEGIN <= t < END, "time bound")
            nearest = min(pressure, key=lambda s:abs(s-t), default=None)
            v = float(row[1] or "nan")
            if nearest is not None and abs(nearest-t) <= 180 and np.isfinite(v) and v != -9999:
                pairs.append((v, pressure[nearest]/10))
    if len(pairs) < 48:
        return dict(pairs=len(pairs))
    x, y = np.array(pairs).T
    return dict(pairs=len(x), correlation=float(np.corrcoef(x, y)[0, 1]),
                differences_if_kPa=stats(x-y))


def assess(base, dest):
    primary, controls = support(dest)
    receipt = json.loads((dest/"shape.json").read_bytes())
    out = dest/"shaped.jsonl.gz"
    check(receipt["parent"] == primary["digest"] and receipt["digest"] == digest(out)
          and receipt["methods"] == list(TRIAL), "second seal")
    with gzip.open(out) as f:
        options = {(r["site"], r["minute"], r["issue"]):r for r in map(json.loads, f)}
    check(controls.keys() == options.keys(), "incomplete controls")
    for key, current in options.items():
        prior = controls[key]
        check(all(current[k] == prior[k] for k in ("issue", "release", "group", "t")), "clocks")
        for a, b in zip(current["values"], prior["values"], strict=True):
            check(a[:2] == b[:2] and a[-1] == b[-1], "changed score baseline")
    registry = {**receipt, "cases":primary["cases"]}
    return dict(pressure=atmosphere(base, dest), forecasts=score_panel(base, registry, options))


if __name__ == "__main__":
    root, private = map(Path, sys.argv[1:3])
    result = assess(root, private)
    save(private/"second.json", result)
    print(result["pressure"])
