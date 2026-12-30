"""Check paired sectiontide evidence without research archives."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from statistics import fmean

from compare import compare
from phase_check import phases
from records import finish, load


def inspect(folder):
    raw = load(folder / "sectiontide.json")
    checks = compare(raw, ["section", "local", "water_only", "loss_only"])
    checks["phases"] = phases(raw)
    allsites = {}
    for issue in raw["issues"].values():
        for s, item in issue["sites"].items():
            r = item["details"]
            assert (
                0 <= r["location"] <= 1
                and 0 <= r["mean_abs_gap"] <= r["max_gap"] + 1e-10
            )
            allsites.setdefault(s, []).append(r["mean_abs_gap"])
    checks["spatial"] = {s: fmean(v) for s, v in allsites.items()}
    return checks


if __name__ == "__main__":
    finish("sectiontide", inspect)
