"""Reproduce the activeheat study on common clock support."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from statistics import median

from delaycheck import assess
from records import finish, load


def inspect(folder):
    raw = load(folder / "activeheat.json")
    checks = assess(raw, ["sensitive", "shallow", "dim"])
    for h in ("0", "4"):
        responses = [
            row[h]["details"]["gain"]
            for q in raw["issues"].values()
            for row in q["sites"].values()
            if not row[h]["details"].get("fallback")
        ]
        assert min(responses) >= 0
        checks[h]["fit"] = {
            "min": min(responses),
            "median": median(responses),
            "max": max(responses),
            "used": len(responses),
            "shallow": sum(x > 1 for x in responses),
        }
    return checks


if __name__ == "__main__":
    finish("activeheat", inspect)
