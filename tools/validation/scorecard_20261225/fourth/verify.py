"""Compute every gate from the archived results. No network or model libraries required."""

import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("FDMR_RESULTS", HERE / "evidence"))
BASE = HERE.parent / "third" / "evidence"
BAY = ["flood", "autumn", "winter", "summer", "spring"]
DUTCH = [
    "oct",
    "pia",
    "autumn",
    "june",
    "late",
    "extra",
    "dry",
    "aug",
    "sep",
    "sep24",
    "jan25",
]


def read(name, folder=OUT):
    return json.loads((folder / (name + ".json")).read_bytes())


def profile(ref, new, size, keys):
    assert set(ref) == set(keys) == set(new)
    losses = []
    for k in keys:
        a, b = ref[k], new[k]
        assert a["n"] == b["n"] and abs(a["observed"] - b["observed"]) < 1.0e-7
        assert math.isfinite(b["rmse"]) and 0 <= b["rmse"] and 0 < b["n"] <= size
        if b["rmse"] > a["rmse"] or (k != "gradient" and b["rmse"] == a["rmse"]):
            losses.append(k)
    n = min(x["n"] for x in new.values())
    return {
        "n": n,
        "coverage": n / size,
        "misses": losses,
        "pass_all": not losses and n >= size * 0.9,
    }


def bay(method):
    result = {}
    for p in BAY:
        a, b = read("base_" + p), read(method + "_" + p)
        if p == "flood":
            assert [round(a["all"][k]["rmse"]) for k in ("upper", "lower")] == [
                7375,
                12838,
            ]
        if p == "autumn":
            assert [round(a["all"][k]["rmse"]) for k in ("upper", "lower")] == [
                11214,
                10701,
            ]
        assert max(b["max_remap_relative_error"]) < 1e-10
        for key, total in [("all", 1344), ("last5", 480)]:
            if key == "last5" and p != "flood":
                continue
            result[p if key == "all" else "late_flood"] = profile(
                a[key], b[key], total, ("upper", "lower", "gradient")
            )
    return result


def maas(method):
    old = read("maas_faces", BASE)["faces"]
    ref = {**read("maas_control"), **read("held_control")}
    cur = {**read("maas_" + method), **read("held_" + method)}
    result = {}
    for p in DUTCH:
        a, b = ref[p], cur[p]
        if "scores" not in a or "scores" not in b:
            assert "unavailable" in a or "unavailable" in b
            result[p] = {"pass_all": False, "unavailable": True}
            continue
        assert a["start"] == b["start"] and a["end"] == b["end"]
        if p in ("oct", "pia", "autumn"):
            for k, d in [("upper", 250), ("middle", 500), ("lower", 700)]:
                x = old[p]["scores"]["rotterdam.lekhaven_-" + str(d)]
                assert (
                    x["n"] == a["scores"][k]["n"]
                    and abs(x["rmse"] - a["scores"][k]["rmse"]) < 1e-5
                )
        assert max(a["relative_error"] + b["relative_error"]) < 1e-9
        r = result[p] = profile(
            a["scores"], b["scores"], 1152, ("upper", "middle", "lower", "gradient")
        )
        r["side_fallback_slots"] = b["side_missing"]
        r["inlet_interpolated_slots"] = max(b["missing"])
    return result


def storm():
    a = read("surge")
    kb, sa = "01407081", "01406710"
    assert a["sandy_original_300"][sa]["wind"]["lag_min"][1] == 30
    out = {}
    for name, test in a.items():
        assert all(err[0] < 1e-6 for err in test["clock_error"])
        if sa in test:
            full = test[sa]
            assert full["wind"]["n"] == a["sandy_original_300"][sa]["plain"]["n"]
            r = full["wind"]
            rise, peak, fall = r["lag_min"]
            valid = (
                abs(peak) <= 15
                and abs(r["delta_m"]) <= 0.1
                and max(abs(rise), abs(fall)) <= 30
                and r["rmse"] < a["sandy_original_300"][sa]["plain"]["rmse"]
            )
            assert test[kb]["observed"] is None
            x = test[kb]["peak_only"]
            kb_good = abs(x["difference_m"]) <= 0.1 and abs(x["lag_minutes"]) <= 15
            out[name] = {
                "amboy": valid,
                "keansburg_peak": kb_good,
                "keansburg_curve": False,
                "pass_all": valid and kb_good,
            }
        else:
            out[name] = {"pass_all": test[kb]["passes"]}
    return out


def main():
    results = {
        "sandy": storm(),
        "benicia": {
            m: bay(m)
            for m in [
                "profile",
                "remap",
                "mixed",
                "overturn",
                "channel",
                "critical",
                "strain",
                "consistent",
                "bed",
            ]
        },
        "rotterdam": {m: maas(m) for m in ["junction", "dispersion"]},
    }
    for name, methods in results.items():
        for m, x in methods.items():
            if name == "sandy":
                print(name, m, x["pass_all"])
                continue
            rejected = {
                k: v.get("misses") or "coverage"
                for k, v in x.items()
                if not v["pass_all"]
            }
            print(name, m, "misses", rejected)
    if "--save" in sys.argv:
        (OUT / "gates.json").write_text(
            json.dumps(results, indent=2) + "\n", encoding="utf8"
        )
    else:
        assert results == read("gates")


if __name__ == "__main__":
    main()
