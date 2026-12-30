"""Verify archived temperature station support for mapped mixed pools."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REGION = ROOT.parents[2] / "regions/sf-bay-delta"


def read(path):
    return json.loads(path.read_bytes())


def inspect(folder):
    a = read(folder / "pondsites.json")
    assert (
        a["archive"]
        == read(ROOT.parent / "heat216_optics_20261230/density.json")["archive"]
    )
    for k, v in a["sources"].items():
        assert (
            v
            == hashlib.sha256(
                (
                    ROOT.parents[2]
                    / "docs/lab-notebook/snapshots/heat216-pondsites-20261230/regions/sf-bay-delta"
                    / k
                    if k == "pool_water.json"
                    else REGION / k
                ).read_bytes()
            ).hexdigest()
        )
    assert a["instruments"] == sum(a["location"].values())
    assert a["location"]["located"] == len(a["sites"])
    pools = read(ROOT / "ponds.json")
    assert set(a["mapped_pools"] + a["no_polygon"]) == pools["curves"].keys()
    candidates = []
    for row in a["sites"]:
        assert row["quality"].keys() == pools["issues"].keys()
        assert row["nearest"] in a["mapped_pools"]
        assert set(row["inside"]) <= set(a["mapped_pools"])
        assert all(a["odd_endpoints"][x] == 0 for x in row["inside"])
        assert all(a["odd_endpoints"][x] > 0 for x in row["rejected_open"])
        n = sum(row["quality"].values())
        if len(row["inside"]) == 1 and n:
            candidates.append(
                [row["source"], row["site"], row["inside"][0], row["outline_m"], n]
            )
    return {
        "unresolved": a["instruments"] - len(a["sites"]),
        "polygons": len(a["mapped_pools"]),
        "candidates": candidates,
        "missing": a["no_polygon"],
        "odd": a["odd_endpoints"],
        "raw_open": [
            [r["site"], r["rejected_open"]] for r in a["sites"] if r["rejected_open"]
        ],
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    result = inspect(ROOT)
    assert result == read(ROOT / "pondsites-checks.json")
    print(result)
