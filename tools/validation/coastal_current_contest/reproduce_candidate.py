"""Recompute candidate scores using this bundle and the earlier public controls.

Extract new candidate archives into NEW and all six original matched-evidence
archives into CONTROLS, with each manifest in its own directory. Run:
python NEW/source/tools/validation/coastal_current_contest/reproduce_candidate.py NEW CONTROLS
Requires Python3.11+, NumPy and SciPy. No network/native/full model archive.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import controls as c
import numpy as np
from reproduce import compact_pairs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("controls", type=Path)
    args = parser.parse_args()
    manifest = json.loads((args.root / "manifest.json").read_text())
    old = json.loads((args.controls / "manifest.json").read_text())
    if (
        c.sha(args.controls / "manifest.json")
        != manifest["dependencies"]["original_controls"]["manifest_sha256"]
    ):
        raise ValueError("Exact published control bundle required")
    for root, declared in [(args.root, manifest), (args.controls, old)]:
        for name, entry in declared["payload"].items():
            if (
                c.sha(root / name) != entry["sha256"]
                or (root / name).stat().st_size != entry["bytes"]
            ):
                raise ValueError("Public payload identity failed: " + name)
    result = json.loads((args.root / "candidate/results.json").read_text())
    comparison = json.loads(
        (args.root / "source/tools/validation/coastal_currents/plan.json").read_text()
    )
    additions = []
    for name, entry in result["added_vector_files"].items():
        path = args.root / "candidate/added-vectors" / name
        if c.sha(path) != entry["sha256"]:
            raise ValueError("Sampled candidate transport changed")
        additions.append(c.arrays(path))
    added = {
        key: np.concatenate([part[key] for part in additions]) for key in additions[0]
    }
    checks, maximum, screens = 0, 0.0, []
    for name, folder in [
        ("legacy", "legacy-pairs"),
        ("restored_provider", "restored-pairs"),
    ]:
        original = compact_pairs(args.controls, folder)
        ix = c.unique(original["t"], added["t"], 0.01)
        actual = {"time_operator_sensitivity": {}}
        for kind in ["primary", "instantaneous", "hour_centered", "preceding_hour"]:
            data = (
                original.copy() if kind == "primary" else c.common_time(original, kind)
            )
            delta = added[
                "instantaneous" if kind in ["primary", "instantaneous"] else kind
            ][ix]
            for operator in ["surface2m", "top_level", "carrier"]:
                data["model_candidate_" + operator] = (
                    data["model_raw_" + operator] + delta
                )
            panel = c.METRICS.panel(data, comparison)
            if kind == "primary":
                actual["instantaneous"] = panel
            else:
                actual["time_operator_sensitivity"][kind] = panel
        expected = {key: result["cohorts"][name][key] for key in actual}
        n, error = c.compare(expected, actual)
        checks += n
        maximum = max(maximum, error)
        for row in result["cohorts"][name]["declared_screens"]:
            block = actual["instantaneous"]["all_models"][row["block"]][row["region"]]
            if block["gate"] != "pass":
                if row["gate"] != "insufficient support":
                    raise ValueError("Unsupported regional gate changed")
                continue
            a, b = (
                block["scores"][key]["vector_rmse_mps"]
                for key in ["control_surface2m", "candidate_surface2m"]
            )
            expected_gate = "pass" if b <= a * (1 + row["maximum_increase"]) else "fail"
            if expected_gate != row["gate"]:
                raise ValueError("Original failed screen changed")
            screens.append(
                {
                    "cohort": name,
                    "block": row["block"],
                    "region": row["region"],
                    "gate": expected_gate,
                }
            )
    receipt = {
        "pass": True,
        "scalars": checks,
        "maximum_absolute_difference": maximum,
        "candidate_results_sha256": c.sha(args.root / "candidate/results.json"),
        "screens": screens,
        "network_used": False,
        "native_used": False,
        "scope": "All candidate/control statistics and gates from exact retained original samples plus independently evaluated transport additions. This repeats score arithmetic; coefficient construction/physical audits and original-model transformations have separate evidence.",
    }
    print(json.dumps(receipt, indent=2), flush=True)


if __name__ == "__main__":
    main()
