"""Re-evaluate routine gauge trajectory comparisons against the frozen channels."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

import audit_thermfront as core
from audit_pondchannels import load


def compare(folder, study, methods, previous):
    a = load(ROOT / (previous + ".json"))
    b = load(folder / (study + ".json"))
    assert a["archive"] == b["archive"]
    assert a["issues"].keys() == b["issues"].keys()
    for d, day in a["issues"].items():
        other = b["issues"][d]
        assert day["stations"].keys() == other["stations"].keys()
        for s, item in day["stations"].items():
            paired = other["stations"][s]
            for name, val in item.items():
                if name != "bands":
                    assert paired[name] == val
                    continue
                for k, band in val.items():
                    y = paired["bands"][k]
                    if not band:
                        assert y is None
                        continue
                    assert band["n"] == y["n"]
                    for measure in ("rmse", "bias"):
                        for method, x in band[measure].items():
                            assert x == y[measure][method]
    groups = core.inspect(folder, study)
    for g, rec in groups.items():
        a = rec["results"]
        tests = {}
        for k in methods:
            test = core.verify(a, k)
            safeguards = test["criteria"]
            for name in ("all", "changes", "days_8_14"):
                v = a[name]["equal"]
                safeguards["shared_" + name] = v[k] < v["shared"]
            if g == "earlier":
                target = load(ROOT / "pondflux-levels.json")["lead"]["all"]["equal"][
                    "pair"
                ]
                safeguards["point"] = a["all"]["equal"][k] < target
            test["passes"] = all(safeguards.values())
            tests[k] = test
        rec["tests"] = tests
    return groups


def inspect(folder):
    src = load(folder / "harbortrend.json")
    details = load(ROOT / "pondchannels.json")["details"]
    for d, m in src["issues"].items():
        setup = src["inputs"][d]
        assert len(setup["digest"]) == 64
        eligible = [
            details[s]["channel"]
            for s, r in m["stations"].items()
            if details[s]["original"] and r["lag_s"] is not None
        ]
        assert sorted(eligible) == setup["eligible"]
        for s, row in m["stations"].items():
            if "bands" in row:
                assert row["routine_peers"] == sorted(
                    k for k in eligible if k != details[s]["channel"]
                )
                assert len(row["routine_peers"]) >= 3
    return compare(folder, "harbortrend", ("routine", "split", "whole"), "thermfront")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    r = inspect(ROOT)
    assert r == load(ROOT / "harbortrend-checks.json")
    print(
        "Routine channel guidance",
        {k: [s for s, t in v["tests"].items() if t["passes"]] for k, v in r.items()},
    )
