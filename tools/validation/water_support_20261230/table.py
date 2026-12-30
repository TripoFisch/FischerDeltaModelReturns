"""Rebuild the compact nine-region audit from the disaggregated receipts."""

from pathlib import Path
import json
from collections import Counter
import csv

here = Path(__file__).resolve().parent


def read(name):
    return json.loads((here / (name + ".json")).read_bytes())


static = [read("static-before"), read("static-after")]
pool = read("pool-hull")
lines = []
for name in pool:
    row = dict(region=name)
    for category, reaches in [
        (
            "river",
            [
                k
                for k in static[0][name]
                if k not in ("tidal", "delta", "bay", "coast", "sea")
            ],
        ),
        ("network", ["tidal", "delta"]),
        ("mesh", ["bay", "coast", "sea"]),
        ("seeds", list(static[0][name])),
    ]:
        for suffix, data in zip(("before", "after"), static):
            t = Counter()
            for k in reaches:
                if k in data[name]:
                    for field in (
                        ["poolSeeds"]
                        if category == "seeds"
                        else ["diagnostic", "check"]
                    ):
                        t.update(data[name][k][field])
            if suffix == "before":
                row[category + "_tested"] = t["tested"]
            assert t["tested"] == row[category + "_tested"]
            row[category + "_missing_" + suffix] = t["unsupported"]
            row[category + "_outside_" + suffix] = t["outside"]
    t = Counter(pool[name]["diagnostic"]) + Counter(pool[name]["check"])
    for k in [
        "steps",
        "controlDry",
        "guardedDry",
        "controlMoves",
        "guardedMoves",
        "wetToWetAcrossBank",
        "controlStuck",
        "guardedStuck",
    ]:
        row[k] = t[k]
    lines.append(row)
with (here / "regions.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(lines[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(lines)
