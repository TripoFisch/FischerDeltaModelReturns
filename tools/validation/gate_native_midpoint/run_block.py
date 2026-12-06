"""Matched native-channel mode and finite-owner dye verification."""
import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "gate_coupling_prototype"
sys.path.insert(0, str(OLD))
spec = importlib.util.spec_from_file_location("frozen_coupling_run", OLD / "run.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
sys.path.insert(0, str(HERE.parent / "gate_midpoint_accuracy"))
from reference import exact

LAWS = {"manning": 0., "interfacial": 0., "entrainment": 0., "exchange": 0.,
        "instability_exchange": 0., "dispersion": 0., "courant": .7}


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


class MidpointBlock:
    """Use the unchanged owner iteration with the explicit candidate method."""
    def __init__(self, native):
        self.native = native

    def __getattr__(self, name):
        return getattr(self.native, name)

    def advance_transport(self, *args):
        return self.native.advance_midpoint_transport(*args)

    def fork(self):
        return MidpointBlock(self.native.fork())


def dye_cases():
    plan = json.loads((OLD / "plan.json").read_text())
    source = next(c for c in old.declarations(plan) if c["id"] == "tide_top-l1-dt60")
    cases = []
    for dx, dt in ((500, 120), (500, 60), (500, 30), (250, 60), (125, 60)):
        case = {**source, "id": f"tide-dx{dx}-dt{dt}", "laws": LAWS.copy(), "dt_s": dt,
                "cell_lengths_m": [dx] * (4000 // dx)}
        cases.append(case)
    for name in ("still", "zero", "constant"):
        case = {**source, "id": name, "laws": LAWS.copy(), "release_kg": 0.}
        if name == "still":
            case.update(family="still_homogeneous", duration_s=3600, constant_tracer_kgm3=2e-6)
        elif name == "constant":
            case.update(constant_tracer_kgm3=2e-6)
        cases.append(case)
    return cases


def run_dye(case, method, folder):
    coupled = old.make(case)
    config = None
    if method == "midpoint":
        coupled.block.configure_midpoint(0., case["duration_s"], [c.boundary() for c in coupled.columns],
                                         norm_reference_level_m=.5)
        config = coupled.block.midpoint_config()
        coupled.block = MidpointBlock(coupled.block)
    write(folder / "declaration.json", {"case": case, "method": method, "configuration": config})
    states = [old.state(coupled, case["cell_lengths_m"])]
    reports, audits, failures, interrupted = [], [], [], None
    start = time.process_time()
    while coupled.time_s < case["duration_s"]:
        dt = min(case["dt_s"], case["duration_s"] - coupled.time_s)
        before = coupled.state_hash()
        audit_before = coupled.block.midpoint_audit() if method == "midpoint" else None
        config_before = coupled.block.midpoint_config() if method == "midpoint" else None
        try:
            report = coupled.step(dt, old.external_amounts(coupled, case, dt), start_s=coupled.time_s)
        except BaseException as error:  # noqa: BLE001 -- preserve native panic and interrupt prefixes before propagation
            failures.append({"time_s": coupled.time_s, "type": type(error).__name__, "error": str(error),
                             "state_unchanged": before == coupled.state_hash(),
                             "config_unchanged": config_before == (coupled.block.midpoint_config() if method == "midpoint" else None),
                             "audit_unchanged": audit_before == (coupled.block.midpoint_audit() if method == "midpoint" else None)})
            if isinstance(error, (KeyboardInterrupt, SystemExit)):
                interrupted = error
            break
        reports.append(report)
        states.append(old.state(coupled, case["cell_lengths_m"]))
        if method == "midpoint":
            audits.append(coupled.block.midpoint_audit())
    arrays = {key: np.asarray([s[key] for s in states]) for key in states[0]}
    shapes = {"port_amounts": (2, 1, 6), "external_amounts": (2, 1, 3), "coupling_residual": (4,),
              "iterations": (), "substeps": (), "guess_retractions": ()}
    for key, shape in shapes.items():
        arrays[key] = np.asarray([r.get(key, 0) for r in reports]).reshape(len(reports), *shape)
    np.savez_compressed(folder / "witness.npz", **arrays)
    write(folder / "audits.json", audits)
    write(folder / "safeguards.json", [r.get("safeguards", []) for r in reports])
    result = {"id": case["id"], "method": method, "status": "refused" if failures else "complete",
              "accepted_until_s": coupled.time_s, "cpu_seconds": time.process_time() - start,
              "failures": failures, "accepted_exchanges": len(reports)}
    write(folder / "results.json", result)
    if interrupted is not None:
        raise interrupted
    return result


def run_mode(dx, dt, method, folder):
    import fdmr_py
    n, width, depth, duration = 4000 // dx, 500., 40., 600.
    cell = ([-depth, 10.], [width, width], [width, width + 2 * (depth + 10)], dx)
    faces = [(-1, 0, dx / 2, 90., -1, 1)]
    faces += [(i - 1, i, dx, 90., i - 1, i + 1) for i in range(1, n)]
    faces += [(n - 1, -2, dx / 2, 90., n - 1, -1)]
    block = fdmr_py.Layered([cell] * n, faces, 2, layers=1, **LAWS)
    block.set_still(0., [], [30.])
    eta = 1e-4 * np.cos(np.pi * (n - 1) * (np.arange(n) + .5) / n)
    for i in range(n):
        block.set_midpoint_cell(i, width * (depth + eta[i]), 30.)
    boundary = [("closed", 0., [], [])] * 2
    if method == "midpoint":
        block.configure_midpoint(0., duration, boundary)
        block = MidpointBlock(block)
    dec = {"storage_m2": [width * dx] * n, "area_m2": [width * depth] * (n - 1),
           "distance_m": [dx] * (n - 1), "depth_m": [depth] * n,
           "edges": [[i, i + 1] for i in range(n - 1)], "external_nodes": 0,
           "gravity": 9.81, "forcing": "zero"}
    initial = np.asarray(block.levels())[:, 0]
    records = [(0., initial.copy(), np.asarray(block.velocities())[:, 0])]
    failures, now, interrupted = [], 0., None
    start = time.process_time()
    while now < duration:
        h = min(dt, duration - now)
        before = {name: getattr(block, name)() for name in ("areas", "salt_mass", "tracer_mass", "velocities", "flows")}
        config_before = block.midpoint_config() if method == "midpoint" else None
        audit_before = block.midpoint_audit() if method == "midpoint" else None
        try:
            block.advance_transport(h, boundary, boundary, (0., 0.), (0., 0.), [[0.], [0.]], [[0.], [0.]])
        except BaseException as error:  # noqa: BLE001 -- preserve native panic and interrupt prefixes before propagation
            after = {name: getattr(block, name)() for name in before}
            failures.append({"time_s": now, "error": str(error), "type": type(error).__name__,
                             "state_unchanged": before == after,
                             "config_unchanged": config_before == (block.midpoint_config() if method == "midpoint" else None),
                             "audit_unchanged": audit_before == (block.midpoint_audit() if method == "midpoint" else None)})
            if isinstance(error, (KeyboardInterrupt, SystemExit)):
                interrupted = error
            break
        now += h
        records.append((now, np.asarray(block.levels())[:, 0], np.asarray(block.velocities())[:, 0]))
    times = np.array([r[0] for r in records])
    levels = np.array([r[1] for r in records])
    velocity = np.array([r[2] for r in records])
    re, ru = exact(dec, initial, np.zeros(n - 1), times)
    m, a, d = [np.array(dec[k]) for k in ("storage_m2", "area_m2", "distance_m")]
    norm0 = np.sqrt(9.81 * np.sum(m * initial**2))
    errors = np.sqrt(9.81 * np.sum(m * (levels - re)**2, axis=1) + np.sum(a * d * (velocity[:, 1:-1] - ru)**2, axis=1)) / norm0
    energy = .5 * (9.81 * np.sum(m * levels**2, axis=1) + np.sum(a * d * velocity[:, 1:-1]**2, axis=1))
    np.savez_compressed(folder / "witness.npz", time_s=times, eta_m=levels, velocity_ms=velocity,
                        reference_eta_m=re, reference_velocity_ms=ru, relative_error=errors, energy=energy)
    result = {"dx_m": dx, "exchange_s": dt, "method": method, "status": "refused" if failures else "complete",
              "accepted_until_s": now, "failures": failures, "maximum_relative_error": float(errors.max()),
              "maximum_relative_energy_drift": float(np.max(np.abs(energy / energy[0] - 1))),
              "cpu_seconds": time.process_time() - start}
    write(folder / "declaration.json", {"graph": dec, "duration_s": duration, "exchange_s": dt, "method": method,
                                        "configuration": block.midpoint_config() if method == "midpoint" else None})
    write(folder / "results.json", result)
    if interrupted is not None:
        raise interrupted
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--family", choices=["mode", "dye"], required=True)
    parser.add_argument("--method", choices=["default", "midpoint"], required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    results = []
    cases = dye_cases() if args.family == "dye" else [{"id": f"mode-dx{dx}-dt{dt}", "dx": dx, "dt": dt}
                                                      for dx in (500, 250, 125) for dt in (30, 60)]
    for case in cases:
        folder = args.output / case["id"]
        folder.mkdir()
        try:
            result = run_dye(case, args.method, folder) if args.family == "dye" else run_mode(case["dx"], case["dt"], args.method, folder)
        except Exception as error:  # noqa: BLE001 -- initialization failure retains its declaration and fails the full cohort
            result = {"id": case["id"], "method": args.method, "status": "setup-or-check-failed",
                      "error": type(error).__name__ + ": " + str(error), "case": case}
            write(folder / "harness-failure.json", result)
        results.append(result)
        write(args.output / "results.json", results)
        print(json.dumps(result, allow_nan=False), flush=True)
    if any(row["status"] != "complete" for row in results):
        raise SystemExit("Native block comparison has refusals/failures; accepted prefixes retained")


if __name__ == "__main__":
    main()
