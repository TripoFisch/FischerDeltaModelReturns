"""Check thermal forecast support and restore the archived full case."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from audit_networklag import validate_inputs
from audit_pointbias import sample
from weather_review import contrast, finish, groups, load, totals, validate

POINT = ("all", "week", "three", "ten", "observed")


def inspect(folder):
    raw = validate(folder, "coolcut")
    control = load(ROOT / "coolwindow.json")
    weather = load(ROOT / "shortweather.json")
    for d, r in raw["issues"].items():
        m = r["meta"]
        validate_inputs(m, d)
        for label in POINT:
            code = "channel" if label == "all" else label
            previous = weather["issues"][d]["meta"]["modes"][code]
            assert m["source"][label]["columns"] == previous["columns"]
            assert m["source"][label]["cut"] == previous["supported_s"]
        assert m["source"]["all"]["derivative"] == m["derivative"]
        for s, stats in r["scores"].items():
            for b, v in stats.items():
                if not v:
                    continue
                now = dict(zip(raw["methods"], v[1:], strict=True))
                old = dict(
                    zip(
                        control["methods"],
                        control["issues"][d]["scores"][s][b][1:],
                        strict=True,
                    )
                )
                ext = dict(
                    zip(
                        weather["methods"],
                        weather["issues"][d]["scores"][s][b][1:],
                        strict=True,
                    )
                )
                assert abs(now["all"] - old["daily0"]) < 1e-9
                for key in POINT[1:]:
                    assert now["water_" + key] == ext[key]
    g = groups(raw)
    result = totals(g)
    for group, r in g.items():
        comparisons = {}
        for band in ("all", "days_8_14", "changes"):
            row = r[band]
            differences = {
                k: sample([v["all"] - v[k] for v in row["launch"].values()])
                for k in (*POINT[1:], "hold")
            }
            comparison = contrast(row, "all", "week", "hold")
            comparisons[band] = {
                "contrasts": differences,
                "joint": comparison,
                "passes": comparison["dates"] >= 5
                and max(differences[q]["central_95"][1] for q in ("week", "hold")) < 0,
            }
        result[group]["review"] = comparisons
    return result


if __name__ == "__main__":
    finish("coolcut", inspect)
