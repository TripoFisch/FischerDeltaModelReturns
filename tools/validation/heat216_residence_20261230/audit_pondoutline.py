"""Recompute the map support checks from bounded edge and sample counts."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def inspect(folder):
    report = json.loads((folder / "pondoutline.json").read_bytes())
    path = (
        ROOT.parents[2]
        / "docs/lab-notebook/snapshots/heat216-pondoutline-20261230/regions/sf-bay-delta/pool_water.json"
    )
    assert report["map"] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert (
        report["support"]
        == hashlib.sha256((ROOT / "pondsites.json").read_bytes()).hexdigest()
    )
    reference = json.loads(path.read_bytes())["pools"]
    assert report["pools"].keys() == reference.keys()
    tested = {}
    for name, v in report["pools"].items():
        orig = reference[name]
        assert len(orig["points"]) == v["points"]
        assert len({y for b in orig["outline"] for x, y in b}) == v["probes"] + 1
        assert v["variants"]["raw"]["lines"] == len(orig["outline"])
        methods = {}
        for key, r in v["variants"].items():
            assert 0 <= r["covered"] <= v["points"] and 0 <= r["outside"] <= v["probes"]
            assert r["odd"] % 2 == 0
            if key != "raw":
                assert r["odd"] == r["unclosed"] == 0
            coverage = r["covered"] / v["points"]
            methods[key] = {
                "coverage": coverage,
                "passes": coverage >= 0.99 and r["odd"] == 0 and r["outside"] == 0,
            }
        tested[name] = methods
    return tested


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    checked = inspect(ROOT)
    assert checked == json.loads((ROOT / "pondoutline-checks.json").read_bytes())
    print("raw", {s: r["raw"]["passes"] for s, r in checked.items()})
