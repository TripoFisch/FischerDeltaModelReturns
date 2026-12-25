"""Recompute paired changes to the original and promoted historical baselines."""

import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("FDMR_RESULTS", HERE / "evidence"))
OLD = HERE.parent / "fifth" / "evidence"
ORIG = HERE.parent / "fourth" / "evidence"
BAY = ("flood", "autumn", "spring", "summer", "winter", "oct24", "feb25")
NL = ("aug25", "extra", "sep24", "late", "oct", "jan25", "jan24", "pia", "autumn")
NEW = {"bay": ("mar23", "oct25"), "nl": ("oct24nl", "sep25")}


def read(name, path=OUT):
    return json.loads((path / (name + ".json")).read_bytes())


def controls(region, p):
    if p in NEW[region]:
        return tuple(
            read(f"{region}_{m}_{p}")
            for m in ("base", "local" if region == "nl" else "column")
        )
    if p in ("aug25", "jan24", "oct24", "feb25"):
        return tuple(
            read(f"blind_{p}_{m}", OLD)
            for m in ("base", "local" if region == "nl" else "column")
        )
    if region == "nl":
        return read(
            "held_control" if p in ("sep24", "jan25") else "maas_control", ORIG
        )[p], read("nl_local", OLD)[p]
    return read("base_" + p, ORIG), read("bay_column_" + p, OLD)


def assess(region, method, blind=False):
    result = {}
    failures = []
    pooled = {}
    main = "scores" if region == "nl" else "all"
    target = "gradient" if region == "nl" else "lower"
    periods = NL if region == "nl" else BAY
    for p in periods + (NEW[region] if blind else ()):
        ref, old = controls(region, p)
        new = read(f"{region}_{method}_{p}")
        if region == "nl":
            assert max(new["relative_error"]) < 1e-9
            assert all(ref[k] == old[k] == new[k] for k in ("start", "end"))
            assert max(new["missing"]) <= 0.1 * 1441
        else:
            diag = new["diagnostics"]
            assert diag["exchanges"] == 8640
            assert (
                max(
                    *new["max_remap_relative_error"],
                    diag["mixing_error"],
                    diag["max_salt_error"],
                )
                < 1e-10
            )
        for group in [main, "last5"] if p == "flood" else [main]:
            row = {}
            key = p if group == main else "last5"
            size = 1152 if region == "nl" else 480 if group == "last5" else 1344
            assert set(new[group]) == set(old[group]) == set(ref[group])
            for name, x in new[group].items():
                original = ref[group][name]
                incumbent = old[group][name]
                n = x["n"]
                assert all(
                    a["n"] == n and abs(a["observed"] - x["observed"]) < 1e-6
                    for a in (original, incumbent)
                )
                assert size >= n >= 0.90 * size
                errors = [r["rmse"] for r in (original, incumbent, x)]
                assert all(0 <= y and math.isfinite(y) for y in errors)
                row[name] = {
                    "n": n,
                    "rmse": errors,
                    "bias": [incumbent["bias"], x["bias"]],
                }
                if errors[2] > errors[0] or (
                    name != "gradient" and errors[2] == errors[0]
                ):
                    failures.append(key + " " + name + " vs original")
                if (
                    name == target
                    and (key in NEW[region] or key in ("last5", "aug25"))
                    and errors[2] >= errors[1]
                ):
                    failures.append(key + " " + name + " vs preferred")
                if group == main:
                    pooled.setdefault(name, []).append(row[name])
            result[key] = row
    totals = {}
    for name, rows in pooled.items():
        n = sum(r["n"] for r in rows)
        rms = [
            math.sqrt(sum(r["n"] * r["rmse"][i] ** 2 for r in rows) / n)
            for i in range(3)
        ]
        bias = [sum(abs(r["bias"][i]) for r in rows) / len(rows) for i in range(2)]
        totals[name] = {"rmse": rms, "mean_abs_bias": bias, "n": n}
        if rms[2] > rms[1] or (
            region == "nl" and name == "gradient" and rms[2] == rms[1]
        ):
            failures.append("pooled " + name)
        if region == "nl" and name == "gradient" and bias[1] >= bias[0]:
            failures.append("mean absolute gradient bias")
    day = None
    if region == "bay":
        daily = read("daily_column", OLD)["channels"]["lower"]["mean"]
        d = read(f"bay_{method}_flood")["last_day"]["lower"]
        assert d["n"] == 96 and abs(d["observed"] - daily[0][-1]) < 1.0e-6
        day = [daily[0][-1], daily[1][-1], d["modeled"]]
        if abs(d["bias"]) >= abs(day[1] - day[0]):
            failures.append("final day bias")
    return {
        "method": method,
        "holdouts": blind,
        "pooled": totals,
        "last_day": day,
        "misses": failures,
        "rows": result,
        "eligible": not failures and blind,
    }


if __name__ == "__main__":
    r = assess(sys.argv[1], sys.argv[2], "--blind" in sys.argv)
    print(
        r["misses"],
        [(k, [round(z, 2) for z in v["rmse"]]) for k, v in r["pooled"].items()],
        r["last_day"],
    )
