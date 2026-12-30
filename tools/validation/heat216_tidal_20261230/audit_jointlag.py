"""Check paired jointlag evidence without research archives."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import compare
from phase_check import phases
from records import finish, load


def inspect(folder):
    raw = load(folder / "jointlag.json")
    checks = compare(raw, ["joint", "volume", "excursion", "independent"])
    checks["phases"] = phases(raw)
    checks["used"] = {}
    for m in raw["methods"][5:8]:
        cases = [
            site["details"][m]
            for issue in raw["issues"].values()
            for site in issue["sites"].values()
        ]
        assert len(cases) == 94
        checks["used"][m] = sum("fallback" not in entry for entry in cases)
        for entry in cases:
            if "fallback" not in entry:
                assert (
                    entry["solar"] >= 0
                    and entry["hours"] >= 120
                    and entry["condition"] < 1000
                )
    return checks


if __name__ == "__main__":
    finish("jointlag", inspect)
