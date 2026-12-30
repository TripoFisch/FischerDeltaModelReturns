"""Check independent clocks, matched eligibility and launch-block uncertainty."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "heat216_residence_20261230"))

from audit_networklag import validate_inputs
from thermblocks import contrast as sample
from weather_review import contrast, decide, finish, groups, load, totals, validate


def inspect(folder):
    raw = validate(folder, "clockgrid")
    previous = load(ROOT / "dailyrange.json")
    failures = {}
    for d, z in raw["issues"].items():
        m = z["meta"]
        validate_inputs(m, d)
        failures[d] = 0
        for s, row in z["scores"].items():
            log = m["targets"][s]
            failures[d] += len(log["fallback"])
            for h, t in enumerate(log["times"]):
                assert m["issue"] - 3600 * h - 14400 <= t <= m["issue"] - 3600 * h
            for b, v in row.items():
                if not v:
                    continue
                old = dict(
                    zip(
                        previous["methods"],
                        previous["issues"][d]["scores"][s][b][1:],
                        strict=True,
                    )
                )
                now = dict(zip(raw["methods"], v[1:], strict=True))
                assert abs(now["h00"] - old["combined0"]) < 1e-9
                assert abs(now["h44"] - old["combined4"]) < 1e-9
                assert now["hold4"] == old["hold4"]
    g = groups(raw)
    out = totals(g)
    for gr, group in g.items():
        full = group["all"]
        tests = {}
        resampling = {}
        omissions = {}
        for name in raw["methods"]:
            if not name.startswith("h") or name.startswith("hold"):
                continue
            holding = "hold" + (name[2] if name[2] != "0" else "")
            if "x" in name:
                omissions[name] = contrast(full, name, "channel", "hold", holding)
            else:
                tests[name] = decide(g, gr, name, holding, "damped")
                tests[name]["fresh_baseline"] = contrast(full, name, "channel", "hold")
            if name in ("h00", "h44"):
                any_keys = sorted({"channel", "hold", holding, "damped"})
                resampling[name] = {
                    k: sample([r[name] - r[k] for r in full["launch"].values()])
                    for k in any_keys
                }
        eligible = all(tests[f"h{h}{h}"]["passes"] for h in range(5))
        out[gr]["review"] = {
            "clocks": tests,
            "omissions": omissions,
            "resampling": resampling,
            "passes": eligible
            and all(r["mean"] < 0 for r in omissions.values())
            and all(
                values["central_95"][1] < 0
                for x in resampling.values()
                for values in x.values()
            ),
        }
    out["fallbacks"] = failures
    return out


if __name__ == "__main__":
    finish("clockgrid", inspect)
