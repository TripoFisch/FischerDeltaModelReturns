"""Check historical-only fits, paired support and identity to both earlier controls."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from audit_networklag import validate_inputs
from weather_review import campaign, finish, load


def inspect(folder):
    controls = {
        k + str(h): (("hold", "damped") if not h else ("hold4", "local4"))
        for h in (0, 4)
        for k in ("combined", "diurnal", "lunar", "solar")
    }
    raw, out = campaign(folder, "dailyrange", tuple(controls), controls)
    prior = {
        "fresh": load(ROOT / "heatimpulse.json"),
        "late": load(ROOT / "gapbridge.json"),
    }
    for group in ("additional", "earlier"):
        for name, test in out[group]["tests"].items():
            values = out[group]["all"]["mean"]
            test["criteria"]["fast"] = values[name] < values["unchanged" + name[-1]]
            test["passes"] = all(test["criteria"].values())
    evidence = {}
    for d, z in raw["issues"].items():
        validate_inputs(z["meta"], d)
        evidence[d] = {}
        for h, tag, key in ((0, "fresh", "tendency"), (4, "late", "impulse4")):
            log = z["meta"][tag]
            assert log["cutoff"] == z["meta"]["issue"] - 3600 * h
            fit_count = 0
            fallback_count = 0
            for site, r in z["scores"].items():
                t = log["targets"][site]
                assert log["cutoff"] - 14400 <= t["last"] <= log["cutoff"]
                if "hours" in t:
                    assert 120 <= t["hours"] <= 168 - h
                    assert 1 <= t["condition"] < 1000
                    fit_count += 1
                fallback_count += int(bool(t["fallback"]))
                for b, a in r.items():
                    if not a:
                        continue
                    vals = dict(zip(raw["methods"], a[1:], strict=True))
                    old = prior[tag]
                    other = dict(
                        zip(
                            old["methods"],
                            old["issues"][d]["scores"][site][b][1:],
                            strict=True,
                        )
                    )
                    assert abs(vals["unchanged" + str(h)] - other[key]) < 1e-8
            evidence[d][tag] = {
                "fitted": fit_count,
                "any_fallback": fallback_count,
                "pairs": len(z["scores"]),
            }
    out["evidence"] = evidence
    return out


if __name__ == "__main__":
    finish("dailyrange", inspect)
