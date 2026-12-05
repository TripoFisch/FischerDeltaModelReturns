"""Physical-only review of returned cubic fields; never admits failed solves."""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import numpy as np

PATH = Path(__file__).resolve().parents[1]/"coastal_join_cubic/independent_audit.py"
SPEC = importlib.util.spec_from_file_location("independent_cubic_review", PATH)
REVIEW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(REVIEW)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("diagnosis", type=Path)
    ap.add_argument("out", type=Path)
    a = ap.parse_args()
    if a.out.exists():
        raise ValueError("Retain every prior review")
    original = json.loads((a.diagnosis/"diagnosis.json").read_text())
    if original["admitted"]:
        raise ValueError("This reader is for non-admitted returned fields")
    audit = REVIEW.Audit(a.source)
    report = {"admitted": False, "solver_status_override": False, "physical_checks_pass": True,
              "diagnosis_sha256": REVIEW.sha(a.diagnosis/"diagnosis.json"),
              "source_sha256": {str(p): REVIEW.sha(p) for p in [Path(__file__), PATH, Path(__file__).with_name("cubic_sampler.py"), Path(__file__).with_name("sampler.py")]},
              "inputs": {k: {"path": str(p), "sha256": REVIEW.sha(p)} for k, p in audit.paths.items()}, "rows": [],
              "scope": "Independent Cartesian-polynomial reconstruction of the retained hourly returned fields only. Passing physical bounds does not override the declared optimizer status/residual gate, establish interval support, or admit a candidate to radar/native/dye comparisons."}
    for row in original["rows"]:
        path = a.diagnosis/(row["label"]+"-returned.npz")
        with np.load(path) as z:
            psi = z["psi"]
        item = {"label": row["label"], "original_status": row["original_status"], "admitted": False,
                "coefficients_sha256": REVIEW.sha(path)}
        for mode in ["float64", "serialized_hi_lo"]:
            checked = audit.evaluate(audit.fields(row["index"], 0.), REVIEW.decode(psi) if mode == "serialized_hi_lo" else psi)
            differences = {}
            for name in ["bernstein_speed_bound_m_s", "bernstein_gradient_bound_s_inv", "bernstein_tangent_jump_bound_m_s", "control_max_speed_m_s", "control_max_gradient_s_inv"]:
                differences[name] = abs(checked[name]-row[mode][name])
                if not np.isclose(checked[name], row[mode][name], rtol=1e-8, atol=1e-9):
                    raise ValueError("Producer/independent bound mismatch: "+row["label"]+"/"+name)
            checked["producer_absolute_bound_differences"] = differences
            item[mode] = checked
            report["physical_checks_pass"] &= all(checked["gates"].values())
        report["rows"].append(item)
    REVIEW.write(a.out, report)
    print(json.dumps({"physical_checks_pass": report["physical_checks_pass"], "rows": len(report["rows"]), "admitted": False}), flush=True)


if __name__ == "__main__":
    main()
