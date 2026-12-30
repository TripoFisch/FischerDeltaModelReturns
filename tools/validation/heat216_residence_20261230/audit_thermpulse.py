"""Compare daily changes and levels on identical support across the point trials."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from audit_harbortrend import compare
from audit_pondchannels import load


def inspect(folder):
    methods = ("progress", "daily_mix", "full_decay")
    a = compare(folder, "thermpulse", methods, "thermdecay")
    assert (
        load(folder / "thermpulse.json")["inputs"]
        == load(ROOT / "thermdecay.json")["inputs"]
    )
    for group in a.values():
        for method in methods:
            test = group["tests"][method]
            for k in ("all", "changes", "days_8_14"):
                v = group["results"][k]["equal"]
                test["criteria"]["previous_" + k] = v[method] < min(
                    v["routine"], v["damped"]
                )
            test["passes"] = all(test["criteria"].values())
    return a


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    a = inspect(ROOT)
    assert a == load(ROOT / "thermpulse-checks.json")
    print(
        "Thermal pulses",
        {k: [s for s, t in r["tests"].items() if t["passes"]] for k, r in a.items()},
    )
