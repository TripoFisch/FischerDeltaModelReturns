"""Public arithmetic reproduction of an already independently audited candidate.

The compute audit must first bind packed coefficients to original task outputs.
This reader verifies those exact packed bytes and recomputes all physical rows
from retained source fields. It does not repeat optimization or revalidate the
full-source extraction and cannot replace initial candidate admission.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from compact_cubic_audit import REVIEW, CompactAudit


def verified_parts(candidate, reference):
    expected = {}
    for original, digest in reference["coefficients"].items():
        path = Path(original)
        if path.name.startswith("coefficients-") and path.suffix == ".npz":
            if path.name in expected:
                raise ValueError("Ambiguous reference part inventory")
            expected[path.name] = digest
    actual = {path.name: path for path in candidate.glob("coefficients-*.npz")}
    if not expected or set(expected) != set(actual):
        raise ValueError("Exact independently audited coefficient inventory required")
    for name, digest in expected.items():
        if REVIEW.sha(actual[name]) != digest:
            raise ValueError("Coefficient bytes differ from independent audit")
    return [actual[name] for name in sorted(actual)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["compact", "candidate", "reference_audit", "out"]:
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.out.exists():
        raise ValueError("Retain previous public reproduction")
    audit = CompactAudit(args.compact)
    result = json.loads((args.candidate / "results.json").read_text())
    declaration = json.loads((args.candidate / "declaration.json").read_text())
    reference = json.loads(args.reference_audit.read_text())
    if (
        not reference["pass"]
        or not result["completed"]
        or not result["all_gates_pass"]
        or result.get("solver_failures")
        or result["support"] not in ["development", "full"]
        or reference["support"] != result["support"]
        or reference["producer_results_sha256"]
        != REVIEW.sha(args.candidate / "results.json")
        or reference["plan_sha256"] != result["plan_sha256"]
        or declaration["plan_sha256"] != result["plan_sha256"]
        or declaration["plan"]["input_sha256"] != audit.manifest["source"]["sha256"]
    ):
        raise ValueError("Prior independent admission/plan/source binding missing")
    for name in ["coast", "bay"]:
        if (
            REVIEW.sha(args.compact / (name + ".json"))
            != result["geometry_sha256"][name]
        ):
            raise ValueError("Retained geometry changed")
    plan = declaration["plan"]
    hours = (
        set(range(337))
        if result["support"] == "full"
        else set(plan["development"]["hour_indices"])
    )
    intervals = (
        set(range(336))
        if result["support"] == "full"
        else set(plan["development"]["interval_indices"])
    )
    needed = hours | intervals | {i + 1 for i in intervals}
    endpoints, bubbles = {}, {}
    files = verified_parts(args.candidate, reference)
    for path in files:
        with np.load(path) as z:
            if not np.array_equal(z["edges"], audit.edges):
                raise ValueError("Packed coefficient topology differs")
            for key, name, mapping in [
                ("hour_indices", "psi", endpoints),
                ("interval_indices", "bubble", bubbles),
            ]:
                for index, value in zip(z[key], z[name], strict=True):
                    if int(index) in mapping or not np.isfinite(value).all():
                        raise ValueError("Duplicate/nonfinite coefficient row")
                    mapping[int(index)] = value
    if set(endpoints) != needed or set(bubbles) != intervals:
        raise ValueError("Packed temporal support changed")
    expected = {(i, 0.0) for i in hours} | {
        (i, f) for i in intervals for f in [0.25, 0.5, 0.75]
    }
    rows = {(r["hour_index"], r["fraction"]): r for r in reference["rows"]}
    if len(rows) != len(reference["rows"]) or set(rows) != expected:
        raise ValueError("Independent audit has wrong time support")
    produced = {(r["hour_index"], r["fraction"]): r for r in result["rows"]}
    if len(produced) != len(result["rows"]) or set(produced) != expected:
        raise ValueError("Producer has wrong time support")
    maximum, passed = 0.0, True
    for index, fraction in sorted(expected):
        if produced[index, fraction]["time"] != audit.clock[index] + 3600 * fraction:
            raise ValueError("Producer physical clock changed")
        parts = (
            [endpoints[index]]
            if not fraction
            else [endpoints[index], endpoints[index + 1], bubbles[index]]
        )
        for mode in ["float64", "serialized_hi_lo"]:
            values = (
                [REVIEW.decode(p) for p in parts]
                if mode == "serialized_hi_lo"
                else parts
            )
            psi = (
                values[0]
                if not fraction
                else (1 - fraction) * values[0]
                + fraction * values[1]
                + 4 * fraction * (1 - fraction) * values[2]
            )
            checked = audit.evaluate(audit.fields(index, fraction), psi)
            stored = rows[index, fraction][mode]
            for key, value in checked.items():
                if key == "gates":
                    if value != stored[key]:
                        raise ValueError("Independent physical gate changed")
                    passed &= all(value.values())
                else:
                    a = np.array(
                        list(value.values()) if isinstance(value, dict) else [value]
                    )
                    b = np.array(
                        list(stored[key].values())
                        if isinstance(stored[key], dict)
                        else [stored[key]]
                    )
                    difference = float(np.max(abs(a - b), initial=0))
                    maximum = max(maximum, difference)
                    if not np.allclose(a, b, rtol=1e-8, atol=1e-9):
                        raise ValueError("Independent retained arithmetic changed")
    receipt = {
        "pass": bool(passed),
        "support": result["support"],
        "physical_times": len(expected),
        "forms": ["float64", "serialized_hi_lo"],
        "maximum_reference_difference": maximum,
        "reference_audit_sha256": REVIEW.sha(args.reference_audit),
        "results_sha256": REVIEW.sha(args.candidate / "results.json"),
        "compact_manifest_sha256": REVIEW.sha(args.compact / "manifest.json"),
        "source_sha256": REVIEW.sha(__file__),
        "coefficient_parts": {p.name: REVIEW.sha(p) for p in files},
        "scope": __doc__,
        "initial_admission_repeated": False,
    }
    REVIEW.write(args.out, receipt)
    print(json.dumps(receipt), flush=True)


if __name__ == "__main__":
    main()
