"""Reproduce the timeanchor study on common clock support."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from delaycheck import assess
from records import finish, load


def inspect(folder):
    raw = load(folder / "timeanchor.json")
    checks = assess(raw, ["linear", "median", "resistant"])
    for h in ("0", "4"):
        info = [
            r[h]["details"] for q in raw["issues"].values() for r in q["sites"].values()
        ]
        assert len(info) == 94
        checks[h]["fit"] = {
            "daily": sum(x["day"] >= 18 for x in info),
            "tide": sum(x["tide"] >= 9 for x in info),
        }
    return checks


if __name__ == "__main__":
    finish("timeanchor", inspect)
