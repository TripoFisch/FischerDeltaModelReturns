"""Offline full physical postmortem; no optimizer status or admission override."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from compact_cubic_audit import PATH, REVIEW, CompactAudit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["inputs", "postmortem", "out"]:
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        raise ValueError("Retain every earlier physical review")
    results = json.loads((args.postmortem/"results.json").read_text())
    declaration = json.loads((args.postmortem/"declaration.json").read_text())
    if results.get("completed") is not True or results.get("admitted") is not False or results.get("all_gates_pass") is not False:
        raise ValueError("Only an explicitly non-admitted postmortem can be reviewed here")
    audit = CompactAudit(args.inputs)
    if (declaration["input_sha256"] != audit.manifest["source"]["sha256"]
            or any(declaration["geometry_sha256"][name] != audit.manifest["geometry"][name+".json"]["sha256"] for name in ["bay", "coast"])
            or declaration["amendment"]["original_results_sha256"] != results["original_results_sha256"]
            or sorted(declaration["amendment"]["original_failed_tasks"]) != sorted(results["original_solver_failures"])):
        raise ValueError("Postmortem original source/geometry/failure identity changed")
    if len(audit.hour_to_row) != 337:
        raise ValueError("Full postmortem requires all actual source hours")
    expected = {(i, 0.) for i in range(337)} | {(i, f) for i in range(336) for f in [.25, .5, .75]}
    actual = [(row["hour_index"], row["fraction"]) for row in results["rows"]]
    if len(actual) != len(set(actual)) or set(actual) != expected:
        raise ValueError("Full 1345-point physical screen required without duplication")
    knots, bubbles, files = {}, {}, {}
    for path in sorted(args.postmortem.glob("coefficients-*.npz")):
        files[path.name] = REVIEW.sha(path)
        with np.load(path) as arrays:
            if not np.array_equal(arrays["edges"], audit.edges) or not np.array_equal(arrays["triangles"], audit.tri):
                raise ValueError("Coefficient geometry differs from independent serialized geometry")
            for indices, values, target in [("hour_indices", "psi", knots), ("interval_indices", "bubble", bubbles)]:
                for index, value in zip(arrays[indices], arrays[values], strict=True):
                    if int(index) in target:
                        raise ValueError("Duplicate physical coefficient index")
                    target[int(index)] = value
    if set(knots) != set(range(337)) or set(bubbles) != set(range(336)):
        raise ValueError("All returned endpoint and interval coefficients required")
    report = {
        "admitted": False, "solver_status_override": False, "physical_checks_pass": True,
        "producer_results_sha256": REVIEW.sha(args.postmortem/"results.json"),
        "declaration_sha256": REVIEW.sha(args.postmortem/"declaration.json"),
        "compact_input_manifest_sha256": REVIEW.sha(args.inputs/"manifest.json"),
        "original_source_sha256": audit.manifest["source"]["sha256"],
        "coefficient_files": files,
        "sources": {str(p): REVIEW.sha(p) for p in [Path(__file__), PATH,
                         Path(__file__).with_name("compact_cubic_audit.py"), Path(__file__).with_name("cubic_sampler.py"), Path(__file__).with_name("sampler.py")]},
        "scope": "All 1345 declared times, whole-triangle Bernstein bounds and exact boundary/cell flux checks on retained returned coefficients. Independent Cartesian polynomial reconstruction with exact compact inputs. This is a non-admitting physical postmortem, not continuous-time certification, optimizer convergence, native integration, radar skill or dye evidence.",
        "maximum_producer_bound_difference": 0., "rows": [],
    }
    for row in results["rows"]:
        index, fraction = row["hour_index"], row["fraction"]
        if row["time"] != audit.clock[index]+3600*fraction:
            raise ValueError("Postmortem clock differs from retained source clock")
        parts = [knots[index]] if not fraction else [knots[index], knots[index+1], bubbles[index]]
        output = {"hour_index": index, "fraction": fraction, "time": row["time"]}
        for mode in ["float64", "serialized_hi_lo"]:
            values = [REVIEW.decode(part) for part in parts] if mode == "serialized_hi_lo" else parts
            psi = values[0] if not fraction else (1-fraction)*values[0]+fraction*values[1]+4*fraction*(1-fraction)*values[2]
            checked = audit.evaluate(audit.fields(index, fraction), psi)
            for name in ["bernstein_speed_bound_m_s", "bernstein_gradient_bound_s_inv", "bernstein_tangent_jump_bound_m_s", "control_max_speed_m_s", "control_max_gradient_s_inv"]:
                difference = abs(checked[name]-row[mode][name])
                if not np.isclose(checked[name], row[mode][name], rtol=1e-8, atol=1e-9):
                    raise ValueError(f"Producer/independent physical bound mismatch at {index}/{fraction}/{mode}/{name}")
                report["maximum_producer_bound_difference"] = max(report["maximum_producer_bound_difference"], difference)
            output[mode] = checked
            report["physical_checks_pass"] &= all(checked["gates"].values())
        report["rows"].append(output)
    REVIEW.write(args.out, report)
    print(json.dumps({"physical_checks_pass": report["physical_checks_pass"], "times": len(report["rows"]),
                      "admitted": False, "maximum_bound_difference": report["maximum_producer_bound_difference"]}), flush=True)


if __name__ == "__main__":
    main()
