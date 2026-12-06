"""Frozen diagnostic cases; actual native trace, no scalar candidate."""
from __future__ import annotations
import argparse
import importlib.util
import json
from pathlib import Path
import sys
import time
import numpy as np

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "gate_coupling_prototype"
sys.path.insert(0, str(PRIOR))
spec = importlib.util.spec_from_file_location("prototype_run", PRIOR / "run.py")
prior = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prior)
from coupling import Column


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def equal_state(a, b):
    return {k: bool(np.array_equal(np.asarray(v), np.asarray(b[k]))) for k, v in a.items()}


def run_case(declaration, control, fine, original, destination):
    destination.mkdir()
    case = json.loads(json.dumps(declaration))
    case.update(dt_s=control["exchange_dt_s"], duration_s=control["duration_s"])
    case["laws"]["courant"] = control["courant"]
    write(destination / "declaration.json", {**case, "diagnostic": control})
    coupled = prior.make(case)
    lengths = case["cell_lengths_m"]
    states = [prior.state(coupled, lengths)]
    reports, traces, trace_exchange, records, failures, parity = [], [], [], [], [], []
    is_replay = control["id"].startswith("replay")
    equal = control["schedule"] != "baseline"
    started = time.monotonic()
    while coupled.time_s < case["duration_s"]:
        start = coupled.time_s
        dt = min(case["dt_s"], case["duration_s"] - start)
        enabled = start < 12000 or start >= 89100
        coupled.block.set_hydraulic_diagnostic(enabled, equal)
        before = coupled.state_hash()
        try:
            if is_replay:
                end_columns = []
                for when in (start, start + dt):
                    found = np.flatnonzero(fine["time_s"] == when)
                    if len(found) != 1:
                        raise ValueError(f"fine reference lacks exact {when}")
                    j = found[0]
                    cols = [Column(area, bed, np.column_stack((fine["basin_volume_m3"][j, p],
                            fine["basin_salt_psum3"][j, p], fine["basin_dye_kg"][j, p])))
                            for p, (area, bed) in enumerate(zip(case["basin_area_m2"], case["basin_bed_m"]))]
                    end_columns.append(cols)
                a, b = end_columns
                substeps, unstable, totals, ports = coupled.block.advance_transport(dt,
                    [c.boundary() for c in a], [c.boundary() for c in b], (0., 0.), (0., 0.),
                    [c.dye().tolist() for c in a], [c.dye().tolist() for c in b])
                coupled.columns = b
                coupled.time_s += dt
                report = {"substeps": substeps, "unstable": unstable, "port_amounts": np.asarray(ports),
                          "iterations": 1, "external_amounts": np.zeros((2, case["layers"], 3))}
            else:
                ext = prior.external_amounts(coupled, case, dt)
                twin = coupled.fork() if control["id"] == "coupled30" and start < 600 else None
                if twin:
                    twin.block.set_hydraulic_diagnostic(False, False)
                report = coupled.step(dt, ext, start_s=start)
                if twin:
                    twin_report = twin.step(dt, ext, start_s=start)
                    fields = equal_state(prior.state(coupled, lengths), prior.state(twin, lengths))
                    fields.update({"report_" + k: bool(np.array_equal(report[k], twin_report[k]))
                                   for k in ("port_amounts", "external_amounts", "coupling_residual", "iterations", "substeps")})
                    parity.append({"start_s": start, "fields": fields})
                    if not all(fields.values()):
                        raise RuntimeError("trace-enabled/default parity failure")
            new_state = prior.state(coupled, lengths)
            if control["id"] == "coupled30":
                j = len(states)
                fields = {k: bool(np.array_equal(v, original[k][j])) for k, v in new_state.items()}
                if not all(fields.values()):
                    failures.append({"kind": "retained_baseline_parity", "time_s": coupled.time_s, "fields": fields})
                    raise RuntimeError("retained baseline parity failure; no later case authorized")
            states.append(new_state)
            reports.append(report)
            if enabled:
                trace = np.asarray(coupled.block.hydraulic_trace())
                if len(trace) != report["substeps"]:
                    raise RuntimeError("trace/substep count mismatch")
                traces.append(trace)
                trace_exchange.extend([len(reports) - 1] * len(trace))
            records.append({"start_s": start, "end_s": coupled.time_s,
                            "substeps": report["substeps"], "iterations": report["iterations"]})
        except BaseException as error:
            failures.append({"start_s": start, "error": repr(error), "before_sha256": before,
                             "after_sha256": coupled.state_hash()})
            break
    arrays = {k: np.array([s[k] for s in states]) for k in states[0]}
    for key in ("port_amounts", "external_amounts", "iterations", "substeps"):
        arrays[key] = np.asarray([r[key] for r in reports])
    if not is_replay:
        arrays["coupling_residual"] = np.asarray([r["coupling_residual"] for r in reports])
    np.savez_compressed(destination / "witness.npz", **arrays)
    np.savez_compressed(destination / "native-trace.npz", rows=np.concatenate(traces) if traces else np.empty((0, 0)),
                        exchange_index=np.asarray(trace_exchange, dtype=int))
    result = {"id": control["id"], "status": "failed" if failures else "completed", "failures": failures,
              "trace_default_parity": parity, "accepted": records, "wall_s": time.monotonic() - started,
              "limits": "prescribed numerical reference columns are not responsive finite-basin budgets" if is_replay else "synthetic responsive finite columns"}
    write(destination / "results.json", result)
    print(json.dumps({k: result[k] for k in ("id", "status", "wall_s")}), flush=True)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("inputs", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--case")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    plan = json.loads((HERE / "plan.json").read_text())
    declaration = json.loads((args.inputs / "declaration.json").read_text())
    fine = np.load(args.inputs / "fine-witness.npz")
    original = np.load(args.inputs / "original-witness.npz")
    controls = [c for c in plan["cases"] if args.case is None or c["id"] == args.case]
    results = []
    for control in controls:
        result = run_case(declaration, control, fine, original, args.output / control["id"])
        results.append({k: result[k] for k in ("id", "status", "wall_s")})
        write(args.output / "results.json", results)
        if result["status"] != "completed":
            raise RuntimeError("case failed; retain evidence and review before continuation")


if __name__ == "__main__":
    main()
