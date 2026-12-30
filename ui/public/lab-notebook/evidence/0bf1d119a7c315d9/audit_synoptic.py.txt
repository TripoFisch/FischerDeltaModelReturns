"""Check heat closure, causal prefixes and second-week comparisons."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from weather_review import contrast, finish, groups, load, totals, validate

CASES = ("means", "patterns", "flat")
CONTROLS = ("channel", "week", "observed", "hold")


def inspect(folder):
    raw = validate(folder, "synoptic")
    old = load(ROOT / "shortweather.json")
    error = 0
    for day, row in raw["issues"].items():
        prior = old["issues"][day]
        source = prior["meta"]["modes"]["channel"]
        modes = row["meta"]["modes"]
        for k in CONTROLS[:-1]:
            assert modes[k] == prior["meta"]["modes"][k]
        for k in CASES:
            r = modes[k]
            assert all(
                r[q] == source[q]
                for q in (
                    "water",
                    "cycle",
                    "issue",
                    "hash_previous",
                    "driver",
                    "projected_steps",
                )
            )
            assert r["supported_s"] == 7 * 86400
            assert 0 <= r["relative_error"] < 1e-7
            assert all(len(r[q]) == 64 for q in ("thermal", "columns"))
            error = max(error, r["relative_error"])
        for s, stats in row["scores"].items():
            for b, points in stats.items():
                if not points:
                    continue
                values = dict(zip(raw["methods"], points[1:], strict=True))
                earlier = dict(
                    zip(old["methods"], prior["scores"][s][b][1:], strict=True)
                )
                assert all(values[q] == earlier[q] for q in CONTROLS)
                if b in ("hour_one", "day_one", "days_2_7"):
                    assert all(values[q] == values["channel"] for q in CASES)
    g = groups(raw)
    out = totals(g)
    for gr, group in g.items():
        log = {}
        for k in CASES:
            week = contrast(group["days_8_14"], k, *CONTROLS)
            change = contrast(group["changes"], k, *CONTROLS)
            log[k] = {
                "week": week,
                "changes": change,
                "passes": (
                    week["mean"] < 0
                    and week["dates"] >= 5
                    and week["stations"] * 2 > len(group["days_8_14"]["site"])
                    and max(week["date_omission"], week["site_omission"]) < 0
                    and change["mean"] <= 0
                ),
            }
        out[gr]["tests"] = log
    out["closure"] = error
    return out


if __name__ == "__main__":
    finish("synoptic", inspect)
