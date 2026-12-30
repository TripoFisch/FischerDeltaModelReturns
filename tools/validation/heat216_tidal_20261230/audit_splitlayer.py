"""Reproduce the splitlayer study on common clock support."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from delaycheck import assess
from records import ROOT, finish, load


def inspect(folder):
    raw = load(folder / "splitlayer.json")
    checks = assess(raw, ["physical", "slow", "local", "both"])
    old = load(ROOT / "phaseproof.json")
    for h in ("0", "4"):
        for d, q in raw["issues"].items():
            for s, item in q["sites"].items():
                assert min(item[h]["details"].values()) >= 0
                previous = old["issues"][d]["sites"][s][h]["scores"]
                for b, row in item[h]["scores"].items():
                    assert abs(row[6] - previous[b][-1]) < 1e-8
    return checks


if __name__ == "__main__":
    finish("splitlayer", inspect)
