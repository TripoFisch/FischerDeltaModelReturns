"""Exact-time additive cell budget of a newly independently certified P3 field."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
from audit_cubic_compact_candidate import verified_parts
from compact_cubic_audit import REVIEW, CompactAudit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["inputs", "candidate", "independent", "budget", "plan", "out"]:
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    plan_path = args.plan
    plan = json.loads(plan_path.read_text())
    for path, key in [
        (args.inputs / "manifest.json", "compact_input_manifest_sha256"),
        (args.budget / "results.json", "budget_results_sha256"),
        (args.budget / "geometry.json", "budget_geometry_sha256"),
    ]:
        if REVIEW.sha(path) != plan[key]:
            raise ValueError("Frozen additive diagnostic input changed")
    result = json.loads((args.candidate / "results.json").read_text())
    independent = json.loads((args.independent / "audit.json").read_text())
    if (
        REVIEW.sha(args.candidate / "results.json") != plan["candidate_results_sha256"]
        or REVIEW.sha(args.independent / "audit.json")
        != plan["independent_audit_sha256"]
        or not result["completed"]
        or not result["all_gates_pass"]
        or result.get("solver_failures")
        or result["support"] != "full"
        or len(result["rows"]) != 1345
        or not independent["pass"]
        or independent["support"] != "full"
        or independent["producer_results_sha256"]
        != REVIEW.sha(args.candidate / "results.json")
        or independent["plan_sha256"] != result["plan_sha256"]
    ):
        raise ValueError("Exact complete independently certified candidate required")
    audit = CompactAudit(args.inputs)
    if audit.manifest["source"]["sha256"] != plan["source_sha256"]:
        raise ValueError("Frozen source mismatch")
    geometry = json.loads((args.budget / "geometry.json").read_text())
    if not np.array_equal(audit.tri, geometry["triangles"]) or not np.allclose(
        audit.area, geometry["area_m2"], rtol=1e-12, atol=1e-8
    ):
        raise ValueError("Independent geometry and frozen ledger geometry differ")
    reference = json.loads((args.budget / "results.json").read_text())
    knots, bubbles, hashes = {}, {}, {}
    for path in verified_parts(args.candidate, independent):
        hashes[path.name] = REVIEW.sha(path)
        with np.load(path) as arrays:
            if not np.array_equal(arrays["edges"], audit.edges) or not np.array_equal(
                arrays["triangles"], audit.tri
            ):
                raise ValueError("Coefficient geometry changed")
            for indices, values, target in [
                ("hour_indices", "psi", knots),
                ("interval_indices", "bubble", bubbles),
            ]:
                for index, value in zip(arrays[indices], arrays[values], strict=True):
                    if int(index) in target:
                        raise ValueError("Duplicate coefficient interval")
                    target[int(index)] = value
    if set(knots) != set(range(337)) or set(bubbles) != set(range(336)):
        raise ValueError("Full original coefficient support required")
    s, w = np.polynomial.legendre.leggauss(3)
    s, w = (s + 1) / 2, w / 2
    arrays = {}
    summaries = {}
    for mode in ["float64", "serialized_hi_lo"]:
        hours = {
            k: REVIEW.decode(v) if mode == "serialized_hi_lo" else v
            for k, v in knots.items()
        }
        correction = {
            k: REVIEW.decode(v) if mode == "serialized_hi_lo" else v
            for k, v in bubbles.items()
        }
        volumes = []
        for index in range(336):
            mean = (hours[index] + hours[index + 1]) / 2 + 2 * correction[index] / 3
            q, _ = audit.edge_transport(
                mean, np.arange(len(audit.edges)), audit.left, s
            )
            qr, _ = audit.edge_transport(mean, audit.interior, audit.right, s)
            flux = (np.sum(q * audit.normal[:, None], axis=2) @ w) * audit.sign
            right = (
                np.sum(qr * audit.normal[audit.interior, None], axis=2) @ w
            ) * audit.sign[audit.interior]
            cell = np.bincount(audit.left, weights=flux, minlength=len(audit.tri))
            cell += np.bincount(audit.right, weights=-right, minlength=len(audit.tri))
            volumes.append(cell * 3600)
        volumes = np.asarray(volumes)
        rate = volumes / (3600 * audit.area)
        masks = {}
        for name, indices in geometry["masks"].items():
            selected = np.asarray(indices, int)
            if (
                not np.array_equal(selected, np.unique(selected))
                or selected.min() < 0
                or selected.max() >= len(audit.tri)
            ):
                raise ValueError("Frozen ledger contains an invalid cell subset")
            weight = audit.area[selected]
            rms = float(
                np.sqrt(np.sum(rate[:, selected] ** 2 * weight) / (336 * weight.sum()))
            )
            masks[name] = {
                "cells": len(selected),
                "added_rate_rms_m_s": rms,
                "raw_rms_m_s": reference["branches"]["raw"]["masks"][name][
                    "area_weighted_rms_m_s"
                ],
                "control_rms_m_s": reference["branches"]["control"]["masks"][name][
                    "area_weighted_rms_m_s"
                ],
                "maximum_possible_change_in_raw_rms_m_s": rms,
            }
        summaries[mode] = {
            "max_abs_added_cell_volume_m3": float(abs(volumes).max()),
            "max_abs_added_cell_rate_m_s": float(abs(rate).max()),
            "masks": masks,
        }
        arrays[mode] = volumes
    files = {}
    for first in range(0, 336, 42):
        path = args.out / f"added-cell-volumes-{first:03d}.npz"
        np.savez_compressed(
            path,
            interval_indices=np.arange(first, first + 42),
            **{name: value[first : first + 42] for name, value in arrays.items()},
        )
        files[path.name] = {"sha256": REVIEW.sha(path), "bytes": path.stat().st_size}
    report = {
        "admitted": False,
        "intervals": 336,
        "cells": len(audit.tri),
        "plan_sha256": REVIEW.sha(plan_path),
        "source_sha256": REVIEW.sha(__file__),
        "compact_inputs_sha256": REVIEW.sha(args.inputs / "manifest.json"),
        "candidate_results_sha256": REVIEW.sha(args.candidate / "results.json"),
        "independent_audit_sha256": REVIEW.sha(args.independent / "audit.json"),
        "coefficient_sha256": hashes,
        "budget_results_sha256": REVIEW.sha(args.budget / "results.json"),
        "budget_geometry_sha256": REVIEW.sha(args.budget / "geometry.json"),
        "summaries": summaries,
        "volume_files": files,
        "scope": plan["interpretation"],
    }
    REVIEW.write(args.out / "results.json", report)
    print(json.dumps({"admitted": False, "summaries": summaries}), flush=True)


if __name__ == "__main__":
    main()
