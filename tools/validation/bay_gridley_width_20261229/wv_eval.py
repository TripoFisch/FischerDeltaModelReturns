"""Sensitivity scenarios. A shoreline can move for reasons other than stage."""

import numpy as np
from gl_source import read as older

from wv_cal import convert, profiles
from wv_common import GL, HERE, check, digest, put, read

STAGE = older("stage", GL)["fixed"]["2026"]["release_models"]["branch3"]["stage_offset"]


def stats(z):
    a = np.array(z)
    return (
        {
            "n": len(z),
            "mean": a.mean(),
            "rmse": np.sqrt(np.mean(a * a)),
            "mae": np.abs(a).mean(),
        }
        if len(a)
        else {"n": 0}
    )


def same(cases, tolerance, variable):
    active = [
        r
        for r in cases
        if r["group"] == "disputed" and r["area"] is not None and r["stage"] is not None
    ]
    reference = [
        r
        for r in cases
        if r["group"] in ("before", "after")
        and r["area"] is not None
        and r["stage"] is not None
    ]
    keys = set()
    matched = []
    for a in active:
        eligible = [
            b
            for b in reference
            if b[variable] is not None
            and a[variable] is not None
            and abs(b[variable] - a[variable])
            <= tolerance * (a[variable] if variable != "stage" else 1.0)
        ]
        if eligible:
            keys.update(b["id"] for b in eligible)
            matched.append(
                {
                    "date": a["id"],
                    "controls": [b["id"] for b in eligible],
                    "area_diff_m2": a["area"] - np.mean([b["area"] for b in eligible]),
                    "stage_diff_m": a["stage"]
                    - np.mean([b["stage"] for b in eligible]),
                }
            )
    return {
        "distinct_controls": len(keys),
        "disputed_days": len(matched),
        "pairs": matched,
    }


def score(cases, model):
    out = {}
    if "least" not in model or "median" not in model:
        return out
    for group in ("stable", "disputed"):
        subset = [
            r
            for r in cases
            if (
                r["group"] == "disputed"
                if group == "disputed"
                else r["group"] in ("before", "after")
            )
            and r["area"] is not None
            and r["stage"] is not None
        ]
        same_stage = group == "disputed"
        v = {"usable": len(subset)}
        supported = []
        for r in subset:
            area, y = r["area"], r["stage"]
            if (
                model["x"][0] <= area <= model["x"][1]
                and model["y"][0] <= y <= model["y"][1]
                and (not same_stage or model["y"][0] <= y - STAGE <= model["y"][1])
            ):
                supported.append(r)
        v["in_bounds"] = len(supported)
        for method in ("least", "median"):
            curr = model[method]
            delta = [convert(curr["model"], r["area"]) - r["stage"] for r in supported]
            offset = np.array(delta) + STAGE
            row = {"actual": stats(delta)}
            if same_stage:
                row["shifted"] = stats(offset)
            if supported:
                errors = [
                    np.mean([convert(b, r["area"]) - r["stage"] for r in supported])
                    for b in curr["omissions"]
                ]
                row["mean_error_range_m"] = [min(errors), max(errors)]
            v[method] = row
        out[group] = v
    return out


def interpret(s):
    disputed = s.get("disputed", {})
    stable = s.get("stable", {})
    if disputed.get("in_bounds", 0) < 2 or stable.get("in_bounds", 0) < 4:
        return False
    for key in ("least", "median"):
        trial = disputed[key]
        ref = stable[key]
        if not trial["shifted"]["mae"] < trial["actual"]["mae"]:
            return False
        if trial["actual"]["mean"] >= -ref["actual"]["rmse"]:
            return False
        if trial["mean_error_range_m"][1] >= 0:
            return False
    return True


def run():
    check()
    controls = read("calibration")
    for k, h in controls["files"].items():
        assert digest(HERE / k) == h
    scored = {}
    details = {}
    for clock, area, method, records in profiles():
        key = clock + "_" + area + "_" + method
        fit = controls["responses"][key]
        result = score(records, fit)
        match = same(records, 0.05, "q")
        passing = (
            fit.get("support", False)
            and match["distinct_controls"] >= 2
            and match["disputed_days"] >= 2
            and interpret(result)
        )
        scored[key] = {
            "support": fit.get("support", False),
            "same_release_dates": match["disputed_days"],
            "same_controls": match["distinct_controls"],
            "passes": passing,
        } | result
        if area in ("main", "lobe", "stem"):
            details[key] = {
                "scenes": records,
                "paired": match,
                "relaxed": same(records, 0.1, "q"),
                "branch": same(records, 0.05, "branch"),
                "stage": same(records, 0.10, "stage"),
            }
    st = older("heat", GL)["2026"]["targets"]
    exposures = [
        {"end_UTC": e["end_UTC"], "temp": e["mean_T"], "flow": e["mean_Q"]} for e in st
    ]
    put(
        "sensitivity",
        {
            "offset_scenario_m": STAGE,
            "panels": scored,
            "all_pass": all(x["passes"] for x in scored.values()),
        },
    )
    put("pairs", {"matches": details, "earlier_screen": exposures})


if __name__ == "__main__":
    run()
