"""Compute exact conditional bias limits with a shared donor sign assignment."""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from weather_review import GROUPS, finish, load


def inspect(folder):
    raw = load(folder / "cooloffset.json")
    frozen = load(ROOT / "coolwindow.json")
    assert raw["archive"] == frozen["archive"]
    assert set(raw["sign_order"]) == set(GROUPS["earlier"]["sites"])
    assert raw["controls"].keys() == frozen["issues"].keys()
    names = raw["comparisons"]
    assert names == ["previous", "channel", "hold"] and raw["cases"] == 64
    for day, rows in raw["controls"].items():
        assert rows.keys() == frozen["issues"][day]["scores"].keys()
        for s, meta in rows.items():
            for band, values in meta.items():
                prior = frozen["issues"][day]["scores"][s][band]
                x = dict(zip(frozen["methods"], prior[1:], strict=True))
                assert all(
                    abs(x[k] - v) < 1e-5
                    for k, v in zip(["daily0", *names], values, strict=True)
                )
    result = {}
    for group in ("earlier", "additional"):
        rows = [raw["site_differences"][s] for s in GROUPS[group]["sites"]]
        limits = {}
        for band in ("all", "days_8_14"):
            for row in rows:
                assert len(row[band]) == (1 if group == "earlier" else 2)
                assert all(len(col) == 64 for col in row[band])
            estimates = {}
            for i, term in enumerate(names):

                def bound(combo, pick, column=i, band=band, rows=rows):
                    return math.fsum(
                        pick(seq[combo][column] for seq in item[band]) for item in rows
                    )

                lo = min(bound(z, min) for z in range(64))
                hi = max(bound(z, max) for z in range(64))
                assert math.isfinite(lo) and math.isfinite(hi) and lo <= hi
                estimates[term] = {"minimum": lo, "maximum": hi, "protected": hi < 0}
            limits[band] = estimates
        result[group] = limits
    return result


if __name__ == "__main__":
    finish("cooloffset", inspect)
