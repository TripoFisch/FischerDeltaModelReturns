"""Independent physical postmortem of rejected intervals; never admits them.

The producer exports one <label>-returned.npz with left/right/bubble arrays per
failed interval. Endpoints are bound to accepted task files; all three arrays
are decoded separately before the same quarter-hour-fraction reconstruction.
No producer derivative or optimization implementation is imported.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

PATH = Path(__file__).resolve().parents[1]/"coastal_join_cubic/independent_audit.py"
SPEC = importlib.util.spec_from_file_location("independent_cubic_interval_review", PATH)
REVIEW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REVIEW)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["source", "candidate", "diagnosis", "out"]:
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        raise ValueError("Retain every prior review")
    result = json.loads((args.candidate/"results.json").read_text())
    declaration = json.loads((args.candidate/"declaration.json").read_text())
    original = json.loads((args.diagnosis/"diagnosis.json").read_text())
    if (original["admitted"] or not result["completed"] or result["all_gates_pass"]
            or original["original_results_sha256"] != REVIEW.sha(args.candidate/"results.json")):
        raise ValueError("Exact completed rejected attempt required")
    audit = REVIEW.Audit(args.source)
    if REVIEW.sha(audit.source) != declaration["plan"]["input_sha256"]:
        raise ValueError("Frozen field input changed")
    failed = {task["index"]: task for task in result["tasks"] if task["kind"] == "interval" and not task["success"]}
    indices = [row["index"] for row in original["rows"]]
    if len(indices) != len(set(indices)) or set(indices) != set(failed):
        raise ValueError("Postmortem must retain every failed interval exactly once")
    report = {
        "admitted": False, "solver_status_override": False, "physical_checks_pass": True,
        "original_results_sha256": REVIEW.sha(args.candidate/"results.json"),
        "diagnosis_sha256": REVIEW.sha(args.diagnosis/"diagnosis.json"),
        "plan_sha256": declaration["plan_sha256"],
        "source_sha256": {str(p): REVIEW.sha(p) for p in [Path(__file__), PATH,
                              Path(__file__).with_name("cubic_sampler.py"), Path(__file__).with_name("sampler.py")]},
        "inputs": {k: {"path": str(p), "sha256": REVIEW.sha(p)} for k, p in audit.paths.items()},
        "rows": [],
        "scope": "Non-admitting Cartesian polynomial reconstruction of every rejected interval at fractions .25, .5 and .75, in float64 and separately decoded endpoint/bubble form. A passing physical postmortem cannot override a failed optimizer status, supply a full candidate certificate, or admit radar/native/dye comparisons.",
    }
    for row in original["rows"]:
        index = row["index"]
        task = failed[index]
        if row["label"] != task["label"] or row["original_status"] != task["status"]:
            raise ValueError("Returned field lost its original failed status")
        path = args.diagnosis/(row["label"]+"-returned.npz")
        with np.load(path) as arrays:
            parts = [arrays[key] for key in ["left", "right", "bubble"]]
        endpoints = []
        for offset, part in enumerate(parts[:2]):
            endpoint = args.candidate/"tasks"/f"hour-{index+offset:03d}"/"solution.npz"
            with np.load(endpoint) as arrays:
                if not np.array_equal(part, arrays["psi"]):
                    raise ValueError("Returned interval changed a fixed accepted endpoint")
            endpoints.append({"path": str(endpoint), "sha256": REVIEW.sha(endpoint)})
        item = {"label": row["label"], "index": index, "original_status": row["original_status"],
                "admitted": False, "coefficient_sha256": REVIEW.sha(path), "endpoints": endpoints, "points": []}
        for fraction in [.25, .5, .75]:
            point = {"fraction": fraction}
            for mode in ["float64", "serialized_hi_lo"]:
                left, right, bubble = [REVIEW.decode(part) for part in parts] if mode == "serialized_hi_lo" else parts
                psi = (1-fraction)*left+fraction*right+4*fraction*(1-fraction)*bubble
                checked = audit.evaluate(audit.fields(index, fraction), psi)
                point[mode] = checked
                report["physical_checks_pass"] &= all(checked["gates"].values())
            item["points"].append(point)
        report["rows"].append(item)
    REVIEW.write(args.out, report)
    print(json.dumps({"physical_checks_pass": report["physical_checks_pass"], "intervals": len(report["rows"]),
                      "points": 3*len(report["rows"]), "admitted": False}), flush=True)


if __name__ == "__main__":
    main()
