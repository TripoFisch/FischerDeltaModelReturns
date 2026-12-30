"""Verify the full signed envelope over consistent donor and receiver errors."""

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import GROUPS
from records import ROOT, finish, load


def inspect(folder):
    raw = load(folder / "physicalbias.json")
    ref = load(ROOT / "physicalclock.json")
    assert (
        raw["archive"] == ref["archive"]
        and sorted(raw["order"]) == GROUPS["earlier"]["sites"]
    )
    assert raw["compared"] == ["rolling", "channel", "hold"]
    answer = {}
    for h, results in raw["clocks"].items():
        assert set(results) == {"earlier", "additional", "fixed"} | set(
            load(ROOT / "physicalclock-checks.json")[h]["new"]
        )
        out = answer[h] = {}
        for g, periods in results.items():
            out[g] = {}
            for b, pair in periods.items():
                expected = len(GROUPS[g]["sites"]) if g in GROUPS else 1
                assert pair["paired_sites"] == expected
                bounds = {}
                for i, k in enumerate(raw["compared"]):
                    a, bounds_high = pair["min"][i], pair["max"][i]
                    assert len(a) == len(bounds_high) == 64
                    assert all(
                        math.isfinite(v) and -45 < v <= w < 45
                        for v, w in zip(a, bounds_high, strict=True)
                    )
                    bounds[k] = [min(a), max(bounds_high)]
                out[g][b] = {
                    "differences": bounds,
                    "stable": all(v[1] < 0 for v in bounds.values()),
                }
    return answer


if __name__ == "__main__":
    finish("physicalbias", inspect)
