"""Replace only the frozen Python graph solve, retaining its clocks and audit."""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "gate_midpoint_accuracy"
sys.path.insert(0, str(PRIOR))
import controlled
from audit import audit_case
from frozen_midpoint import Graph


def native_trial(graph, eta, velocity, h, boundary, source):
    import fdmr_py
    return fdmr_py.barotropic_midpoint_trial(
        storage_m2=graph.storage.tolist(), area_m2=graph.area.tolist(),
        distance_m=graph.distance.tolist(), depth_m=graph.depth.tolist(),
        edges=graph.edges.tolist(), external_nodes=graph.external_nodes,
        gravity=graph.gravity, eta_m=np.asarray(eta).tolist(),
        velocity_ms=np.asarray(velocity).tolist(), step_s=h,
        boundary_head_m=np.asarray(boundary).tolist(), source_m3s=np.asarray(source).tolist(),
        solver_tolerance=1e-15, solver_iterations=1024)


class NativeGraph(Graph):
    def midpoint(self, eta, velocity, h, boundary=None, source=None):
        boundary = np.zeros(self.external_nodes) if boundary is None else boundary
        source = np.zeros_like(self.storage) if source is None else source
        trial = native_trial(self, eta, velocity, h, boundary, source)
        return (np.asarray(trial["eta_m"]), np.asarray(trial["velocity_ms"]),
                np.asarray(trial["face_amount_m3"]), trial["backward_error"])


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def check_trial(graph, eta, u, h, head, source):
    expected = graph.midpoint(eta, u, h, head, source)
    result = native_trial(graph, eta, u, h, head, source)
    e, v, amount = [np.asarray(result[k]) for k in ("eta_m", "velocity_ms", "face_amount_m3")]
    middle = (eta + e) / 2
    external = graph.external.T @ amount
    energy = lambda e, v: .5 * (graph.gravity * np.dot(graph.storage, e * e) + np.dot(graph.area * graph.distance, v * v))
    boundary_work = -graph.gravity * np.dot(external, head)
    source_work = graph.gravity * np.dot(middle, h * source)
    matrix = np.diag(graph.storage) + h*h*graph.gravity/4 * graph.stiffness
    rhs = graph.storage * eta + h/2 * (graph.internal.T @ (graph.area * u) + source)
    rhs -= h*h*graph.gravity/4 * (graph.internal.T @ (graph.area/graph.distance * (graph.external @ head)))
    backward = np.linalg.norm(matrix @ middle - rhs, np.inf) / max(
        np.linalg.norm(matrix, np.inf) * np.linalg.norm(middle, np.inf) + np.linalg.norm(rhs, np.inf), np.finfo(float).tiny)
    checks = {"eta_m": expected[0], "velocity_ms": expected[1], "face_amount_m3": expected[2],
              "midpoint_eta_m": middle, "source_amount_m3": h * source, "external_amount_m3": external,
              "boundary_work": boundary_work, "source_work": source_work,
              "energy_before": energy(eta, u), "energy_after": energy(e, v),
              "water_residual": np.max(np.abs(graph.storage * (e - eta) - graph.internal.T @ amount - h * source)),
              "momentum_residual": np.max(np.abs(v - u + h * graph.gravity/graph.distance * (graph.internal @ middle + graph.external @ head)))}
    errors = {}
    for key, wanted in checks.items():
        actual = np.asarray(result[key])
        errors[key] = float(np.max(np.abs(actual - wanted), initial=0))
        if actual.shape != np.asarray(wanted).shape or not np.allclose(actual, wanted, rtol=1e-9, atol=1e-10):
            raise AssertionError((h, key, errors[key]))
    if not (0 <= result["backward_error"] <= 1e-15 and backward <= 1.05e-15
            and abs(backward - result["backward_error"]) <= 1e-15):
        raise AssertionError("independent original-matrix backward residual differs")
    residual = energy(e, v) - energy(eta, u) - boundary_work - source_work
    if abs(residual) > 1e-10 + 1e-9 * max(abs(boundary_work + source_work), energy(eta, u)):
        raise AssertionError("independent energy/work closure failed")
    return {"errors": errors, "independent_energy_work_residual": float(residual),
            "independent_backward_error": float(backward), "native": result, "passed": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--inputs", type=Path, default=PRIOR / "inputs")
    parser.add_argument("--mode", choices=["trial", "adaptive"], required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    mapping = json.loads((args.inputs / "mapping.json").read_text())
    records, failures = [], []
    deadline = time.time() + 7000
    for item in mapping["unique_inputs"]:
        path = args.inputs / (item["id"] + ".npz")
        if hashlib.sha256(path.read_bytes()).hexdigest() != item["npz_sha256"]:
            raise ValueError("frozen input hash differs")
        with np.load(path) as data:
            inputs = {key: data[key] for key in data.files}
        eta, u, outputs = [inputs[k] for k in ("eta_initial_m", "velocity_initial_ms", "output_time_s")]
        dec = item["declaration"]
        graph = Graph(*[np.array(dec[k]) for k in ("storage_m2", "area_m2", "distance_m", "edges", "depth_m")],
                      dec["external_nodes"], dec["gravity"])
        if args.mode == "trial":
            for h in (0.001, 0.0625, 0.125, 0.5, 1.0):
                head, source = controlled.forcing(dec, h / 2)
                try:
                    row = {"id": item["id"], "step_s": h, **check_trial(graph, eta, u, h, head, source)}
                except Exception as error:  # noqa: BLE001 -- retain each refused declaration, fail the complete run below
                    row = {"id": item["id"], "step_s": h, "passed": False,
                           "error": type(error).__name__ + ": " + str(error)}
                    failures.append(row)
                records.append(row)
        else:
            controlled.Graph = NativeGraph
            folder = args.output / (item["id"] + "--adaptive")
            folder.mkdir()
            arrays, result = controlled.integrate(dec, (eta, u), outputs, "adaptive", deadline=deadline,
                                                  byte_allowance=200_000_000)
            result.update(id=folder.name, source_ids=item["source_ids"], intentional_cap=False)
            write(folder / "declaration.json", {**item, "method": "adaptive"})
            write(folder / "results.json", result)
            np.savez_compressed(folder / "witness.npz", **arrays)
            try:
                audited = audit_case(folder, expected_input=inputs)
                audited["passed"] = all(audited["checks"].values())
            except Exception as error:  # noqa: BLE001 -- audit failure is retained and makes the complete run fail
                audited = {"id": item["id"], "passed": False, "error": type(error).__name__ + ": " + str(error)}
            if not audited["passed"]:
                failures.append(audited)
            records.append(audited)
        write(args.output / "results.json", {"mode": args.mode, "records": records, "failures": failures})
        print(json.dumps({"id": item["id"], "mode": args.mode, "records": len(records)}), flush=True)
    expected_count = len(mapping["unique_inputs"]) * (5 if args.mode == "trial" else 1)
    if failures or len(records) != expected_count:
        raise SystemExit("Native pure comparison has failures; all completed records retained")


if __name__ == "__main__":
    main()
