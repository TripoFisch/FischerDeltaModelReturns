"""Compare the same three monthly starts, all available sites and all optical tails."""

import json
import math
import sys
from pathlib import Path
from unittest.mock import patch

import compare216
from jointwater import DATES, MODES, ROOT

PRIOR = "deep_end_100"
OLDER = ROOT.parent / "delta_franks_channels_20261230" / "results.json"


def score(data, reference="original"):
    cases = (*MODES, PRIOR) if reference == "original" else MODES
    records = {}
    for day, row in data.items():
        sites = records[day] = {"sites": {}}
        for name, site in row["sites"].items():
            raw = site["scores"]
            sites["sites"][name] = {"scores": {**raw, "original": raw[reference]}}
    with patch.object(compare216, "CASES", cases):
        report = compare216.grade(records)
    if reference != "original":
        report["reference"] = report.pop("original")
    return report


def water_table(data):
    output = {}
    for d, record in data.items():
        modes = output[d] = {}
        for mode in MODES:
            led = record["ledger"][mode]
            atom = led["route"]
            assert led["issue"] == record["ledger"]["original"]["issue"]
            assert led["closure"]["relative_error"] < 1.0e-7
            assert atom["case"] == mode
            assert max(atom["unrounded"].values()) < 1.0e-7
            ports = record["flux"][mode]["full"]["node"]
            ref = record["flux"]["original"]["full"]["node"]
            moved = {}
            for key, v in ports.items():
                # The flow correction touches only the two ports of 268, not node 102.
                assert (
                    v["enter_m3"] == ref[key]["enter_m3"]
                    and v["leave_m3"] == ref[key]["leave_m3"]
                )
                moved[key] = v["to117_kg"] - ref[key]["to117_kg"]
            modes[mode] = {
                **atom,
                "load_change_kg_by_port": moved,
                "gross_to117_change_kg": math.fsum(moved.values()),
                "sediment_residual": led["closure"]["relative_error"],
            }
    return output


def summarize(progress, old, water):
    result = {}
    for mode in MODES:
        record = progress[mode]
        all_water = all(v[mode]["water_pass"] for v in water.values())
        primary = record["all_errors_pass"]
        prior = old[mode]["all_errors_pass"]
        result[mode] = {
            "hydraulic_pass": all_water,
            "original_optical_pass": primary,
            "previous_optical_pass": prior,
            "all_three": bool(all_water and primary and prior),
            "max_abs_change_kg": float(
                max(abs(d[mode]["gross_to117_change_kg"]) for d in water.values())
            ),
        }
    return result


def grade(runs, obs, previous, out):
    saved = json.loads(OLDER.read_bytes())
    data = {}
    for day in DATES:
        row = data[day] = compare216.evaluate_date(day, runs, obs, MODES)
        prior = compare216.evaluate_date(day, previous, obs, [PRIOR])
        for key in ("ledger", "flux"):
            row[key][PRIOR] = prior[key][PRIOR]
        assert saved[day]["ledger"][PRIOR] == row["ledger"][PRIOR]
        assert saved[day]["ledger"]["original"] == row["ledger"]["original"]
        for name, station in row["sites"].items():
            former = prior["sites"][name]
            assert former["observations"] == station["observations"]
            station["scores"][PRIOR] = former["scores"][PRIOR]
        flows = json.loads((runs / (day + "-geometry.json")).read_bytes())
        for mode in MODES:
            assert flows[mode] == row["ledger"][mode]["route"]
    count = sum(
        s["observations"]["measured"]
        for d in data.values()
        for s in d["sites"].values()
    )
    assert count == 17745
    water = water_table(data)
    base = score(data)
    old = score(data, PRIOR)
    gates = summarize(base, old, water)
    for mode in ("original", PRIOR, *MODES):
        r = base[mode]
        h = [v["sites"]["HOL"]["scores"][mode]["error"]["all"] for v in data.values()]
        values = [f"{v['rmse']:.5f}" for v in h] + [
            f"{v[k]:.6f}"
            for v in (r["errors"]["all"], r["other_four"])
            for k in ("mae", "rmse")
        ]
        print(
            "|",
            mode,
            "|",
            " | ".join(values),
            "|",
            r.get("stations_better_both"),
            r.get("stations_worse_both"),
        )
        if mode in MODES:
            worst = max(
                (round(val, 5), key, metric)
                for key, item in r["changes_percent"].items()
                for metric, val in item.items()
            )
            delta = [round(v[mode]["gross_to117_change_kg"], 1) for v in water.values()]
            print(mode, list(gates[mode].values())[:3], "worst", worst, "gross", delta)
    print(
        "closure",
        max(v["sediment_residual"] for d in water.values() for v in d.values()),
    )
    for k in ("unrounded", "applied"):
        print(
            k,
            {
                key: max(r[k][key] for d in water.values() for r in d.values())
                for key in water[DATES[0]][MODES[0]][k]
            },
        )
    for k, v in (
        ("results", data),
        ("water", water),
        ("summary", base),
        ("previous", old),
        ("gates", gates),
    ):
        (out / (k + ".json")).write_text(
            json.dumps(v, allow_nan=False, indent=None if k == "results" else 2) + "\n"
        )


if __name__ == "__main__":
    grade(*map(Path, sys.argv[1:5]))
