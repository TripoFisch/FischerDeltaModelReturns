"""Distinguish lower total rates from a physical timing signal."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from audit_pointbias import assess, sample
from weather_review import finish, groups, load

CASES = ("day", "constant", "half", "reverse", "shift", "opposite", "rolling")


def inspect(folder):
    raw, res = assess(folder, "coolorder", CASES)
    ref = load(ROOT / "convective.json")
    for d, r in raw["issues"].items():
        s = r["meta"]["matching"]
        assert 0 <= s["fraction"][0] <= s["fraction"][1] <= 1 and s["error"] < 1e-11
        for name, score in r["scores"].items():
            for b, v in score.items():
                if not v:
                    continue
                now = dict(zip(raw["methods"], v[1:], strict=True))
                old = dict(
                    zip(
                        ref["methods"],
                        ref["issues"][d]["scores"][name][b][1:],
                        strict=True,
                    )
                )
                for lag in ("0", "4"):
                    assert abs(now["day" + lag] - old["day" + lag]) < 1e-9
    for group, rows in groups(raw).items():
        ordered = {}
        for lag in ("0", "4"):
            results = {
                k: sample(
                    [
                        r["day" + lag] - r[k + lag]
                        for r in rows["all"]["launch"].values()
                    ]
                )
                for k in CASES[1:]
            }
            passed = all(
                results[k]["central_95"][1] < 0 and results[k]["mean"] < 0
                for k in ("constant", "half", "reverse", "shift")
            )
            ordered[lag] = {"results": results, "passes": passed}
        res[group]["attribution"] = ordered
    return res


if __name__ == "__main__":
    finish("coolorder", inspect)
