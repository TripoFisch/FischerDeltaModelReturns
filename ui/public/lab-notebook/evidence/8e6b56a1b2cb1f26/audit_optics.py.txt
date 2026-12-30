"""Recheck temperature comparisons and energy ledgers without a private archive."""

import hashlib
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BRANCH = HERE.parent / "delta_heat_branches_20261230"
sys.path.insert(0, str(BRANCH))

from review_branches import guard, read, times, verify_events

CONTROLS = (
    "base",
    "hold",
    "moving",
    "average",
    "coherence",
    "residual",
    "pair",
    "partition",
    "discount",
)


def accounting(study, mode, item):
    if study == "instrument":
        assert (
            item["chainage"]
            == hashlib.sha256((HERE / "chainage.json").read_bytes()).hexdigest()
        )
        assert len(item["positions"]) == 6
        for r in item["positions"].values():
            assert 0 <= r["left"] <= r["right"] < r["cells"] and 0 <= r["weight"] <= 1
            assert 0 <= r["rms_C"] <= r["peak_C"]
        return
    if study in ("slip", "fetch", "windcells", "localwind"):
        receipt = read(HERE.parent / "delta_turner_maps_20261230/map.json")
        assert receipt["archive_sha256"] == item["archive_sha256"]
        assert 0.95 <= item["coverage"] <= 1 + 1e-10
        assert (
            0 <= abs(item["mean_change_ms"]) <= item["rms_change_ms"] + 1e-10 <= 5.0001
        )
        if study == "windcells":
            assert (
                item["cells"] > item["mapped"] == 551 and 0 <= item["opposing"] <= 1.0
            )
            assert len(item["axis_sha256"]) == 64
        if study == "localwind":
            assert item["unique_nodes"] == 4 and len(item["kernel_sha256"]) == 64
            assert 0 <= item["angle_deg"] <= 180
        if study == "fetch":
            assert item["wake_m"] == 20.0 and 0.0 <= item["attenuation"] <= 1.0
            assert item["mean_change_ms"] <= item["mean_quadratic_ms"] <= 0.0
            assert item["rms_quadratic_ms"] <= item["rms_change_ms"]
        assert item["steps"] == item["native_steps"] + item["outside"]
        return
    assert item["closure"] < 1.0e-8
    if study == "reflection":
        incident = item["incoming_J"]
        assert math.isclose(item["reflection"], item["reflected_J"] / incident)
        assert math.isclose(
            item["difference_J"] / incident, 0.06 - item["reflection"], abs_tol=1.0e-10
        )
        assert 0.0 < item["reflection"] < 1.0
    elif study == "redistribution":
        receipt = read(HERE.parent / "delta_turner_maps_20261230/map.json")
        assert receipt["archive_sha256"] == item["archive_sha256"]
        assert 0.95 <= item["coverage"] <= 1 + 1e-10
        total = 0
        baseline = 0
        for _, x, y, z, lo, hi in item["daily_W"]:
            assert min(x, y, z) >= 0 and hi >= lo > 0
            assert math.isclose(x if mode != "total" else y, z, rel_tol=1e-9)
            baseline += x * item["dt"]
            total += z * item["dt"]
        assert math.isclose(baseline, item["control_J"])
        assert math.isclose(total, item["absorbed_J"])
        assert abs(total - baseline - item["difference_J"]) < 1e-9 * baseline
        assert item["rms_W_m2"] >= abs(item["change_W_m2"])
        if mode == "timing":
            assert item["spatial_J"] < 1.0e-9 * baseline
    elif study == "shadow":
        receipt = read(HERE.parent / "delta_turner_maps_20261230/map.json")
        assert receipt["archive_sha256"] == item["archive_sha256"]
        assert item["channels"] == 553 and 0.95 <= item["coverage"] <= 1.0 + 1.0e-12
        assert math.isclose(item["difference_J"], -0.94 * item["intercepted_J"])
        assert math.isclose(
            item["incoming_J"],
            item["intercepted_J"] + item["absorbed_J"] + item["reflected_J"],
        )
    elif study in ("sedlight", "mudlight"):
        config = HERE.parents[2] / "regions/sf-bay-delta/places.toml"
        assert (
            item["settings_sha256"] == hashlib.sha256(config.read_bytes()).hexdigest()
        )
        r = item["ledger_J"]
        assert 0.0 <= r["input"] <= 0.5 * r["absorbed"]
        assert min(r["released"], item["end_J"], item["initial_J"]) >= 0
        scale = max(1.0, r["input"] + r["released"])
        assert abs(r["water"] + item["end_J"] - item["initial_J"]) < 1.0e-8 * scale
        assert abs(r["water"] + r["input"] - r["released"]) < 1.0e-8 * scale
        assert (
            abs(r["water"] - r["day"] - r["night"]) < 1.0e-8 * scale and r["night"] >= 0
        )
    else:
        raise ValueError(study)


