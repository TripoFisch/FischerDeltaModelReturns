"""Frozen development/full gate sequence for one globally constrained carrier."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import math
import os
import resource
import time
from pathlib import Path

import clarabel
import numpy as np

from tools.validation.coastal_flux_e3.method import interpolate_psi, split_float32

from .diagnostics import diagnostics
from .method import Constrained
from .model import Inputs

HERE = Path(__file__).resolve().parent
INPUTS = CONTROLLER = OUT = None


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, data):
    def portable(value):
        if isinstance(value, np.generic):
            value = value.item()
        if isinstance(value, float) and not math.isfinite(value):
            return {"nonfinite_solver_diagnostic": repr(value)}
        if isinstance(value, dict):
            return {key: portable(item) for key, item in value.items()}
        if isinstance(value, list):
            return [portable(item) for item in value]
        return value
    Path(path).write_text(json.dumps(portable(data), indent=2, allow_nan=False)+"\n")


def initialize(root, output, plan, inputs_factory=Inputs, controller_factory=Constrained):
    global INPUTS, CONTROLLER, OUT
    INPUTS, OUT = inputs_factory(root), Path(output)
    CONTROLLER = controller_factory(INPUTS, plan)


def task(spec):
    kind, index = spec
    i, c, m = INPUTS, CONTROLLER, INPUTS.model
    label = f"{kind}-{index:03d}"
    folder = OUT/"tasks"/label
    folder.mkdir()
    started, used = time.monotonic(), resource.getrusage(resource.RUSAGE_SELF)
    if kind == "hour":
        fields = i.fields(index)
        lift = m.solve(*i.forcing_moments(fields))
        states, objective = [(fields, lift, 1.)], lift
    else:
        left = np.load(OUT/"tasks"/f"hour-{index:03d}"/"solution.npz")["psi"]
        right = np.load(OUT/"tasks"/f"hour-{index+1:03d}"/"solution.npz")["psi"]
        middle = m.solve(*i.forcing_moments(i.fields(index, .5)))
        lift = middle-.5*(left+right)
        states = [(i.fields(index, a), interpolate_psi(left, right, lift, a), 4*a*(1-a)) for a in (.25, .5, .75)]
        objective = middle

    def failed(matrix, rhs, energy, linear, cones, result):
        np.savez_compressed(folder/"failed-cone.npz", A_data=matrix.data, A_indices=matrix.indices,
            A_indptr=matrix.indptr, A_shape=matrix.shape, b=rhs, P_data=energy.data,
            P_indices=energy.indices, P_indptr=energy.indptr, P_shape=energy.shape, objective_linear=linear,
            cone_dims=[cone.dim for cone in cones], x=result.x, z=result.z, s=result.s)

    value, receipt = c.solve(states, objective, failed)
    receipt.update(kind=kind, index=index, label=label, process_id=os.getpid())
    if receipt["success"]:
        psi = lift+c.free@value
        np.savez_compressed(folder/"solution.npz", **({"psi": psi} if kind == "hour" else {"bubble": psi}))
    else:
        np.savez_compressed(folder/"unaccepted.npz", original_lift=lift, returned_free=value)
    after = resource.getrusage(resource.RUSAGE_SELF)
    receipt["resources"] = {"elapsed_s": time.monotonic()-started,
        "cpu_s": after.ru_utime+after.ru_stime-used.ru_utime-used.ru_stime,
        "worker_peak_rss_KiB": after.ru_maxrss}
    write(folder/"result.json", receipt)
    return receipt


def main(plan_filename="plan.json", inputs_factory=Inputs, controller_factory=Constrained, diagnose=diagnostics):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--development-receipt", type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out/"tasks").mkdir()
    plan_path = HERE/plan_filename
    plan = json.loads(plan_path.read_text())
    support = "full" if args.development_receipt else "development"
    if support == "full":
        previous = json.loads(args.development_receipt.read_text())
        if not previous["all_gates_pass"] or not previous.get("independent_continuous_pass") or previous["plan_sha256"] != sha(plan_path):
            raise ValueError("Full cohort requires original16 gates and independent continuous audit")
    declaration = {"plan": plan, "plan_sha256": sha(plan_path), "support": support,
        "development_receipt_sha256": sha(args.development_receipt) if args.development_receipt else None,
        "solver_version": clarabel.__version__, "sources": {p.name: sha(p) for p in HERE.glob("*") if p.is_file()},
        "inherited": {str(p.relative_to(HERE.parent)): sha(p) for name in ("coastal_flux_e3", "coastal_flux_e4", "coastal_join_constraints")
                      for p in (HERE.parent/name).glob("*") if p.is_file()}}
    if plan.get("constraint_generation"):
        declaration["numerical_repair_sources"] = {
            p.name: sha(p) for p in (HERE/"numerical_repair").iterdir() if p.is_file()}
    write(out/"declaration.json", declaration)
    started = time.monotonic()
    result = {"completed": False, "support": support, "plan_sha256": declaration["plan_sha256"],
        "all_gates_pass": False, "independent_continuous_pass": False, "native_candidate_eligible": False,
        "promotion_forbidden": True, "solver_failures": [], "rows": [], "tasks": []}
    try:
        intervals = list(range(336)) if support == "full" else plan["development"]["interval_indices"]
        knots = list(range(337)) if support == "full" else plan["development"]["hour_indices"]
        needed = sorted(set(knots+intervals+[index+1 for index in intervals]))
        with concurrent.futures.ProcessPoolExecutor(max_workers=4, initializer=initialize,
                initargs=(str(args.root.resolve()), str(out), plan, inputs_factory, controller_factory)) as pool:
            for batch in ([('hour', index) for index in needed], [('interval', index) for index in intervals]):
                if result["solver_failures"]:
                    break
                for future in concurrent.futures.as_completed([pool.submit(task, spec) for spec in batch]):
                    receipt = future.result()
                    result["tasks"].append(receipt)
                    if not receipt["success"]:
                        result["solver_failures"].append(receipt["label"])
                    write(out/"progress.json", result)
                    print(json.dumps({"completed": receipt["label"], "success": receipt["success"], "status": receipt["status"], "resources": receipt["resources"]}), flush=True)
        if result["solver_failures"]:
            result["completed"] = True
            result["decision"] = "Construction failed or numerical status unresolved; no later stages admitted."
            return
        inputs = inputs_factory(args.root)
        model = inputs.model
        cache = {index: np.load(out/"tasks"/f"hour-{index:03d}"/"solution.npz")["psi"] for index in needed}
        bubbles = {index: np.load(out/"tasks"/f"interval-{index:03d}"/"solution.npz")["bubble"] for index in intervals}

        def record(index, fraction, psi, decoded, label):
            fields = inputs.fields(index, fraction)
            row = {"label": label, "hour_index": index, "fraction": fraction,
                   "time": float(inputs.times[index]+fraction*3600)}
            for name, values in (("float64", psi), ("serialized_hi_lo", decoded)):
                row[name] = diagnose(inputs, fields, values)
            result["rows"].append(row)

        def decoded(values):
            return sum(part.astype(float) for part in split_float32(values))

        for index in knots:
            record(index, 0., cache[index], decoded(cache[index]), f"hour_{index}")
        for index in intervals:
            parts = cache[index], cache[index+1], bubbles[index]
            packed = [decoded(part) for part in parts]
            for fraction in (.25, .5, .75):
                record(index, fraction, interpolate_psi(*parts, fraction), interpolate_psi(*packed, fraction), f"interval_{index}_{fraction}")
        for first in range(0, len(needed), 42):
            selected = needed[first:first+42]
            np.savez_compressed(out/f"coefficients-{first:03d}.npz", edges=model.edges, triangles=model.tri, representation="P3-Bernstein", vertex_count=model.n, local_order="300,030,003,210,120,021,012,102,201,111", hour_indices=selected,
                psi=np.array([cache[index] for index in selected]), interval_indices=[k for k in selected if k in bubbles],
                bubble=np.array([bubbles[k] for k in selected if k in bubbles]))
        result.update(completed=True, points=len(result["rows"]), input_sha256=sha(inputs.path),
            geometry_sha256={"bay": sha(inputs.geo_path), "coast": sha(inputs.coast_geo_path)},
            all_gates_pass=all(all(row[mode]["gates"].values()) for row in result["rows"] for mode in ("float64", "serialized_hi_lo")),
            gate_failures={name: sum(not row["serialized_hi_lo"]["gates"][name] for row in result["rows"]) for name in result["rows"][0]["serialized_hi_lo"]["gates"]})
        result["decision"] = "Await independent continuous validation; no native or observation admission yet." if result["all_gates_pass"] else "Rejected by unchanged physical gates."
    except BaseException as error:
        result["error"] = repr(error)
        raise
    finally:
        result["elapsed_s"] = time.monotonic()-started
        write(out/"results.json", result)
        print(json.dumps({k: v for k, v in result.items() if k not in ("rows", "tasks")}), flush=True)


if __name__ == "__main__":
    main()
