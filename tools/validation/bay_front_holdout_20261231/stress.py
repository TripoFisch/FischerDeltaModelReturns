"""Summarise a publication-delay stress test independently of the fixed test."""
from contextlib import closing
import gzip
import json
from pathlib import Path
import sys

import numpy as np

from delay import CLOCKS, DELAYS
from forecast import STARTS
from grid import check, db, digest, iso, save
from review import aggregate, lines, per_site, readback


def stress(base, dest):
    frozen, _, original, _ = readback(dest)
    receipts = json.loads((dest/"delay.json").read_bytes())
    path = dest/"synthetic.jsonl.gz"
    check(receipts["digest"] == digest(path) and receipts["fixed"] == frozen["digest"], "integrity")
    data = {n:{} for n in DELAYS}
    with gzip.open(path) as stream:
        for row in map(json.loads, stream):
            index = row["site"], row["start"]
            check(index not in data[row["wait"]], "repeated forecast")
            data[row["wait"]][index] = row
    report = dict(methods=CLOCKS, digest=receipts["digest"], results={})
    with closing(db(base/"mesh-history/store/fdmr.sqlite")) as conn:
        for delay in DELAYS:
            forecasts = data[delay]
            check(forecasts.keys() == original.keys(), "incomplete panel")
            supply = np.array([receipts["starts"][iso(t)][str(delay)]["counts"] for t in STARTS])
            missing = [t for t, entry in zip(STARTS, supply) if entry[0] == 0]
            recovered = [t for t, entry in zip(STARTS, supply) if entry[0] == 0 and entry[1] > 0]
            section = report["results"][str(delay)] = dict(lost=(supply == 0).sum(0).tolist(),
                                                              n=supply.sum(0).tolist())
            all_data = {r["id"]:lines(conn, r, forecasts, methods=CLOCKS) for r in frozen["stations"]}
            for name, starts in (("all", STARTS), ("failure", missing), ("restored", recovered)):
                by_site = {k:per_site([r for r in rows if r[0] in starts])
                           for k, rows in all_data.items()}
                section[name] = aggregate(by_site, CLOCKS, ("strict", "older"))
                if name == "all":
                    section["stations"] = by_site
                elif starts:
                    section[name]["ANH"] = by_site["ANH"]
    return report


if __name__ == "__main__":
    root, private = map(Path, sys.argv[1:3])
    values = stress(root, private)
    save(private/"stress.json", values)
    print(values["results"]["6"]["all"]["value"]["rmse"])
