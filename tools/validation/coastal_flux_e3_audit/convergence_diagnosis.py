"""Read existing six control replays; isolate separation before first handoff."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def first(rows, predicate):
    return next((row["hours"] for row in rows if predicate(row)), None)


def run(root, output):
    execution = json.loads((root / "execution.json").read_text(encoding="utf-8"))
    specs = json.loads((root / "receipt.json").read_text(encoding="utf-8"))
    assert execution["success"] is True
    assert execution["spec_receipt_sha256"] == sha(root / "receipt.json")
    executed = {row["name"]: row for row in execution["cases"]}
    selected = {row["name"]: row for row in specs["cases"]}
    spec_path = root / "chipps-spec.json"
    assert sha(spec_path) == selected["chipps-00-advection-2027-control-dt60"]["sha256"]
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    source_hashes = {
        str(p.name): sha(p)
        for p in (root / "execution.json", root / "receipt.json", spec_path)
    }
    results = {}
    for site in ("chipps", "richmond_deep"):
        cases, summaries = {}, {}
        for step in (60, 30, 15):
            name = f"{site}-00-advection-2027-control-dt{step}"
            path = root / (name + ".jsonl")
            source_hashes[path.name] = sha(path)
            assert source_hashes[path.name] == executed[name]["output_sha256"]
            assert executed[name]["exit_code"] == 0
            rows = [
                json.loads(line)
                for line in path.read_text(encoding="utf-8").splitlines()
            ]
            assert [r["hours"] for r in rows] == list(range(1, 337))
            assert all(r["released"] == 4096 and r["accounted"] == 4096 for r in rows)
            cases[step] = rows
            summaries[str(step)] = {
                "first_hourly_bay_handoff_h": first(
                    rows, lambda r: r["meshes"][0]["handed_on"] > 0
                ),
                "first_hourly_gate_exit_h": first(
                    rows, lambda r: r["golden_gate"]["ever_exited"] > 0
                ),
                "first_hourly_coast_entry_h": first(
                    rows, lambda r: r["meshes"][1]["released"] > 0
                ),
                "first_hourly_nonzero_bay_x_spread_h": first(
                    rows,
                    lambda r: (
                        len(r["meshes"][0]["x_quantiles"]) > 0
                        and r["meshes"][0]["x_quantiles"][-1]
                        != r["meshes"][0]["x_quantiles"][0]
                    ),
                ),
            }
        stop = min(
            row["first_hourly_bay_handoff_h"] or 337 for row in summaries.values()
        )
        comparisons = []
        for a, b in ((60, 30), (30, 15)):
            records = []
            for left, right in zip(cases[a], cases[b], strict=True):
                lx, rx = (
                    left["meshes"][0]["x_quantiles"],
                    right["meshes"][0]["x_quantiles"],
                )
                if not lx or not rx:
                    continue
                records.append(
                    {
                        "hour": left["hours"],
                        "median_x_difference_m": lx[2] - rx[2],
                        "maximum_x_quantile_difference_m": float(
                            np.max(np.abs(np.asarray(lx) - rx))
                        ),
                        "left_x_spread_m": lx[-1] - lx[0],
                        "right_x_spread_m": rx[-1] - rx[0],
                        "left_inside_count": left["meshes"][0]["inside_mouth"],
                        "right_inside_count": right["meshes"][0]["inside_mouth"],
                        "left_handed_mass": left["meshes"][0]["handed_on"],
                        "right_handed_mass": right["meshes"][0]["handed_on"],
                        "left_delta_count": left["networks"][0]["in_water"],
                        "right_delta_count": right["networks"][0]["in_water"],
                    }
                )
            before = [row for row in records if row["hour"] < stop]
            comparisons.append(
                {
                    "steps_s": [a, b],
                    "common_pre_handoff_end_exclusive_h": stop,
                    "maximum_pre_handoff_x_quantile_difference": max(
                        before, key=lambda row: row["maximum_x_quantile_difference_m"]
                    ),
                    "first_pre_handoff_x_difference_above_1m": next(
                        (
                            row
                            for row in before
                            if row["maximum_x_quantile_difference_m"] > 1
                        ),
                        None,
                    ),
                    "first_inside_count_difference": next(
                        (
                            row
                            for row in records
                            if row["left_inside_count"] != row["right_inside_count"]
                        ),
                        None,
                    ),
                    "fixed_hour_records": [
                        row
                        for row in records
                        if row["hour"] in (1, 24, 48, 72, 96, 120, 144, 168, 305)
                    ],
                }
            )
        results[site] = {"case_summaries": summaries, "comparisons": comparisons}
    result = {
        "created_utc": datetime.now(UTC).isoformat(),
        "completed": True,
        "scope": "Post-outcome read-only diagnosis of six already executed control cases; no new model run or changed gate.",
        "specification": {
            k: spec[k]
            for k in (
                "storage",
                "node_diffusivity",
                "mesh_diffusivity",
                "network_dispersion",
                "integration_step_s",
                "parcels",
            )
        },
        "results": results,
        "input_sha256": source_hashes,
        "source_sha256": sha(__file__),
        "limitations": [
            "Only hourly x quantiles are available here, not full two-dimensional or tag-paired positions. Equal x quantiles do not prove full spatial co-location.",
            "First events are detected at the saved hourly output resolution; underlying Gate tags update every 300 seconds.",
            "Subdivision changes both per-reach integration and Region handoff cadence. Zero explicit diffusion does not disable stochastic mesh storage or network routing.",
            "Richmond divergence before any handoff cannot be attributed to the E3 coastal field or network routing. These logs alone cannot distinguish Bay interpolation, shore reflection, deterministic path sensitivity, or earlier storage events.",
            "The engineering screen remains failed. No physical prediction, calibrated confidence interval, or specific production bug fix follows from this diagnosis alone.",
        ],
    }
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {"completed": True, "cases": 6, "hourly_rows": 2016, "output": str(output)}
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    run(args.inputs, args.output)
