"""Thermal response bounds and comparison with the two sharing controls."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from audit_harbortrend import compare
from audit_pondchannels import load


def inspect(folder):
    methods = ("damped", "initial", "permanent")
    out = compare(folder, "thermdecay", methods, "harbortrend")
    meta = load(ROOT / "pondflux-levels.json")["issues"]
    proof = load(ROOT / "harbortrend.json")["inputs"]
    receipt = load(folder / "thermdecay.json")
    for d, info in receipt["inputs"].items():
        assert info["water"] == meta[d]["meta"]["water"]
        assert info["cycle"] == meta[d]["meta"]["cycle"] < meta[d]["meta"]["issue"]
        assert (
            info["eligible"] == proof[d]["eligible"]
            and info["digest"] == proof[d]["digest"]
        )
        assert info["ranges"].keys() == receipt["issues"][d]["stations"].keys()
        for value in info["ranges"].values():
            assert 0 < value["depth_m"][0] <= value["depth_m"][1]
            assert 0 <= value["q_w_m2_k"][0] <= value["q_w_m2_k"][1]
            a, b, c, f = value["remaining"]
            assert a == 1 and a >= b >= c >= f >= 0
    for v in out.values():
        for k in methods:
            test = v["tests"][k]
            for field in ("all", "changes", "days_8_14"):
                x = v["results"][field]["equal"]
                test["criteria"]["routine_" + field] = x[k] < x["routine"]
            test["passes"] = all(test["criteria"].values())
    return out


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    a = inspect(ROOT)
    assert a == load(ROOT / "thermdecay-checks.json")
    print(
        "Thermal relaxation",
        {k: [s for s, t in r["tests"].items() if t["passes"]] for k, r in a.items()},
    )
