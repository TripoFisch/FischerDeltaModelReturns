"""Check paired tideflow evidence without research archives."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collections import Counter

from compare import compare
from phase_check import phases
from records import finish, load


def inspect(folder):
    raw = load(folder / "tideflow.json")
    checks = compare(raw, ["stage_speed", "excursion_speed", "stage"])
    checks["phases"] = phases(raw)
    checks["eligibility"] = {}
    for m in raw["methods"][5:]:
        totals = Counter()
        for entry in raw["issues"].values():
            for item in entry["sites"].values():
                x = item["details"][m]
                totals[x.get("fallback", "used")] += 1
                if "fallback" not in x:
                    assert (
                        120 <= x["hours"] <= 168
                        and 1 <= x["condition"] < 1000
                        and 0 <= x["bounded"] <= 1
                    )
                else:
                    r = item["scores"]["band"]["all"]
                    assert r[raw["methods"].index(m) + 1] == r[5]
        assert sum(totals.values()) == 94
        checks["eligibility"][m] = dict(totals)
    return checks


if __name__ == "__main__":
    finish("tideflow", inspect)
