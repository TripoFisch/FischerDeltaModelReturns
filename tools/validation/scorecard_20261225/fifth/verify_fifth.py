"""Audit the promotion decisions offline, independently of the native solver."""

import json
import math
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("FDMR_RESULTS", HERE / "evidence"))
OLD = HERE.parent / "fourth" / "evidence"
NL = ("late", "oct", "pia", "sep24", "jan25", "extra", "autumn")
BAY = ("flood", "autumn", "spring", "summer", "winter")
NEW_NL = ("jan24", "aug25")
NEW_BAY = ("oct24", "feb25")
KB, SA = "01407081", "01406710"


def read(name, path=OUT):
    return json.loads((path / (name + ".json")).read_bytes())


def profile(ref, previous, new, size, keys):
    assert set(ref) == set(previous) == set(new) == set(keys)
    losses = []
    tradeoffs = []
    metrics = {}
    for key in keys:
        a, b, c = [row[key] for row in (ref, previous, new)]
        assert a["n"] == b["n"] == c["n"] and 0 < a["n"] <= size
        assert all(
            math.isclose(v["observed"], a["observed"], abs_tol=1e-7) for v in (b, c)
        )
        errors = [r["rmse"] for r in (a, b, c)]
        assert all(math.isfinite(x) and x >= 0 for x in errors)
        if errors[2] > errors[0] or (key != "gradient" and errors[2] == errors[0]):
            losses.append(key)
        if errors[2] > errors[1]:
            tradeoffs.append(key)
        metrics[key] = {"n": a["n"], "rmse": errors}
    n = min(x["n"] for x in metrics.values())
    return {
        "metrics": metrics,
        "n": n,
        "coverage": n / size,
        "misses": losses,
        "worse_than_trial": tradeoffs,
        "pass_all": not losses and n >= 0.90 * size,
    }


def station_check(site, p, ref, result):
    clock = read("profiles")[site][p]
    for key in result["metrics"]:
        baseline = ref[key]
        obs = clock["stations"][key]
        assert baseline["n"] == obs["n"] and math.isclose(
            baseline["observed"], obs["observed"], abs_tol=1e-7
        )
    assert clock["slots"] == (
        1152 if site == "rotterdam" else 480 if p == "late_flood" else 1344
    )
    result.update(n=clock["complete"], coverage=clock["complete"] / clock["slots"])
    result["pass_all"] = result["pass_all"] and result["coverage"] >= 0.9


def decision(rows, method):
    eligible = all(v["pass_all"] for v in rows.values())
    total = sum(len(v["metrics"]) for v in rows.values())
    return {
        "periods": rows,
        "comparisons": total,
        "improved": sum(
            x["rmse"][2] < x["rmse"][0]
            for row in rows.values()
            for x in row["metrics"].values()
        ),
        "better_than_trial": sum(
            x["rmse"][2] < x["rmse"][1]
            for row in rows.values()
            for x in row["metrics"].values()
        ),
        "historical_default": method if eligible else "base",
    }


def dutch():
    def previous(method):
        return {**read("maas_" + method, OLD), **read("held_" + method, OLD)}

    old = previous("control")
    trial = previous("dispersion")
    new = read("nl_local")
    assert set(new) == set(NL)
    assert read("nl_prior")["jan25"]["scores"] == trial["jan25"]["scores"]
    rows = {}
    for p in NL + NEW_NL:
        a, b, c = (
            (old[p], trial[p], new[p])
            if p in NL
            else (read("blind_" + p + "_" + m) for m in ("base", "dispersion", "local"))
        )
        for k in ("start", "end"):
            assert a[k] == b[k] == c[k]
        assert (
            max(a["relative_error"] + b["relative_error"] + c["relative_error"]) < 1e-9
        )
        assert max(c["missing"]) <= 0.1 * 1441
        assert math.isclose(c["side_area"], 10696359, abs_tol=1e-5)
        rows[p] = profile(
            a["scores"],
            b["scores"],
            c["scores"],
            1152,
            ("upper", "middle", "lower", "gradient"),
        )
        station_check("rotterdam", p, a["scores"], rows[p])
        clock = read("profiles")["rotterdam"][p]
        assert clock["first"] == c["start"] and clock["last"] == c["end"]
    excluded = {p: old[p]["unavailable"] for p in ("dry", "aug", "sep")}
    n = min(x["n"] for x in old["june"]["scores"].values())
    assert n < 0.9 * 1152
    excluded["june"] = f"{n}/1152"
    return dict(**decision(rows, "local"), excluded=excluded)


