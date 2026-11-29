"""The Delta's land units (#128): each DSM2 node's land area by land type and
soil, from DWR's DeltaCD inputs (ref:dwr_deltacd), into
regions/sf-bay-delta/land_units.json.

DeltaCD (DWR's Delta channel depletion model, DETAW's successor) gives each
subarea (island or land group) its acreage, whether its soil is lowland
(organic) or upland (mineral), and the share of its drainage that reaches
each DSM2 node. A node's land unit is the land draining to it: the sum over
subareas of acreage times that share. The Delta's 168 subareas are farmed
islands; Suisun Marsh's 15 are managed wetlands (DWR's Suisun channel
depletion inputs, the same model's). The land types' store depths are in
land.toml, so a type's values change there, not here.

usage:  python tools/land_units.py [--out regions/sf-bay-delta/land_units.json]
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import urllib.request
from collections import defaultdict
from pathlib import Path

REPO = "CADWRDeltaModeling/deltacd"
COMMIT = "165022f54759672e8e6ae040db5589ffd9a3cb77"  # 29 Oct 2026
FILES = "tests/testinputs/inputs"
SETS = {"farmed-island": "dsm2", "managed-wetland": "suisun"}  # land type: DeltaCD's input set
ACRE_M2 = 4046.8564224
SOIL = {"low": "lowland", "up": "upland"}


def fetch(name: str) -> list[dict]:
    url = f"https://raw.githubusercontent.com/{REPO}/{COMMIT}/{FILES}/{name}"
    with urllib.request.urlopen(url, timeout=60) as r:
        return list(csv.DictReader(io.StringIO(r.read().decode("utf-8"))))


def build() -> dict:
    units: dict[str, dict] = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    totals = {}
    for land_type, tag in SETS.items():
        info = {r["area_id"]: r for r in fetch(f"subarea_info_{tag}.csv")}
        for r in fetch(f"drainage_factors_{tag}.csv"):
            a = info[r["area_id"]]
            units[r["node"]][land_type][SOIL[a["uplow"].strip()]] += float(a["acreage"]) * float(r["factor"]) * ACRE_M2
        totals[land_type] = {"subareas": len(info), "acres": sum(float(a["acreage"]) for a in info.values())}
    return {
        "source": f"ref:dwr_deltacd: https://github.com/{REPO}/tree/{COMMIT}/{FILES} "
                  "(subarea_info_*.csv, drainage_factors_*.csv; *_dsm2 the Delta, *_suisun Suisun Marsh)",
        "unit": "m2 of land draining to the node, by land type and soil",
        "totals": totals,
        "units": {n: {t: {s: round(m2) for s, m2 in soils.items()} for t, soils in units[n].items()}
                  for n in sorted(units, key=int)},
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "regions/sf-bay-delta/land_units.json")
    a = ap.parse_args()
    d = build()
    a.out.write_bytes((json.dumps(d, indent=1) + "\n").encode("utf-8"))
    print(a.out, len(d["units"]), "nodes", d["totals"])


if __name__ == "__main__":
    main()
