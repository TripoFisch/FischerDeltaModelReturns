"""Replay all original failed conic problems under the frozen working-set method."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import resource
import shutil
import time
from pathlib import Path

import clarabel
import numpy as np
from scipy import sparse

from tools.validation.coastal_flux_e3.method import interpolate_psi, split_float32
from tools.validation.coastal_join_cubic.diagnostics import diagnostics
from tools.validation.coastal_join_cubic.method import Constrained
from tools.validation.coastal_join_cubic.model import Inputs
from tools.validation.coastal_join_cubic.probe import sha, write

from .working_set import solve

INPUTS = CONTROLLER = None


def initialize(root, plan):
    global INPUTS, CONTROLLER
    INPUTS = Inputs(root)
    CONTROLLER = Constrained(INPUTS, plan)


def task(spec):
    previous, output, label, plan = spec
    previous, output = Path(previous), Path(output)
    original = previous / "tasks" / label
    folder = output / "tasks" / label
    folder.mkdir()
    a = np.load(original / "failed-cone.npz")
    matrix = sparse.csc_matrix(
        (a["A_data"], a["A_indices"], a["A_indptr"]), shape=a["A_shape"]
    )
    energy = sparse.csc_matrix(
        (a["P_data"], a["P_indices"], a["P_indptr"]), shape=a["P_shape"]
    )
    settings = clarabel.DefaultSettings()
    settings.verbose, settings.max_threads = False, 1
    settings.max_iter, settings.time_limit = (
        plan["solver"]["maximum_iterations"],
        plan["solver"]["per_solve_seconds"],
    )
    for key in ("tol_gap_abs", "tol_gap_rel", "tol_feas"):
        setattr(settings, key, plan["solver"][key])
    used, began = resource.getrusage(resource.RUSAGE_SELF), time.monotonic()
    old = json.loads((original / "result.json").read_text())
    scale = old["iterations"][0]["coordinate_scale"]
    cones = [clarabel.SecondOrderConeT(int(n)) for n in a["cone_dims"]]
    if plan.get("canonical_tangents"):
        from .canonical import solve_canonical

        states = [
            (INPUTS.fields(old["index"], f), None, 4 * f * (1 - f))
            for f in (0.25, 0.5, 0.75)
        ]
        result = solve_canonical(
            energy,
            a["objective_linear"],
            matrix,
            a["b"],
            cones,
            settings,
            CONTROLLER,
            states,
            scale,
            plan["constraint_generation"]["maximum_rounds"],
        )
    else:
        result = solve(
            energy,
            a["objective_linear"],
            matrix,
            a["b"],
            cones,
            settings,
            plan["constraint_generation"]["maximum_rounds"],
        )
    after = resource.getrusage(resource.RUSAGE_SELF)
    np.savez_compressed(
        folder / "returned.npz",
        x=result.x,
        s=result.s,
        z=result.z,
        returned_free=scale * result.x,
        original_lift=np.load(original / "unaccepted.npz")["original_lift"],
    )
    receipt = {
        "label": label,
        "index": old["index"],
        "original_status": old["status"],
        "original_cone_sha256": sha(original / "failed-cone.npz"),
        "original_result_sha256": sha(original / "result.json"),
        "status": str(result.status),
        "success": result.working_set["accepted"],
        "coordinate_scale": scale,
        "constraint_generation": result.working_set,
        "resources": {
            "elapsed_s": time.monotonic() - began,
            "cpu_s": after.ru_utime + after.ru_stime - used.ru_utime - used.ru_stime,
            "peak_rss_KiB": after.ru_maxrss,
        },
    }
    write(folder / "result.json", receipt)
    return receipt


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("previous", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--canonical", action="store_true")
    a = p.parse_args()
    a.output.mkdir(exist_ok=False)
    (a.output / "tasks").mkdir()
    plan_path = Path(__file__).with_name(
        "canonical-plan.json" if a.canonical else "plan.json"
    )
    plan = json.loads(plan_path.read_text())
    prior = json.loads((a.previous / "results.json").read_text())
    labels = sorted(prior["solver_failures"])
    assert len(labels) == 17 and all(x.startswith("interval-") for x in labels)
    indices = [int(x.split("-")[1]) for x in labels]
    endpoints = {}
    for index in sorted({j for k in indices for j in (k, k + 1)}):
        source = a.previous / "tasks" / f"hour-{index:03d}" / "solution.npz"
        folder = a.output / "tasks" / f"hour-{index:03d}"
        folder.mkdir()
        shutil.copyfile(source, folder / "solution.npz")
        endpoints[str(index)] = sha(source)
    write(
        a.output / "declaration.json",
        {
            "plan": plan,
            "plan_sha256": sha(plan_path),
            "prior_results_sha256": sha(a.previous / "results.json"),
            "source": {
                p.name: sha(p) for p in Path(__file__).parent.iterdir() if p.is_file()
            },
            "failed_intervals": indices,
            "accepted_endpoint_sha256": endpoints,
            "scope": "Original archived conic systems replayed exactly; no new source assembly, no candidate admission.",
        },
    )
    began = time.monotonic()
    receipts = []
    with concurrent.futures.ProcessPoolExecutor(
        max_workers=4,
        initializer=initialize if a.canonical else None,
        initargs=(a.root, plan) if a.canonical else (),
    ) as pool:
        futures = [
            pool.submit(task, (a.previous, a.output, label, plan)) for label in labels
        ]
        for future in concurrent.futures.as_completed(futures):
            receipt = future.result()
            receipts.append(receipt)
            write(a.output / "progress.json", receipts)
            print(
                json.dumps(
                    {
                        "label": receipt["label"],
                        "status": receipt["status"],
                        "success": receipt["success"],
                        "rounds": len(receipt["constraint_generation"]["rounds"]),
                    }
                ),
                flush=True,
            )
    inputs = Inputs(a.root)
    controller = Constrained(inputs, plan)
    rows = []
    for receipt in sorted(receipts, key=lambda x: x["index"]):
        index, label = receipt["index"], receipt["label"]
        returned = np.load(a.output / "tasks" / label / "returned.npz")
        bubble = returned["original_lift"] + controller.free @ returned["returned_free"]
        left = np.load(a.output / "tasks" / f"hour-{index:03d}" / "solution.npz")["psi"]
        right = np.load(a.output / "tasks" / f"hour-{index + 1:03d}" / "solution.npz")[
            "psi"
        ]
        np.savez_compressed(
            a.output / f"{label}-returned.npz", left=left, right=right, bubble=bubble
        )
        if receipt["success"]:
            np.savez_compressed(
                a.output / "tasks" / label / "solution.npz", bubble=bubble
            )
        packed = [
            sum(part.astype(float) for part in split_float32(value))
            for value in (left, right, bubble)
        ]
        row = {
            "label": label,
            "index": index,
            "original_status": receipt["original_status"],
            "new_status": receipt["status"],
            "admitted": False,
            "fractions": [],
        }
        for fraction in (0.25, 0.5, 0.75):
            fields = inputs.fields(index, fraction)
            row["fractions"].append(
                {
                    "fraction": fraction,
                    "float64": diagnostics(
                        inputs, fields, interpolate_psi(left, right, bubble, fraction)
                    ),
                    "serialized_hi_lo": diagnostics(
                        inputs, fields, interpolate_psi(*packed, fraction)
                    ),
                }
            )
        rows.append(row)
    passed = all(x["success"] for x in receipts) and all(
        all(f[mode]["gates"].values())
        for row in rows
        for f in row["fractions"]
        for mode in ("float64", "serialized_hi_lo")
    )
    result = {
        "admitted": False,
        "all_solve_and_physical_checks_pass": passed,
        "plan_sha256": sha(plan_path),
        "tasks": receipts,
        "rows": rows,
        "original_results_sha256": sha(a.previous / "results.json"),
        "elapsed_s": time.monotonic() - began,
        "scope": "Requires independent complete KKT and physical review before fresh uniform development/full construction.",
    }
    write(a.output / "diagnosis.json", result)
    write(a.output / "results.json", result)
    print(
        json.dumps({"passed": passed, "statuses": [x["status"] for x in receipts]}),
        flush=True,
    )


if __name__ == "__main__":
    main()
