"""Frozen, resumable serial EC exchange comparison; no input mutation or fitting.

Only load checkpoints produced here, on the same hashed code/data and runtime.
Pickles are internal continuation artifacts, not a portable checkpoint format.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import pickle
import subprocess
import sys
import time

import numpy as np


HERE = Path(__file__).resolve().parent
CODE = HERE.parents[2]


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def write_json(path, value):
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    temp.replace(path)


def stamp(value):
    d = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if d.tzinfo is None or d.utcoffset().total_seconds() or d.microsecond:
        raise ValueError("times must be whole-second UTC")
    return int(d.timestamp())


def code_files(root):
    # Whole imported packages, not just the three changed modules.
    result = {}
    for name in ("fdmr_plugins", "fdmr_runner", "fdmr_store"):
        for p in sorted((root / "python" / name).rglob("*.py")):
            result[str(p.relative_to(root))] = sha(p)
    if not result:
        raise ValueError(f"no Python packages under {root}")
    return result


def prepare(args, plan):
    sys.path.insert(0, str(CODE / "python"))
    from fdmr_plugins.dsm2 import driver, output, qual_driver as qd
    from fdmr_runner import assimilation as a, delta
    main = args.frozen / "run/qual_ec.inp"
    tide = output.tidefile(args.frozen / "run")
    grid = qd.grid(tide)
    start, c0 = qd.qual_start(main)
    if start != stamp(plan["expected_start"]) or c0 != plan["expected_initial_ec"]:
        raise ValueError("QUAL initial condition differs from declaration")
    end = stamp(plan["end"])
    if any((t - grid.t0) % grid.dt for t in (start, end)) or 900 % grid.dt:
        raise ValueError("run/sample endpoints must be exact water records")
    config = a.settings(delta.load(args.frozen / "region"))
    points, entries, missing = a.points(config["held_out"], grid, main)
    if missing or [p[0] for p in points] != plan["stations"]:
        raise ValueError(f"station support changed: {missing}, {points}")
    inputs = driver.read(main)
    sources = set(inputs.files) | {main, tide, args.frozen / "run/config.inp",
        args.frozen / "gauges.sqlite", args.frozen / "runtime/dsstool"}
    sources.update((args.frozen / "region").rglob("*.toml"))
    sources.update(args.land_region / p for p in plan["land_sha256"])
    for table in ("NODE_CONCENTRATION", "RESERVOIR_CONCENTRATION"):
        for row in inputs.rows(table):
            if row["VARIABLE"].lower() == "ec" and row["FILE"].lower() != "constant":
                sources.add(Path(inputs.path(row["FILE"])))
    data = {str(p.resolve()): sha(p) for p in sorted(sources)}
    native = Path(importlib.util.find_spec("fdmr_py").origin).resolve()
    baseline = code_files(args.baseline_code)
    for p, expected in plan["baseline_sha256"].items():
        if baseline[p] != expected:
            raise ValueError(f"wrong baseline: {p}")
    for p, expected in plan["land_sha256"].items():
        if sha(args.land_region / p) != expected:
            raise ValueError(f"wrong land input: {p}")
    config = {"plan": plan, "plan_sha256": sha(args.plan), "harness_sha256": sha(__file__),
        "data_sha256": data, "current_code": str(CODE), "current_code_sha256": code_files(CODE),
        "baseline_code": str(args.baseline_code), "baseline_code_sha256": baseline,
        "native": {"path": str(native), "sha256": sha(native)},
        "python": sys.version, "numpy": np.__version__,
        "frozen": str(args.frozen), "land_region": str(args.land_region), "tidefile": str(tide),
        "start": start, "end": end, "initial_ec": c0, "t0": grid.t0, "dt": grid.dt,
        "first": qd.record_of(grid, start), "last": qd.record_of(grid, end),
        "points": points, "entries": entries}
    return config


def verify_inputs(config, branch):
    for path, expected in config["data_sha256"].items():
        if sha(path) != expected:
            raise ValueError(f"input changed: {path}")
    key = "baseline" if branch == "baseline_soil" else "current"
    if code_files(Path(config[key + "_code"])) != config[key + "_code_sha256"]:
        raise ValueError(f"{key} Python code changed")
    if sha(config["native"]["path"]) != config["native"]["sha256"]:
        raise ValueError("native import module changed")
    if sha(__file__) != config["harness_sha256"]:
        raise ValueError("harness changed after declaration")


def state_arrays(tr):
    arrays = {"state_" + k: np.asarray(getattr(tr, k)) for k in ("c", "cn", "cp", "v", "vp")}
    for k in ("vb", "cb"):
        for i, values in enumerate(getattr(tr, k)):
            arrays[f"state_{k}_{i}"] = values
    restart = getattr(tr, "_land_restart", None)
    if restart is not None and restart.model is not None:
        for k in ("s", "taken", "returned", "added", "w"):
            arrays["land_" + k] = getattr(restart.model, k)
    arrays["counters"] = np.array([tr.inn, tr.out, tr.added, tr.substeps])
    return arrays


def worker(args):
    config = json.loads((args.out / "declaration.json").read_text())
    signature = digest(config)
    branch = args.worker
    verify_inputs(config, branch)
    root = Path(config["baseline_code"] if branch == "baseline_soil" else config["current_code"])
    sys.path.insert(0, str(root / "python"))
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_plugins.transport.land import load_units
    folder = args.out / branch
    folder.mkdir(parents=True, exist_ok=True)
    done = folder / "complete.json"
    if done.exists():
        receipt = json.loads(done.read_text())
        if receipt["signature"] != signature or sha(folder / "arrays.npz") != receipt["arrays_sha256"]:
            raise ValueError("completed branch signature/artifact mismatch")
        print(f"{branch}: reused exact hashed completed branch", flush=True)
        return
    g = qd.grid(Path(config["tidefile"]))
    last = config["last"]
    t = g.t0 + g.dt * np.arange(last + 1, dtype=np.int64)
    src = qd.sources(Path(config["frozen"]) / "run/qual_ec.inp", g, t,
                     str(Path(config["frozen"]) / "runtime/dsstool"))
    stores = load_units(Path(config["land_region"]))
    if not stores:
        raise ValueError("no supported land stores")
    options = dict(land="prescribed" if branch == "prescribed" else "soil-store", stores=stores,
                   scheme="tvd-van-leer", every=900 // g.dt)
    if branch != "baseline_soil":
        options["land_exchange"] = "legacy-lagged" if branch == "legacy_soil" else "integrated-ports"
    state = None
    first = config["first"]
    records, samples, checks = [], [], []
    cpu = wall = 0.
    checkpoint = folder / "checkpoint.json"
    if checkpoint.exists():
        saved = json.loads(checkpoint.read_text())
        if saved["signature"] != signature:
            raise ValueError("checkpoint inputs/code/configuration changed")
        for key in ("state", "samples"):
            if sha(folder / saved[key]) != saved[key + "_sha256"]:
                raise ValueError("checkpoint artifact hash mismatch")
        with (folder / saved["state"]).open("rb") as f:
            state = pickle.load(f)
        with np.load(folder / saved["samples"]) as values:
            records, samples = [values["records"]], [values["samples"]]
        first, checks, cpu, wall = saved["at"], saved["checks"], saved["cpu_s"], saved["wall_s"]
        print(f"{branch}: resumed record {first}", flush=True)
    missing = [n for n in g.qext_names if n not in src.conc]
    # Audit unspecified positive inflow volumes once; these remain exterior zero-EC sources.
    missing_volume = np.zeros(len(missing))
    indexes = [g.qext_names.index(n) for n in missing]
    with qd._records(Path(config["tidefile"]), g) as read:
        for lo in range(config["first"] + 1, last + 1, qd.CHUNK):
            q = read(lo, min(lo + qd.CHUNK, last + 1))[4]
            missing_volume += np.maximum(q[:, indexes], 0.).sum(axis=0) * g.dt
    while first < last:
        end = min(first + 7 * 86400 // g.dt, last)
        begin_cpu, begin_wall = time.process_time(), time.monotonic()
        rec, values, state, check = qd.run(Path(config["tidefile"]), src, g, first, end,
            config["points"], config["initial_ec"], start=state, **options)
        cpu += time.process_time() - begin_cpu
        wall += time.monotonic() - begin_wall
        records.append(rec)
        samples.append(values)
        check.update(first_record=first, last_record=end)
        checks.append(check)
        arrays = state_arrays(state)
        if any(not np.isfinite(v).all() or (v < -1e-8).any() for v in arrays.values()):
            raise ValueError("nonfinite or negative physical state/counters")
        statefile, samplefile = f"checkpoint-{end}.pkl", f"checkpoint-{end}.npz"
        with (folder / statefile).open("wb") as f:
            pickle.dump(state, f, protocol=pickle.HIGHEST_PROTOCOL)
        np.savez_compressed(folder / samplefile, records=np.concatenate(records), samples=np.concatenate(samples))
        write_json(checkpoint, {"signature": signature, "at": end, "checks": checks, "cpu_s": cpu,
            "wall_s": wall, "state": statefile, "state_sha256": sha(folder / statefile),
            "samples": samplefile, "samples_sha256": sha(folder / samplefile)})
        print(f"{branch}: {datetime.fromtimestamp(g.t0 + end*g.dt).isoformat()} record={end} cpu_s={cpu:.1f} combined={check.get('combined_unaccounted')}", flush=True)
        first = end
    verify_inputs(config, branch)
    np.savez_compressed(folder / "arrays.npz", records=np.concatenate(records), samples=np.concatenate(samples),
                        **state_arrays(state))
    write_json(done, {"signature": signature, "branch": branch, "arrays_sha256": sha(folder / "arrays.npz"),
        "checks": checks, "cpu_s": cpu, "wall_s": wall,
        "unspecified_concentration_inflow_m3": dict(zip(missing, missing_volume.tolist())),
        "land_units": len(stores), "land_fixed_water_m3": sum(stores.values())})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frozen", type=Path)
    parser.add_argument("--baseline-code", type=Path)
    parser.add_argument("--land-region", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--plan", type=Path, default=HERE / "plan.json")
    parser.add_argument("--worker", choices=["baseline_soil", "legacy_soil", "integrated_soil", "prescribed"])
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    args.out = args.out.resolve()
    if args.worker:
        worker(args)
        return
    if not all((args.frozen, args.baseline_code, args.land_region)):
        parser.error("--frozen --baseline-code --land-region required")
    for name in ("frozen", "baseline_code", "land_region"):
        setattr(args, name, getattr(args, name).resolve())
    plan = json.loads(args.plan.read_text())
    config = prepare(args, plan)
    args.out.mkdir(parents=True, exist_ok=True)
    declaration = args.out / "declaration.json"
    if declaration.exists():
        if digest(json.loads(declaration.read_text())) != digest(config):
            raise ValueError("output directory already belongs to another declaration")
    else:
        write_json(declaration, config)
    print(f"declared signature={digest(config)}", flush=True)
    if args.prepare_only:
        return
    for branch in plan["branches"]:
        subprocess.run([sys.executable, str(Path(__file__).resolve()), "--out", str(args.out),
                        "--worker", branch], check=True)
    print("All declared replay branches complete; apply score.py to validate parity, ledgers and observed errors.", flush=True)


if __name__ == "__main__":
    main()
