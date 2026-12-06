"""Independent, read-only inventory audit of the synthetic Gate coupling witness.

No coupling or native-solver imports. The audit uses raw inventories and accepted
amounts, not producer residuals or concentrations reconstructed from dry cells.
Run against one case directory or a package whose results.json lists its cases.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


ABS_TOL = 1e-7
REL_TOL = 1e-10
QUANTITIES = ("volume_m3", "salt_psum3", "dye_kg")
COUPLING = ("level_m", "interface_m", "salinity_psu", "dye_kgm3")


class AuditError(ValueError):
    """Malformed evidence, distinct from a well-formed numerical failure."""


def require(condition, message):
    if not condition:
        raise AuditError(message)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_json(path):
    with Path(path).open(encoding="utf-8") as stream:
        return json.load(stream)


def finite_array(value, name, shape=None):
    array = np.asarray(value)
    require(array.dtype.kind in "iuf", f"{name}: numeric array required")
    if shape is not None:
        require(array.shape == shape, f"{name}: shape {array.shape}, expected {shape}")
    require(np.isfinite(array).all(), f"{name}: nonfinite value")
    return array.astype(float, copy=False)


class Checks:
    def __init__(self):
        self.count = 0
        self.metrics = {}
        self.failures = []

    def within(self, name, residual, allowed):
        errors = np.abs(np.asarray(residual, dtype=float))
        limits = np.broadcast_to(np.asarray(allowed, dtype=float), errors.shape)
        require(np.isfinite(errors).all() and np.isfinite(limits).all(),
                f"{name}: nonfinite audit arithmetic")
        self.count += errors.size
        if not errors.size:
            self.metrics[name] = {"comparisons": 0, "max_abs_residual": 0.0,
                                  "allowed_at_max": 0.0, "max_excess": 0.0,
                                  "index_at_max": []}
            return
        index = np.unravel_index(int(np.argmax(errors)), errors.shape)
        excess = errors - limits
        self.metrics[name] = {
            "comparisons": int(errors.size),
            "max_abs_residual": float(errors[index]),
            "allowed_at_max": float(limits[index]),
            "max_excess": float(max(0.0, np.max(excess))),
            "index_at_max": [int(i) for i in index],
        }
        if np.any(excess > 0):
            bad = np.unravel_index(int(np.argmax(excess)), errors.shape)
            self.failures.append({"check": name, "index": [int(i) for i in bad],
                                  "residual": float(errors[bad]),
                                  "allowed": float(limits[bad])})

    def inventory(self, name, before, after, change, throughput):
        scale = np.maximum(np.maximum(np.abs(before), np.abs(after)), throughput)
        self.within(name, after - before - change, ABS_TOL + REL_TOL * scale)


def audit_case(directory):
    directory = Path(directory).resolve()
    declaration = read_json(directory / "declaration.json")
    result = read_json(directory / "results.json")
    classification = declaration.get("classification")
    require(isinstance(classification, str) and
            (classification == "synthetic" or classification.startswith("synthetic ")),
            "classification must explicitly be synthetic")
    layers = declaration.get("layers")
    require(isinstance(layers, int) and not isinstance(layers, bool) and layers > 0,
            "layers must be a positive integer")
    lengths = finite_array(declaration["cell_lengths_m"], "cell_lengths_m")
    require(lengths.ndim == 1 and lengths.size > 0 and np.all(lengths > 0),
            "cell_lengths_m must be a nonempty positive vector")
    area = finite_array(declaration["basin_area_m2"], "basin_area_m2", (2,))
    finite_array(declaration["basin_bed_m"], "basin_bed_m", (2,))
    require(np.all(area > 0), "basin_area_m2 must be positive")
    tolerances = finite_array([declaration["tol"][key] for key in COUPLING],
                              "coupling tolerances", (4,))
    require(np.all(tolerances >= 0), "coupling tolerances must be nonnegative")
    with np.load(directory / "witness.npz", allow_pickle=False) as source:
        data = {key: source[key] for key in source.files}
    time = finite_array(data["time_s"], "time_s")
    require(time.ndim == 1 and len(time) >= 1, "time_s needs an initial state")
    require(np.all(np.diff(time) > 0), "time_s must increase strictly")
    duration, exchange_dt = finite_array(
        [declaration["duration_s"], declaration["dt_s"]], "duration and exchange step", (2,))
    require(duration > 0 and exchange_dt > 0, "duration_s and dt_s must be positive")
    clock_tolerance = 1e-9 + 1e-12 * max(duration, exchange_dt)
    elapsed = time[-1] - time[0]
    require(elapsed <= duration + clock_tolerance, "witness exceeds declared horizon")
    require(np.all(np.diff(time) <= exchange_dt + clock_tolerance),
            "accepted timestep exceeds declared dt_s")
    steps, cells = len(time) - 1, len(lengths)
    gate_shape, basin_shape = (steps + 1, cells, layers), (steps + 1, 2, layers)
    gate, basin = [], []
    for quantity in QUANTITIES:
        gate.append(finite_array(data[f"gate_{quantity}"], f"gate_{quantity}", gate_shape))
        basin.append(finite_array(data[f"basin_{quantity}"], f"basin_{quantity}", basin_shape))
    ports = finite_array(data["port_amounts"], "port_amounts", (steps, 2, layers, 6))
    external = finite_array(data["external_amounts"], "external_amounts", (steps, 2, layers, 3))
    native = finite_array(data["native_totals"], "native_totals", (steps + 1, 3))
    flow = finite_array(data["gate_face_flow_m3s"], "gate_face_flow_m3s")
    require(flow.ndim == 3 and flow.shape[0] == steps + 1 and flow.shape[2] == layers
            and flow.shape[1] > 0, "gate_face_flow_m3s: expected [T+1,F,L], F>0")
    velocity = finite_array(data["gate_face_velocity_ms"], "gate_face_velocity_ms", flow.shape)
    residual = finite_array(data["coupling_residual"], "coupling_residual", (steps, 4))
    require(np.all(residual >= 0), "coupling_residual must contain nonnegative magnitudes")
    for key in ("iterations", "substeps"):
        values = finite_array(data[key], key, (steps,))
        require(np.all(values > 0) and np.all(values == np.floor(values)),
                f"{key}: accepted steps need positive integers")
    retractions = None
    if "guess_retractions" in data:
        retractions = finite_array(data["guess_retractions"], "guess_retractions", (steps,))
        require(np.all(retractions >= 0) and np.all(retractions == np.floor(retractions)),
                "guess_retractions: nonnegative integers required")
    for name, values in [(f"gate_{q}", a) for q, a in zip(QUANTITIES, gate)] + [
            (f"basin_{q}", a) for q, a in zip(QUANTITIES, basin)] + [
            ("port_amounts", ports), ("native_totals", native)]:
        require(np.all(values >= 0), f"{name}: negative inventory or gross transfer")
    require(result.get("status") in {"completed", "truncated", "failed"},
            "case status must be completed, truncated or failed")
    if result["status"] == "completed":
        require(abs(elapsed - duration) <= clock_tolerance,
                "completed case did not reach its declared horizon")
    require(isinstance(result.get("accepted"), list) and len(result["accepted"]) == steps,
            "accepted record count must equal witness T")
    for i, record in enumerate(result["accepted"]):
        require(isinstance(record, dict), "accepted record must be an object")
        endpoints = finite_array([record["start_s"], record["end_s"]], "accepted record times", (2,))
        require(np.all(np.abs(endpoints - time[i:i + 2]) <= clock_tolerance),
                "accepted record times differ from witness")
        for key in ("iterations", "substeps"):
            require(record[key] == data[key][i], f"accepted record {key} differs from witness")
        if retractions is not None or "guess_retractions" in record or "safeguards" in record:
            require(retractions is not None, "accepted retractions need a witness array")
            count = finite_array(record["guess_retractions"], "accepted guess_retractions", ())
            require(count == retractions[i], "accepted guess_retractions differs from witness")
            if "safeguards" in record:
                safeguards = record["safeguards"]
                require(isinstance(safeguards, list), "safeguards must be a list")
                changed = 0
                for entry in safeguards:
                    require(isinstance(entry, dict), "safeguard must be an object")
                    previous, new = finite_array(
                        [entry["previous_guess"], entry["new_guess"]], "safeguard guesses", (2,))
                    require(previous >= 0 and new >= 0, "safeguard guesses must be nonnegative")
                    changed += int(previous != new)
                # Trial details are producer-reported metadata, not independent
                # reconstruction of rejected native states or their transfers.
                require(changed == retractions[i], "safeguard changes differ from guess_retractions")
    require(isinstance(result.get("rejected"), list), "rejected records must be a list")
    if result["status"] != "completed":
        require(result["rejected"] or result.get("failure_status"),
                "incomplete case must retain its failure status")
    for record in result["rejected"]:
        before, after = record.get("state_before_sha256"), record.get("state_after_sha256")
        require(isinstance(before, str) and len(before) == 64
                and all(c in "0123456789abcdef" for c in before),
                "rejected record needs a valid pre-trial state SHA256")
        require(before == after, "rejected trial changed state (rollback hashes differ)")
    check = Checks()
    for k, name in enumerate(COUPLING):
        check.within(f"coupling_{name}", residual[:, k], tolerances[k])
    for j, quantity in enumerate(QUANTITIES):
        g = gate[j].sum(axis=(1, 2))
        b = basin[j]
        incoming, outgoing = ports[..., 2 * j], ports[..., 2 * j + 1]
        transfer = incoming - outgoing  # Into Gate, out of each adjacent basin.
        gross = incoming + outgoing
        ext = external[..., j]
        check.inventory(f"native_total_{quantity}", native[:, j], g,
                        np.zeros_like(g), np.abs(g))
        check.inventory(f"gate_{quantity}", g[:-1], g[1:],
                        transfer.sum(axis=(1, 2)), gross.sum(axis=(1, 2)))
        check.inventory(f"basin_layer_{quantity}", b[:-1], b[1:],
                        ext - transfer, np.abs(ext) + gross)
        total = g + b.sum(axis=(1, 2))
        check.inventory(f"global_{quantity}", total[:-1], total[1:],
                        ext.sum(axis=(1, 2)), np.abs(ext).sum(axis=(1, 2)))
    if "constant_tracer_kgm3" in declaration:
        concentration = float(declaration["constant_tracer_kgm3"])
        require(np.isfinite(concentration) and concentration >= 0,
                "constant_tracer_kgm3 must be finite and nonnegative")
        for owner, volumes, dye in (("gate", gate[0], gate[2]), ("basin", basin[0], basin[2])):
            expected = volumes * concentration
            check.within(f"constant_dye_{owner}", dye - expected,
                         ABS_TOL + REL_TOL * np.maximum(np.abs(dye), np.abs(expected)))
        check.within("constant_dye_port_in", ports[..., 4] - concentration * ports[..., 0],
                     ABS_TOL + REL_TOL * np.maximum(ports[..., 4], concentration * ports[..., 0]))
        check.within("constant_dye_port_out", ports[..., 5] - concentration * ports[..., 1],
                     ABS_TOL + REL_TOL * np.maximum(ports[..., 5], concentration * ports[..., 1]))
        check.within("constant_dye_external", external[..., 2] - concentration * external[..., 0],
                     ABS_TOL + REL_TOL * np.maximum(np.abs(external[..., 2]),
                                                   np.abs(concentration * external[..., 0])))
    if "summary" in result:
        summary = result["summary"]
        if retractions is not None or "boundary_guess_retractions" in summary:
            require(retractions is not None, "summary retractions need a witness array")
            actual = finite_array(summary["boundary_guess_retractions"], "summary retractions", ())
            check.within("summary_boundary_guess_retractions", actual - retractions.sum(), 0.0)
        final = {"bay": float(basin[2][-1, 0].sum()), "gate": float(gate[2][-1].sum()),
                 "coast": float(basin[2][-1, 1].sum())}
        for owner, value in final.items():
            actual = finite_array(summary["final_dye_kg"][owner], f"summary final {owner} dye", ())
            check.within(f"summary_final_{owner}_dye_kg", actual - value, ABS_TOL + REL_TOL * abs(value))
        for key, component in (("gross_coast_dye_in_kg", 4), ("gross_coast_dye_out_kg", 5)):
            value = float(ports[:, 1, :, component].sum())
            actual = finite_array(summary[key], f"summary {key}", ())
            check.within(f"summary_{key}", actual - value, ABS_TOL + REL_TOL * abs(value))
        check.within("summary_max_iterations", float(summary["max_iterations"]) -
                     float(np.max(data["iterations"], initial=0)), 0.0)
        expected_residual = np.max(residual, axis=0, initial=0.0)
        actual_residual = finite_array(summary["max_coupling_residual"], "summary residual", (4,))
        check.within("summary_max_coupling_residual", actual_residual - expected_residual, 0.0)
        threshold = float(declaration["counterflow_threshold_m3s"])
        require(np.isfinite(threshold) and threshold >= 0, "finite nonnegative counterflow threshold required")
        # A single face must contain both signs at one sampled instant. Opposite
        # directions at two different faces are not layered counterflow.
        opposite = np.logical_and(np.any(flow < -threshold, axis=2),
                                  np.any(flow > threshold, axis=2))
        count = int(np.count_nonzero(np.any(opposite, axis=1)))
        check.within("summary_counterflow_samples", float(summary["simultaneous_counterflow_samples"]) - count, 0.0)
    # These are in-memory checkpoint replays, never evidence of a disk restart.
    continuous = directory / "checkpoint-continuous.npz"
    resumed = directory / "checkpoint-resumed.npz"
    require(continuous.exists() == resumed.exists(), "checkpoint comparison needs both files")
    checkpoint_file = directory / "checkpoints.json"
    checkpoint = None
    checkpoint_names = []
    if checkpoint_file.exists():
        metadata = read_json(checkpoint_file)
        expected_names = metadata.get("expected")
        require(isinstance(expected_names, list) and len(expected_names) == 2
                and set(expected_names) == {"moving", "reversal"}, "invalid expected checkpoint names")
        records = metadata.get("records")
        require(isinstance(records, list), "checkpoint records must be a list")
        coast_q = flow[:, -1, :].sum(axis=1)
        speed = np.max(np.abs(velocity), axis=(1, 2))
        for record in records:
            name = record.get("name")
            require(name in expected_names and name not in checkpoint_names,
                    "unknown or duplicate checkpoint name")
            checkpoint_names.append(name)
            if name == "moving":
                eligible = np.flatnonzero((time[1:] - time[0] >= duration / 4)
                                          & (speed[1:] > 1e-9)) + 1
            else:
                eligible = np.flatnonzero((coast_q[:-1] * coast_q[1:] < 0)
                                          & (np.abs(coast_q[:-1]) > 1e-6)
                                          & (np.abs(coast_q[1:]) > 1e-6)) + 1
            require(eligible.size > 0, f"checkpoint {name}: claimed event did not occur")
            i = int(eligible[0])
            facts = finite_array([record["time_s"], record["velocity_norm"],
                                  record["net_q_before"], record["net_q_after"]],
                                 f"checkpoint {name} metadata", (4,))
            expected_facts = np.array([time[i], speed[i], coast_q[i - 1], coast_q[i]])
            check.within(f"checkpoint_{name}_event", facts - expected_facts,
                         np.array([clock_tolerance, 1e-12, 1e-12, 1e-12])
                         + 1e-12 * np.abs(expected_facts))
        if result["status"] == "completed":
            require(set(checkpoint_names) == set(expected_names) and continuous.exists(),
                    "completed checkpoint case must retain both event replays")
        checkpoint = {"scope": "in-memory checkpoint replay; no disk restart claim",
                      "metadata_sha256": digest(checkpoint_file),
                      "recorded_events": checkpoint_names, "replayed": continuous.exists()}
    if continuous.exists():
        require(checkpoint is not None, "checkpoint arrays need event metadata")
        state_keys = ("time_s", "basin_volume_m3", "basin_salt_psum3", "basin_dye_kg",
                      "gate_volume_m3", "gate_salt_psum3", "gate_dye_kg", "native_totals",
                      "gate_face_flow_m3s", "gate_face_velocity_ms")
        required = {f"{name}_{key}" for name in checkpoint_names for key in state_keys}
        with np.load(continuous, allow_pickle=False) as original, np.load(resumed, allow_pickle=False) as replay:
            require(set(original.files) == set(replay.files) == required and required,
                    "checkpoint comparison must contain every final-state field for each event")
            for key in original.files:
                left = finite_array(original[key], f"checkpoint original {key}")
                right = finite_array(replay[key], f"checkpoint resumed {key}", left.shape)
                check.within(f"checkpoint_{key}", left - right, 0.0)
                source_key = key.split("_", 1)[1]
                final_state = finite_array(data[source_key][-1], f"main witness final {source_key}", left.shape)
                check.within(f"checkpoint_main_{key}", left - final_state, 0.0)
        checkpoint.update(continuous_sha256=digest(continuous), resumed_sha256=digest(resumed))
    return {
        "status": "pass" if not check.failures else "fail",
        "case_status": result["status"], "case": directory.name,
        "classification": classification, "accepted_steps": steps,
        "elapsed_s": float(elapsed), "declared_duration_s": float(duration),
        "max_accepted_dt_s": float(np.max(np.diff(time), initial=0.0)),
        "rejected_attempts": len(result["rejected"]),
        "rollback_scope": "Checks equality of reported rejected-trial state hashes; raw rejected trial states are not independently reconstructed.",
        "scalar_checks": int(check.count), "metrics": check.metrics,
        "failures": check.failures, "checkpoint": checkpoint,
        "minimum_inventories": {f"{owner}_{q}": float(np.min(values))
                                for owner, arrays in (("gate", gate), ("basin", basin))
                                for q, values in zip(QUANTITIES, arrays)},
        "budget_tolerance": {"absolute": ABS_TOL, "relative": REL_TOL,
                             "scale": "max(abs(before), abs(after), gross step throughput)"},
        "declaration_sha256": digest(directory / "declaration.json"),
        "witness_sha256": digest(directory / "witness.npz"),
        "results_sha256": digest(directory / "results.json"),
    }


def audit_package(directory):
    directory = Path(directory).resolve()
    if (directory / "witness.npz").is_file():
        cases = [audit_case(directory)]
    else:
        summary = read_json(directory / "results.json")
        rows = summary.get("cases")
        require(isinstance(rows, list) and rows, "package results need a nonempty cases list")
        found = {p.parent.resolve() for p in directory.rglob("witness.npz")}
        declared = set()
        cases = []
        for row in rows:
            require(isinstance(row, dict) and isinstance(row.get("path"), str),
                    "each package case needs a relative path")
            case = (directory / row["path"]).resolve()
            require(case.is_relative_to(directory) and case != directory,
                    "case path must stay inside package")
            require(case not in declared, "duplicate case path")
            declared.add(case)
            receipt = audit_case(case)
            require(row.get("status") == receipt["case_status"], "package case status differs")
            for key in ("witness_sha256", "declaration_sha256"):
                require(row.get(key) == receipt[key], f"{case.name}: {key} differs")
            if "results_sha256" in row:
                require(row["results_sha256"] == receipt["results_sha256"],
                        f"{case.name}: results_sha256 differs")
            cases.append(receipt)
        require(found == declared, "declared case set differs from actual witness directories")
    return {"status": "pass" if all(c["status"] == "pass" for c in cases) else "fail",
            "scope": "Independent raw-inventory and accepted-transfer arithmetic; synthetic finite basins, no observation skill, momentum/heat closure or disk restart claim.",
            "cases": cases, "scalar_checks": sum(c["scalar_checks"] for c in cases),
            "audit_sha256": digest(__file__)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        receipt = audit_package(args.directory)
    except (AuditError, KeyError, OSError, ValueError) as exc:
        receipt = {"status": "fail", "error": str(exc), "audit_sha256": digest(__file__)}
    print(json.dumps(receipt, indent=2, allow_nan=False))
    return 0 if receipt["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
