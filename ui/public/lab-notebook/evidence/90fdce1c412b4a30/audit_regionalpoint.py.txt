"""Check paired regionalpoint evidence without research archives."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import ROOT, compare, sample, unpack
from phase_check import phases
from records import finish, load
from weather_review import contrast, groups


def inspect(folder):
    raw = load(folder / "regionalpoint.json")
    checks = compare(
        raw,
        [
            "physical",
            "regional_rolling",
            "regional_physical",
            "advection_rolling",
            "advection_physical",
            "difference_rolling",
            "difference_physical",
        ],
    )
    checks["phases"] = phases(raw)
    ref = load(ROOT / "physicalclock.json")
    for d, q in raw["issues"].items():
        for s, record in q["sites"].items():
            for b, v in ref["issues"][d]["sites"][s]["0"]["all"].items():
                assert abs(record["scores"]["band"][b][6] - v[-1]) < 1e-8
    base, _ = unpack(raw, raw["methods"][5:])
    g = groups(base)
    for group, record in g.items():
        results = {}
        for key in raw["methods"][6:]:
            previous = key.split("_")[1]
            shift = contrast(record["all"], key, previous)
            later = contrast(record["days_8_14"], key, previous)
            days = contrast(record["changes"], key, previous)
            block = sample(
                [row[key] - row[previous] for row in record["all"]["launch"].values()]
            )
            stable = (
                max(
                    shift["mean"],
                    later["mean"],
                    days["mean"],
                    shift["site_omission"],
                    shift["date_omission"],
                    block["central_95"][1],
                )
                < 0
            )
            results[key] = {
                "same_method": shift,
                "late": later["mean"],
                "changes": days["mean"],
                "resample": block,
                "passes": stable and checks[group]["tests"][key]["passes"],
            }
        checks[group]["air"] = results
    return checks


if __name__ == "__main__":
    finish("regionalpoint", inspect)
