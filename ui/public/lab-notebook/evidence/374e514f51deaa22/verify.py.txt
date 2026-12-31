"""Offline integrity checks of the released scientific reports. No data access."""

import json
import math
import re
import sys
from pathlib import Path


def require(value, message):
    if not value:
        raise ValueError(message)


def near(a, b, tolerance=1e-10):
    require(math.isclose(a, b, rel_tol=tolerance, abs_tol=tolerance), f"{a} differs from {b}")


def valid_hash(value):
    require(re.fullmatch("[a-f0-9]{64}", value), "missing or invalid digest")


def load(root, name):
    v = json.loads((root / (name + ".json")).read_text(encoding="utf-8"))
    json.dumps(v, allow_nan=False)
    return v


def check_ledger(v, n, limited, balanced):
    require(v["steps"] == n, "different clock")
    require(0 < v["max_courant"] <= 0.6500000001, "unstable step")
    require(0 <= v["water_relative"] < 1e-9, "pressure volume mismatch")
    valid_hash(v["final_sha256"])
    require(len(v["scalar"]) == 2 and v["absolute_other_volume_m3"] >= 0, "missing burden")
    for s in v["scalar"]:
        require(s["max_relative_imbalance"] < 5e-12, "mass ledger")
        require(abs(s["other"]) <= s["absolute_other"] + 1e-7, "impossible scalar adjustment")
        scale = max(abs(s["initial"]) + s["absolute_other"], 1.0)
        require(abs(s["final"] - s["initial"] - s["other"]) / scale < 5e-12, "tracer ledger")
        if limited:
            require(0 <= s["applied_fraction"] <= 1 + 1e-10, "invalid limiter")
            require(0 <= s["maximum_local_extremum"] < 1e-9, "new local extremum")
        else:
            require(
                s["applied_fraction"] is s["maximum_local_extremum"] is None, "unexpected limiter"
            )
    if balanced:
        d = v["curve"]
        require(0 < d["limited"] <= d["total"], "curve stress missing")
        require(d["max_used_midpoint"] <= d["max_unlimited_midpoint"], "unsafe storage")


def check_trial(v, n, methods, sites, saved, balanced=False, layered=False, counts=None):
    require(v["fields"] == ["salinity", "temperature"], "field order")
    rows = v["windows"]
    require(len(rows) == 4, "missing window")
    require(rows[0]["initial_sha256"] == rows[1]["initial_sha256"], "different first time")
    for i in (1, 2):
        require(rows[i]["target_sha256"] == rows[i + 1]["initial_sha256"], "broken interval chain")
    require(rows[0]["target_sha256"] == rows[3]["target_sha256"], "different last time")
    total_steps = 0
    for i, (start, end) in enumerate(((7, 19), (7, 11), (11, 15), (15, 19))):
        item = rows[i]
        for key, time in (("start", start), ("finish", end)):
            require(item[key] == f"2026-12-31T{time:02}:00:00Z", "different forecast")
        require(item["hours"] == end - start, "different lead")
        for field in ("initial_sha256", "target_sha256"):
            valid_hash(item[field])
        require(set(item["ledger"]) == set(methods), "missing method")
        steps = item["ledger"]["net"]["steps"]
        if i:
            total_steps += steps
        else:
            require(steps == n, "inconsistent clock")
        if counts is not None:
            require(sum(counts[2 * (start - 7) : 2 * (end - 7)]) == steps, "incorrect sliced clock")
        for key, ledger in item["ledger"].items():
            check_ledger(ledger, steps, key.endswith("_limited"), balanced)
            near(
                ledger["absolute_other_volume_m3"],
                item["ledger"]["net"]["absolute_other_volume_m3"],
            )
        require(set(item["scores"]) == set(sites), "missing score mask")
        targets = {"hold", *methods}
        for area, tests in item["scores"].items():
            require(set(tests) == set(v["fields"]), "missing score")
            for name, entry in tests.items():
                require(set(entry) == targets, "different comparison")
                for k, q in entry.items():
                    require(
                        q["area_rms"] >= 0 and q["volume_rms"] >= abs(q["volume_bias"]) - 1e-12,
                        "RMS",
                    )
                    require(
                        0 <= q["improved"]
                        and 0 <= q["worse"]
                        and q["improved"] + q["worse"] <= sites[area]["count"],
                        "impossible count",
                    )
                    if k == "hold":
                        require(q["improved"] == q["worse"] == 0, "nonzero holding wins")
                        for f in ("area_rms", "volume_rms", "volume_bias"):
                            near(q[f], saved.setdefault((i, name, area, f), q[f]))
        if layered:
            groups = item["layer_rms"]
            require(
                set(groups)
                == {
                    "san_pablo",
                    "transfer",
                    "basin_suisun",
                    "basin_south",
                    "bay_all",
                    "bay_all_inside",
                },
                "missing layer comparisons",
            )
            for area, pair in groups.items():
                require(set(pair) == set(v["fields"]), "missing layer property")
                for name, stats in pair.items():
                    require(set(stats) == targets, "incomplete vertical score")
                    for k, rms in stats.items():
                        require(
                            rms + 1e-10 >= item["scores"][area][name][k]["volume_rms"],
                            "invalid vertical mean",
                        )
    require(total_steps == n, "restart clock")