def bay():
    rows = {}
    for p in BAY + NEW_BAY:
        a, b, c = (
            (read("base_" + p, OLD), read("mixed_" + p, OLD), read("bay_column_" + p))
            if p in BAY
            else (read("blind_" + p + "_" + m) for m in ("base", "mixed", "column"))
        )
        diag = c["diagnostics"]
        assert diag["exchanges"] == 8640
        assert (
            max(
                diag["max_salt_error"],
                diag["mixing_error"],
                *c["max_remap_relative_error"],
            )
            < 1e-10
        )
        for key, size in [("all", 1344), ("last5", 480)]:
            if key == "last5" and p != "flood":
                continue
            rows[p if key == "all" else "late_flood"] = profile(
                a[key], b[key], c[key], size, ("upper", "lower", "gradient")
            )
            name = p if key == "all" else "late_flood"
            station_check("benicia", name, a[key], rows[name])
    return decision(rows, "column")


def coast():
    rows = {}
    cases = [
        (k, "wave" if k == "sandy" else "observed", 8, mode)
        for k in ("sandy", "dec", "jan")
        for mode in ("wind", "fixed", "subtidal", "flood")
    ]
    cases.extend([("sandy", "original", 8, "wind"), ("sandy", "wave", 5, "wind")])
    for k, m, r, w in cases:
        name = f"{k}_{m}_{r}_{w}"
        test = read("coast_" + name)
        checks = test["checks"]
        for diag in [checks] + ([checks["calm"]] if w == "subtidal" else []):
            assert (
                diag["closure"] < 1e-9 and diag["lost"] == 0 and diag["peakCourant"] < 1
            )
            if w in ("subtidal", "flood"):
                assert not any(diag["shallow"][:2])
        for s in (KB, SA) if k == "sandy" else (KB,):
            ref = test[s]["previous"]["plain"]
            results = rows[name + "_" + s] = {}
            for solution, vals in test[s].items():
                v = vals["wind"]
                assert (
                    ref == vals["plain"]
                    and ref["n"] == v["n"]
                    and ref["observed"] == v["observed"]
                )
                assert math.isfinite(v["rmse"])
                if k == "sandy" and s == KB:
                    assert (
                        v["peak"] is None
                        and vals["observed"] is None
                        and not vals["passes"]
                    )
                    peak = vals["peak_only"]
                    assert (
                        abs(peak["model_peak_m"] - 4.20624 - peak["difference_m"])
                        < 1.0e-8
                    )
                    results[solution] = {
                        "passes": False,
                        "peak_only": peak,
                        "rmse": v["rmse"],
                    }
                else:
                    rise, peak, fall = v["lag_min"]
                    ok = (
                        abs(v["delta_m"]) <= 0.1
                        and abs(peak) <= 15
                        and max(abs(rise), abs(fall)) <= 30
                        and v["rmse"] < ref["rmse"]
                    )
                    assert vals["passes"] == ok
                    results[solution] = {
                        "passes": ok,
                        "delta": v["delta_m"],
                        "lag": v["lag_min"],
                        "rmse": v["rmse"],
                    }
    return {
        "historical_default": "unchanged",
        "reason": "Keansburg has no continuous coverage at the 2012 crest.",
        "cases": rows,
    }


def audit():
    return {
        "rmse_order": ["original", "fourth_trial", "fifth_finalist"],
        "rotterdam": dutch(),
        "benicia": bay(),
        "sandy": coast(),
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Checks require assertions")
    res = audit()
    if "--save" in sys.argv:
        (OUT / "decisions.json").write_text(
            json.dumps(res, indent=2, allow_nan=False) + "\n", encoding="utf8"
        )
    else:
        assert res == read("decisions")
    for key in ("rotterdam", "benicia", "sandy"):
        item = res[key]
        print(
            key,
            item["historical_default"],
            item.get("improved"),
            item.get("comparisons"),
            item.get("better_than_trial"),
        )
