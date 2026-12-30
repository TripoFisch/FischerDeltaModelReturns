"""Worst signed temperature offsets under the same bounded-error interval."""

import hashlib
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PRIOR = ROOT / "slip-levels.json"


def score(rows, old, control):
    totals = Counter(r["day"] for r in rows)
    per_site = defaultdict(float)
    gain = 0.0
    slope = {"gauge": 0.0, "launch": 0.0, "tide": 0.0, "independent": 0.0}
    for row in rows:
        day, site, candidate = row["day"], row["station"], row["method"]
        weight = 1.0 / (len(totals) * totals[day])
        metrics = old["issues"][day]["metrics"]["all"][site]
        x, y = metrics[control], metrics[candidate]
        gain += weight * (x["rmse"] ** 2 - y["rmse"] ** 2)
        z = row["alternatives"][control]
        assert math.isclose(z["mean"], 2.0 * (x["bias"] - y["bias"]), abs_tol=1.0e-10)
        assert abs(z["mean"]) <= z["tide"] + 1e-10 <= z["independent"] + 2e-10
        per_site[site] += weight * z["mean"]
        slope["launch"] += weight * abs(z["mean"])
        for k in ("tide", "independent"):
            slope[k] += weight * z[k]
    slope["gauge"] = sum(abs(a) for a in per_site.values())
    assert slope["gauge"] <= slope["launch"] + 1e-10
    return {
        "gain": gain,
        "leverage": slope,
        "tie_C": {k: max(gain, 0.0) / v if v > 0.0 else None for k, v in slope.items()},
        "worst_0.05": {k: gain - v * 0.05 for k, v in slope.items()},
        "worst_0.10": {k: gain - v * 0.10 for k, v in slope.items()},
    }


def inspect(folder):
    raw = json.loads((folder / "windbias.json").read_bytes())
    old = json.loads(PRIOR.read_bytes())
    assert raw["archive"] == json.loads((ROOT / "density.json").read_bytes())["archive"]
    assert raw["previous"] == hashlib.sha256(PRIOR.read_bytes()).hexdigest()
    out = {}
    for name, controls in [
        ("slip", ("pair", "normal", "backwards", "hold")),
        ("slip_solver", ("base", "normal_solver", "backwards_solver", "hold")),
    ]:
        rows = [r for r in raw["rows"] if r["method"] == name]
        expected = {
            (d, s): metrics["base"]["n"]
            for d, v in old["issues"].items()
            for s, metrics in v["metrics"]["all"].items()
        }
        assert len(rows) == len(expected) == 39 and sum(expected.values()) == 50345
        assert {(r["day"], r["station"]): r["n"] for r in rows} == expected
        checks = {}
        for other in controls:
            all_scores = {"all": score(rows, old, other)}
            for key in ("day", "station"):
                for omitted in sorted({r[key] for r in rows}):
                    keep = [r for r in rows if r[key] != omitted]
                    all_scores["omit_" + omitted] = score(keep, old, other)
            assert len(all_scores) == 14
            tests = {
                k: v["worst_0.10"]["gauge"] > 0.0 and v["worst_0.05"]["tide"] > 0.0
                for k, v in all_scores.items()
            }
            checks[other] = {
                "sensitivity": all_scores,
                "passes": all(tests.values()),
                "tests": tests,
            }
        out[name] = checks
    return out


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    checks = inspect(ROOT)
    assert checks == json.loads((ROOT / "windbias-checks.json").read_bytes())
    for k, v in checks.items():
        print(k, {q: x["passes"] for q, x in v.items()})
