"""Use reviewed summer measurements only in historical comparisons and reporting."""

import sys
from datetime import datetime

import numpy as np

from hz_score import CONTROLS, evaluate, perturb
from hz_source import LT, YEARS, check, read, save


def train():
    check("pre")
    data = evaluate(2023)
    values = data[0]
    assert len(values) == 55 and values["base"] == 1
    first = min(values, key=lambda k: values[k])
    altered = min((k for k in values if k not in CONTROLS), key=lambda k: values[k])
    save(
        "selection",
        {"year": 2023, "losses": values, "chosen": first, "changed": altered},
    )
    print(first, values[first], altered, values[altered], flush=True)
    perturb(2023, data, altered)


def surface():
    # Solar skin at one instant is not a mixed layer or a measured outlet.
    scenes = read("surface", LT)["main"]
    aligned = read("gauges", LT)
    out = {}
    for key, scene in scenes.items():
        y = int(key[:4])
        if y not in YEARS:
            continue
        if not scene["contrast"]:
            out[key] = {"status": "unsupported contrast"}
            continue
        stamp = datetime.fromisoformat(aligned[key]["acquired"]).timestamp()
        issues = read(f"starts-{y}")
        dt = stamp - np.asarray(issues["starts"])
        subset = np.flatnonzero((dt > 0) & (dt <= 86400))
        if not len(subset):
            out[key] = {"status": "no preceding launch"}
            continue
        assert len(subset) == 1
        i = subset[0]
        estimates = {}
        for k, r in issues["checks"]["checks"]["low"].items():
            snap = r["states"][i]
            estimates[k] = (
                None
                if not snap
                else {
                    "gradient": snap["south"] - snap["north"],
                    "vertical": snap["south"] - snap["deep"],
                    "south": snap["south"],
                }
            )
        out[key] = {
            "status": "descriptive",
            "seconds": dt[i],
            "observed": scene["contrast"],
            "skin_south": scene["south"]["median"],
            "approximate_gap": aligned[key]["skin_minus_gauge"]["south"].get("proxy"),
            "modeled": estimates,
        }
    save("overpasses", out)


def transfer():
    check("chosen")
    selected = read("selection")["changed"]
    for y in YEARS[1:]:
        data = evaluate(y)
        perturb(y, data, selected)
        print("Completed", y, flush=True)
    a = {str(y): read(f"scores-{y}")["gate"] for y in YEARS[1:]}
    passed = [k for k in a["2024"] if all(r[k]["daily"] for r in a.values())]
    combined = [
        k for k in passed if all(all(r[k]["exposure"].values()) for r in a.values())
    ]
    save("transfer", {"daily": passed, "both": combined, "changed": selected})
    print("Temperature", passed, "both", combined)
    surface()


if __name__ == "__main__":
    if sys.argv[1:] == ["training"]:
        train()
    elif sys.argv[1:] == ["transfer"]:
        transfer()
    else:
        raise RuntimeError("training or transfer")
