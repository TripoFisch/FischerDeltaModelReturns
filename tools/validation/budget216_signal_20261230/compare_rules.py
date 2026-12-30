"""Hold and candidate comparisons using the frozen age, target and support rules."""

from __future__ import annotations

import json

from arrival_cases import Missing, prepare, verify
from challenge import HORIZONS, REF, SCENARIOS, cases, compact, match, perturb
from receipts import compress


def score_panels(raw, methods, expected):
    data = {}
    for k in methods:
        panel = {
            site: {
                date: {"hold": v["hold"], "plateau": v[k]} if "missing" not in v else v
                for date, v in dates.items()
            }
            for site, dates in raw.items()
        }
        data[k] = compact(panel, expected)
    return data


def reduce_panel(full):
    """Keep subgroup gains, all coverage losses and the weakest station."""
    out = {}
    for k, z in full.items():
        detail = {}
        for group, v in z["groups"].items():
            detail[group] = {}
            for horizon, case in v.items():
                sites = case["sites"]
                detail[group][horizon] = {
                    **{m: x for m, x in case.items() if m != "sites"},
                    "lowest": min(sites, key=lambda j, s=sites: s[j]["gain"])
                    if sites
                    else None,
                }
        out[k] = {
            "pass": z["pass"],
            "cases": z["cases"],
            "missing": z["missing"],
            "groups": detail,
        }
    return out


def run(path, method, methods, scenarios=None):
    routes, data = cases(path)
    records = json.loads(REF.read_bytes())["rows"]
    result = {}
    deleted = {}
    nominal = None
    frozen = SCENARIOS if scenarios is None else scenarios
    for scene, age in frozen.items():
        rows = {k: {} for k in routes}
        for day, obs in data.items():
            for k, r in routes.items():
                w = perturb(obs, r, age, scene)
                try:
                    p = prepare(k, r, w, age)
                    forecasts = method(p)
                    z = verify(w[r["target"]], forecasts)
                    if scene == "nominal":
                        match({m: z[m] for m in ("hold", "plateau")}, records[k][day])
                    rows[k][day] = z
                except Missing as exc:
                    rows[k][day] = {"missing": str(exc)}
        brief = compress({"rows": rows})
        all_scores = score_panels(rows, methods, 7)
        result[scene] = {
            "age": age,
            "tests": reduce_panel(all_scores),
            "closure": brief["maximum_relative_closure_error"],
        }
        if scene == "nominal":
            nominal = {"scores": all_scores, "daily": brief}
            for skip in data:
                sample = {
                    k: {d: v for d, v in dates.items() if d != skip}
                    for k, dates in rows.items()
                }
                deleted[skip] = reduce_panel(score_panels(sample, methods, 6))
    robustness = {}
    for key in methods:
        count = sum(v["tests"][key]["pass"] for v in result.values())
        missing = sum(v[key]["pass"] for v in deleted.values())
        material = all(
            nominal["scores"][key]["groups"]["primary"][span]["over_one_pct"] >= 3
            for span in HORIZONS
        )
        robustness[key] = {
            "pass": material and count == len(SCENARIOS) and missing == 7,
            "stresses_passed": count,
            "deleted_passed": missing,
            "primary_margin": material,
        }
    return {
        "stress": result,
        "omitted": deleted,
        "nominal": nominal,
        "robustness": robustness,
    }


def brief(data):
    print("closure", max(s["closure"] for s in data["stress"].values()))
    for k, v in data["nominal"]["scores"].items():
        print(
            k,
            v["pass"],
            data["robustness"][k],
            *[
                round(float(v["groups"][g][s]["gain"]), 3)
                for g in ("primary", "transfer", "separate")
                for s in HORIZONS
            ],
        )
    for g, site in (
        ("primary", "colusa"),
        ("primary", "ripon"),
        ("primary", "stevinson"),
        ("transfer", "vernalis"),
        ("transfer", "modesto"),
        ("separate", "freeport"),
    ):
        print(
            site,
            *[
                [
                    round(float(z["groups"][g][h]["sites"][site]["gain"]), 2)
                    for z in data["nominal"]["scores"].values()
                ]
                for h in HORIZONS
            ],
        )