def inspect(folder, study):
    source = read(folder / (study + "-levels.json"))
    old = read(BRANCH / "levels.json")
    events = read(folder / (study + "-changes.json"))
    times(source, old, CONTROLS)
    verify_events(events, source)
    assert source["lead"]["all"]["n"] == 50345
    for name, check in source["checks"].items():
        guard(source, name, check)
    methods = [m for m in source["checks"] if not m.endswith("_solver")]
    forecasts = source["regions"]["all"]["mean"]
    for day, item in source["issues"].items():
        rec = item["meta"]
        assert rec["cycle"] < rec["issue"]
        assert rec["restored"]["peak_response_C"] == 0.0
        assert set(rec["ledgers"]) == set(methods)
        for name, value in rec["ledgers"].items():
            r = value["source"]
            assert value["budget"]["relative_error"] < 1.0e-7
            assert r["array"] == value["hash"] and len(value["hash"]) == 64
            for k in ("cycle", "issue", "water", "driver_sha256"):
                assert (
                    rec["restored"][k]
                    == r[k]
                    == rec[k]
                    == old["issues"][day]["meta"][k]
                )
            if study in ("slip", "fetch", "windcells", "localwind"):
                assert (
                    r["effect"]["raw_sha256"]
                    == read(HERE.parent / "delta_marine_air_20261230/sources.json")[
                        day
                    ]["raw_digest"]
                )
                assert (
                    rec["issue"]
                    < r["effect"]["first"]
                    < r["effect"]["last"]
                    <= rec["issue"] + 14 * 86400
                )
            accounting(study, name, r["effect"])
    order = events["summary"]
    late = source["lead"]["days_8_14"]["equal"]
    results = {}
    for name in methods:
        solver = name + "_solver"
        direct = source["checks"][solver]["base"]
        sites = sum(v < 1 for v in direct["site"].values())
        group_changes = {
            k: q["mean"][solver] - q["mean"]["base"]
            for k, q in source["regions"].items()
            if k in ("inland", "west")
        }
        assert len(group_changes) == 2
        timing = order[name]
        criteria = {
            "solver": direct["passed"],
            "sites": sites >= 4,
            "regions": all(x < 0 for x in group_changes.values()),
            "point": source["checks"][name]["passed"],
            "event": timing["passed"] and timing["rmse"] < order["pair"]["rmse"],
            "second_week": late[solver] <= late["base"] and late[name] <= late["pair"],
        }
        if study == "instrument":
            anchors = ("MAL", "RVB", "TRN")
            criteria["anchor_channels"] = all(
                source["stations"][a][solver] < source["stations"][a]["base"]
                for a in anchors
            )
            criteria["anchor_points"] = all(
                source["stations"][a][name] < source["stations"][a]["pair"]
                for a in anchors
            )
            for suffix, kind in [("_solver", "channel"), ("", "station")]:
                wins = 0
                for day in source["issues"].values():
                    scores = day["metrics"]["all"]
                    diff = sum(
                        scores[a][name + suffix]["rmse"]
                        - scores[a]["registry" + suffix]["rmse"]
                        for a in anchors
                    )
                    wins += int(diff < 0)
                criteria[kind + "_register"] = wins >= 5
        nulls = {
            "slip": ("normal", "backwards"),
            "fetch": ("crosswise", "isotropic"),
            "windcells": ("ends", "bends"),
            "localwind": ("nearest", "uniform"),
            "redistribution": ("timing", "total"),
            "reflection": ("daily",),
            "shadow": ("rotate", "random"),
        }.get(name, ())
        if nulls:
            criteria["beats_nulls"] = all(
                forecasts[name + s] < forecasts[n + s]
                for n in nulls
                for s in ("", "_solver")
            )
        if study in ("localwind", "windcells"):
            slip = read(HERE / "slip-levels.json")["regions"]["all"]["mean"]
            criteria["reach_control"] = all(
                forecasts[name + s] < slip["slip" + s] for s in ("", "_solver")
            )
        results[name] = {
            "channel": forecasts[solver],
            "station": forecasts[name],
            "daily_change": timing["rmse"],
            "sites": sites,
            "channel_dates": direct["wins"],
            "point_dates": source["checks"][name]["pair"]["wins"],
            "regional_change": group_changes,
            "criteria": criteria,
            "passes": all(criteria.values()),
        }
    return results


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    for filename in sorted(HERE.glob("*-levels.json")):
        label = filename.name.removesuffix("-levels.json")
        report = inspect(HERE, label)
        assert read(HERE / (label + "-checks.json")) == report
        print(label, {k: v["passes"] for k, v in report.items()})
