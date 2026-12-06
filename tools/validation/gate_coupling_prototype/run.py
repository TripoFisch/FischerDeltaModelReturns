"""Run every frozen synthetic case; keep failed cases and full owner inventories."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import time

import numpy as np

from coupling import Column, CoupledColumns


HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def declarations(plan):
    for family in plan["cases"]:
        for layers in family["layers"]:
            for dt in family["dt_s"]:
                declaration = {**family, "layers": layers, "dt_s": dt,
                               "classification": plan["classification"],
                               "tol": {k: v * family.get("tolerance_multiplier", 1)
                                       for k, v in plan["tol"].items()},
                               "geometry": plan["geometry"], "laws": dict(plan["laws"]),
                               "forcing": plan["forcing"], "iteration": plan["iteration"]}
                declaration["laws"]["exchange"] = family.get("exchange_ms", 0.0)
                dx = family.get("dx_m", plan["geometry"]["default_dx_m"])
                nc = round(plan["geometry"]["length_m"] / dx)
                declaration["cell_lengths_m"] = [plan["geometry"]["length_m"] / nc] * nc
                declaration["basin_area_m2"] = plan["geometry"]["basin_area_m2"]
                declaration["basin_bed_m"] = [-plan["geometry"]["depth_m"]] * 2
                declaration["counterflow_threshold_m3s"] = 1e-6
                declaration["id"] = f"{family['family']}-l{layers}-dt{dt}"
                yield declaration


def profiles(case):
    n = case["layers"]
    f = (np.arange(n) + 0.5) / n
    if case["family"] == "density_exchange":
        bay = 18 + 12 * f
        coast = 30 + 3 * f
    elif case["family"] == "still_stratified":
        bay = coast = 20 + 12 * f
    else:
        bay = coast = np.full(n, 30.0)
    return bay, coast


def make(case):
    import fdmr_py
    n = case["layers"]
    g = case["geometry"]
    depth, width = g["depth_m"], g["width_m"]
    lengths = case["cell_lengths_m"]
    nc = len(lengths)
    cells = [([-depth, 10.0], [width, width], [width, width + 2 * (depth + 10)], dx)
             for dx in lengths]
    # Face order is west port, interior faces, east port; positive runs east.
    faces = [(-1, 0, lengths[0] / 2, 90.0, -1, 1)]
    faces.extend((i - 1, i, 0.5 * (lengths[i-1] + lengths[i]), 90.0, i-1, i+1)
                 for i in range(1, nc))
    faces.append((nc - 1, -2, lengths[-1] / 2, 90.0, nc - 1, -1))
    block = fdmr_py.Layered(cells, faces, 2, layers=n, temperature=10.0, **case["laws"])
    bay, coast = profiles(case)
    gate_salt = 0.5 * (bay + coast)
    interfaces = (-depth * np.arange(1, n) / n).tolist()
    block.set_still(0.0, interfaces, gate_salt.tolist())
    constant = case.get("constant_tracer_kgm3", 0.0)
    columns = []
    for area, sal in zip(case["basin_area_m2"], (bay, coast), strict=True):
        volume = np.full(n, area * depth / n)
        columns.append(Column(area, -depth, np.column_stack((volume, volume * sal, volume * constant))))
    tracer = np.full((nc, n), constant)
    if case.get("release_kg"):
        # Represent the same physical 10m slab on each layer grid. A one-layer
        # control necessarily mixes that initial mass over its whole depth.
        top = depth * np.arange(n) / n
        bottom = depth * np.arange(1, n + 1) / n
        lo, hi = (depth - 10, depth) if case["family"] == "tide_bottom" else (0, 10)
        overlap = np.maximum(0, np.minimum(bottom, hi) - np.maximum(top, lo))
        at = (np.arange(nc) + 0.5) / nc
        support = (at >= 0.375) & (at < 0.625)
        held = np.array(lengths)[:, None] * width * depth / n
        mass = support[:, None] * np.array(lengths)[:, None] * width * overlap
        mass *= case["release_kg"] / mass.sum()
        tracer = mass / held
    block.set_tracer(tracer.tolist())
    return CoupledColumns(block, columns, port_ids=[0, 1], tol=case["tol"],
                          max_iter=case["iteration"]["max_iter"], relax=case["iteration"]["relax"])


def external_amounts(coupled, case, dt):
    ext = np.zeros((2, case["layers"], 3))
    if not case["family"].startswith("tide"):
        return ext
    forcing = case["forcing"]
    omega = 2 * math.pi / forcing["period_s"]
    t = coupled.time_s
    dv = case["basin_area_m2"][1] * forcing["tidal_amplitude_m"] * (
        math.sin(omega * (t + dt)) - math.sin(omega * t))
    donor = coupled.columns[1].inventory[0]
    sal = 30.0 if dv >= 0 else donor[1] / donor[0]
    dye = case.get("constant_tracer_kgm3", 0.0) if dv >= 0 else donor[2] / donor[0]
    ext[1, 0] = (dv, dv * sal, dv * dye)
    return ext


def state(coupled, lengths):
    basin = np.array([c.inventory for c in coupled.columns])
    gate_volume = np.asarray(coupled.block.areas()) * np.asarray(lengths)[:, None]
    return {"time_s": coupled.time_s, "basin_volume_m3": basin[:, :, 0],
            "basin_salt_psum3": basin[:, :, 1], "basin_dye_kg": basin[:, :, 2],
            "gate_volume_m3": gate_volume, "gate_salt_psum3": np.asarray(coupled.block.salt_mass()),
            "gate_dye_kg": np.asarray(coupled.block.tracer_mass()),
            "native_totals": coupled.native_totals(),
            "gate_face_velocity_ms": np.asarray(coupled.block.velocities()),
            "gate_face_flow_m3s": np.asarray(coupled.block.flows())}


def failure_record(coupled, before, error, **extra):
    return {"state_before_sha256": before, "state_after_sha256": coupled.state_hash(),
            "error": type(error).__name__ + ": " + str(error), **extra}


def run_case(case, destination):
    destination.mkdir()
    write_json(destination / "declaration.json", case)
    coupled = make(case)
    trace = [state(coupled, case["cell_lengths_m"])]
    steps, accepted, rejected = [], [], []
    checkpoints, checkpoint_records = {}, []
    previous_net = 0.0
    interrupted = None
    start_cpu = time.process_time()
    duration = case["duration_s"]
    while coupled.time_s < duration:
        dt = min(case["dt_s"], duration - coupled.time_s)
        before = coupled.state_hash()
        try:
            report = coupled.step(dt, external_amounts(coupled, case, dt), start_s=coupled.time_s)
        except BaseException as error:
            rejected.append(failure_record(coupled, before, error, start_s=coupled.time_s, dt_s=dt))
            if isinstance(error, (KeyboardInterrupt, SystemExit)):
                interrupted = error
            break
        accepted.append({"start_s": coupled.time_s - dt, "end_s": coupled.time_s,
                         "iterations": report["iterations"], "substeps": report["substeps"],
                         "guess_retractions": report.get("guess_retractions", 0),
                         "safeguards": report.get("safeguards", [])})
        steps.append(report)
        trace.append(state(coupled, case["cell_lengths_m"]))
        # Fixed moving-time checkpoint plus first observed net-flow reversal.
        # The latter brackets reversal within one exchange step; no fit/lag.
        if case["id"] == "tide_top-l4-dt60":
            velocity_norm = float(np.max(np.abs(trace[-1]["gate_face_velocity_ms"])))
            current_net = float(trace[-1]["gate_face_flow_m3s"][-1].sum())
            selected = []
            if "moving" not in checkpoints and coupled.time_s >= duration / 4 and velocity_norm > 1e-9:
                selected.append("moving")
            if "reversal" not in checkpoints and previous_net * current_net < 0 and min(abs(previous_net), abs(current_net)) > 1e-6:
                selected.append("reversal")
            for name in selected:
                checkpoints[name] = coupled.fork()
                checkpoint_records.append({"name": name, "time_s": coupled.time_s,
                                           "velocity_norm": velocity_norm,
                                           "net_q_before": previous_net, "net_q_after": current_net})
            previous_net = current_net
    arrays = {key: np.array([s[key] for s in trace]) for key in trace[0]}
    shapes = {"port_amounts": (2, case["layers"], 6), "external_amounts": (2, case["layers"], 3),
              "coupling_residual": (4,), "iterations": (), "substeps": (), "guess_retractions": ()}
    for key, shape in shapes.items():
        dtype = int if key in ("iterations", "substeps", "guess_retractions") else float
        arrays[key] = np.array([s.get(key, 0) if key == "guess_retractions" else s[key] for s in steps], dtype=dtype).reshape((len(steps), *shape))
    np.savez_compressed(destination / "witness.npz", **arrays)
    if checkpoints and not rejected:
        continuous, resumed = {}, {}
        for name, checkpoint in checkpoints.items():
            while checkpoint.time_s < duration:
                dt = min(case["dt_s"], duration - checkpoint.time_s)
                checkpoint.step(dt, external_amounts(checkpoint, case, dt), start_s=checkpoint.time_s)
            continuous.update({name + "_" + k: v for k, v in state(coupled, case["cell_lengths_m"]).items()})
            resumed.update({name + "_" + k: v for k, v in state(checkpoint, case["cell_lengths_m"]).items()})
        np.savez_compressed(destination / "checkpoint-continuous.npz", **continuous)
        np.savez_compressed(destination / "checkpoint-resumed.npz", **resumed)
        write_json(destination / "checkpoints.json", {"expected": ["moving", "reversal"], "records": checkpoint_records})
    port = arrays["port_amounts"]
    # These are gross crossings, not unique exported or returned parcel counts.
    summary = {"final_dye_kg": {"bay": float(arrays["basin_dye_kg"][-1, 0].sum()),
                               "gate": float(arrays["gate_dye_kg"][-1].sum()),
                               "coast": float(arrays["basin_dye_kg"][-1, 1].sum())},
               "gross_coast_dye_out_kg": float(port[:, 1, :, 5].sum()),
               "gross_coast_dye_in_kg": float(port[:, 1, :, 4].sum()),
               "max_iterations": max((s["iterations"] for s in steps), default=0),
               "boundary_guess_retractions": int(arrays["guess_retractions"].sum()),
               "max_coupling_residual": arrays["coupling_residual"].max(axis=0).tolist() if steps else [0.0] * 4,
               "simultaneous_counterflow_samples": int(np.sum(np.any(
                   (arrays["gate_face_flow_m3s"].min(axis=2) < -case["counterflow_threshold_m3s"])
                   & (arrays["gate_face_flow_m3s"].max(axis=2) > case["counterflow_threshold_m3s"]), axis=1)))}
    result = {"id": case["id"], "status": "failed" if rejected else "completed",
              "accepted": accepted, "rejected": rejected, "summary": summary,
              "cpu_s": time.process_time() - start_cpu}
    write_json(destination / "results.json", result)
    if interrupted is not None:
        raise interrupted
    return {"path": case["id"], "status": result["status"],
            "witness_sha256": digest(destination / "witness.npz"),
            "declaration_sha256": digest(destination / "declaration.json"),
            "results_sha256": digest(destination / "results.json"), "summary": summary}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--plan", type=Path, default=HERE / "plan.json",
                        help="explicit predeclared follow-up; original plan remains immutable")
    parser.add_argument("--case", help="one predeclared case for a logged smoke test")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text())
    args.output.mkdir(exist_ok=False, parents=True)
    cases = [c for c in declarations(plan) if args.case is None or c["id"] == args.case]
    if not cases:
        raise ValueError("case is not in frozen plan")
    result = {"schema": 1, "plan_sha256": digest(args.plan), "classification": plan["classification"], "cases": []}
    for case in cases:
        row = run_case(case, args.output / case["id"])
        result["cases"].append(row)
        write_json(args.output / "results.json", result)
        print(json.dumps({"case": case["id"], "status": row["status"], "summary": row["summary"]}), flush=True)


if __name__ == "__main__":
    main()