def main(root):
    water = load(root, "march_inputs")
    require(
        [water[k] for k in ("owners", "links", "medians", "steps")] == [8170, 20793, 125680, 1575],
        "support",
    )
    require(water["max_owner_error_m3_s"] < 1e-6 and water["min_volume_m3"] > 0, "transfer changed")
    require(0 < water["max_courant"] <= 0.6500000001, "clock")
    counts = water["half_steps"]
    require(len(counts) == 24 and sum(counts) == water["steps"] and min(counts) > 0, "steps")
    sites = water["coverage"]
    require(len(sites) == 23 and sites["bay_all"]["count"] == 6916, "mask")
    for base in ("bay_all", "san_pablo", "transfer", "basin_suisun"):
        for key in ("count", "km2"):
            near(sites[base][key], sites[base + "_inside"][key] + sites[base + "_bank"][key])
    for base in ("san_pablo", "transfer"):
        near(
            sites[base]["count"],
            sum(sites[base + s]["count"] for s in ("_shallow", "_transition", "_channel")),
        )
    saved = {}
    methods = ("net", "opposed", "net_limited", "opposed_limited")
    for name in ("transport_check", "balanced", "refined", "refined_balanced"):
        record = load(root, name)
        multiplier = 1 + int(name.startswith("refined"))
        balanced = name.endswith("balanced")
        require(
            record["step_multiplier"] == multiplier and record["balanced"] == balanced,
            "storage variant",
        )
        check_trial(
            record,
            water["steps"] * multiplier,
            methods,
            sites,
            saved,
            balanced=balanced,
            counts=[multiplier * c for c in counts],
        )
    clocks = {1: water["steps"]}
    originals = {"1": load(root, "transport_check")}
    for n in (2, 4):
        layer = load(root, "layers_" + str(n))
        clocks[n] = layer["vertical"]["info"]["steps"]
        originals[str(n)] = layer["vertical"]
        for key, record in layer.items():
            active = key == "vertical"
            d = record["info"]
            require(
                d["active"] == active and d["layers"] == n and not record["balanced"],
                "layer control",
            )
            require(
                d["peak_signed_change_m3_s"] < 1e-6 and d["max_vertical_m3_s"] < 1e-6,
                "vertical flux",
            )
            require(d["max_column_relative"] < 1e-9, "column pressure")
            if active:
                require(d["layer_discrepancy_relative"] < 1e-9, "layer residual")
            else:
                require(d["matched_steps"] == clocks[n] >= d["steps"], "matched clock")
            keys = methods if active and n == 2 else ("net", "net_limited")
            check_trial(record, clocks[n], keys, sites, saved, layered=True)
    common = load(root, "common")
    controls = common["controls"]
    require(set(controls) == set(common["trials"]) == {"1", "2", "4"}, "missing match")
    expected = [max(d["safe_steps"][i] for d in controls.values()) for i in range(24)]
    require(common["counts"] == expected and common["steps"] == sum(expected), "matched clock")
    for k, d in controls.items():
        require(d["column_relative"] < 1e-9 and d["peak_share_relative"] < 1e-9, "unmatched water")
        require(sum(d["safe_steps"]) == clocks[int(k)], "different original clocks")
        for field in ("unknown_absolute_m3", "unknown_signed_m3"):
            near(d[field], controls["1"][field])
        check_trial(common["trials"][k], sum(expected), ("net",), sites, saved, counts=expected)
        for i, window in enumerate(common["trials"][k]["windows"]):
            for digest in ("initial_sha256", "target_sha256"):
                require(window[digest] == originals[k]["windows"][i][digest], "different profile")
            require(
                window["mean_target_sha256"] == originals["1"]["windows"][i]["target_sha256"],
                "mean target",
            )
    require(set(common["split"]) == set(common["water"]) == set(sites), "missing coverage")
    for area, d in common["water"].items():
        require(
            d["start_volume_m3"] > 0 and d["fraction"] >= d["half_hour_fraction"] - 1e-10,
            "water burden",
        )
        near(d["half_hour_fraction"], sites[area]["absolute_fraction"])
        near(d["signed_m3"] / d["start_volume_m3"], sites[area]["signed_fraction"])
        near(d["absolute_m3"] / d["start_volume_m3"], d["fraction"])
        for name, tests in common["split"][area].items():
            require(set(tests) == {"hold", "1", "2", "4"}, "incomplete split")
            for k, v in tests.items():
                trial = common["trials"]["1" if k == "hold" else k]["windows"][0]
                stats = trial["scores"][area][name]["hold" if k == "hold" else "net"]
                near(v["bias"], stats["volume_bias"])
                near(v["rms"], stats["volume_rms"])
                near(v["rms"] ** 2, v["bias"] ** 2 + v["centred_rms"] ** 2)
                if v["rms"] > 0:
                    near(v["bias_fraction"], (v["bias"] / v["rms"]) ** 2)
    print("Verified eight reports, four time windows per scenario and all 23 masks.")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent)
