"""Validate all matched thermal counterfactuals and weather horizon controls."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from weather_review import contrast, finish, groups, load, totals, validate


def inspect(folder):
    raw = validate(folder, "shortweather")
    sky = load(ROOT / "skyspan.json")["issues"]
    closure = 0.0
    counts = {}
    for d, z in raw["issues"].items():
        ref = sky[d]
        limit = ref["last_s"]
        h = list(range(ref["first_s"], limit + 1, 10800))
        assert z["meta"]["modes"].keys() == {
            "channel",
            "week",
            "three",
            "ten",
            "observed",
        }
        support = {}
        for key, v in z["meta"]["modes"].items():
            assert all(v[q] == ref[q] for q in ("issue", "cycle", "water", "driver"))
            cap = {"channel": 14, "week": 7, "three": 3, "ten": 10, "observed": 0}[key]
            assert v["supported_s"] == max([i for i in h if i <= 86400 * cap] or [0])
            assert v["projected_steps"] == ref["water_s"] // 900
            assert 0 <= v["relative_error"] < 1e-7
            closure = max(closure, v["relative_error"])
            support[key] = v["supported_s"] / 3600
            assert (
                len(v["thermal"]) == len(v["columns"]) == len(v["hash_previous"]) == 64
            )
        counts[d] = support
        for stats in z["scores"].values():
            a = dict(zip(raw["methods"], stats["day_one"][1:], strict=True))
            assert all(a[n] == a["channel"] for n in ("week", "three", "ten"))
    values = groups(raw)
    out = totals(values)
    for g in ("additional", "fixed", "earlier"):
        experiments = {}
        for comparison in ("week", "three", "ten", "observed"):
            row = contrast(values[g]["days_8_14"], "channel", "hold", comparison)
            row["passes"] = (
                row["mean"] < 0
                and row["dates"] >= 5
                and row["stations"] * 2 > len(values[g]["days_8_14"]["site"])
                and row["date_omission"] < 0
                and row["site_omission"] < 0
            )
            experiments[comparison] = row
        out[g]["tests"] = experiments
    out.update(closure=closure, coverage=counts)
    return out


if __name__ == "__main__":
    finish("shortweather", inspect)
