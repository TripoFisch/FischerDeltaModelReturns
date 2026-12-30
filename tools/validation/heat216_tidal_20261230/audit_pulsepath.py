"""Check paired pulsepath evidence without research archives."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import compare
from records import finish, load


def inspect(folder):
    raw = load(folder / "pulsepath.json")
    checks = compare(raw, ["entry", "arrival", "twice"])
    for entry in raw["issues"].values():
        for site in entry["sites"].values():
            assert 0 < site["details"]["lowest_damping"] <= 1
            assert site["details"]["max_increment"] >= 0
    return checks


if __name__ == "__main__":
    finish("pulsepath", inspect)
