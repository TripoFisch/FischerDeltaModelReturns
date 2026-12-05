"""Frozen serial transport refinement; baseline parity precedes interpretation."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "python"))
import diagnostics


def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def digest(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, allow_nan=False).encode()
    ).hexdigest()


def save(path, value):
    pending = path.with_suffix(path.suffix + ".tmp")
    pending.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    pending.replace(path)


def stamp(text):
    value = datetime.fromisoformat(text)
    if value.tzinfo is None or value.utcoffset().total_seconds() or value.microsecond:
        raise ValueError("Whole-second UTC required")
    return int(value.timestamp())


def reference_files(folder, plan):
    declaration = json.loads((folder / "declaration.json").read_text())
    signature = digest(declaration)
    if not json.loads((folder / "complete.json").read_text())["compatibility_passed"]:
        raise ValueError("Previous raw QUAL compatibility failed")
    if json.loads((folder / "complete.json").read_text())["signature"] != signature:
        raise ValueError("Previous reference declaration mismatch")
    if (
        declaration["plan"]["stations"] != plan["stations"]
        or declaration["plan"]["events"] != plan["events"]
    ):
        raise ValueError("Fixed reference station/events changed")
    paths = [
        folder / "declaration.json",
        folder / "complete.json",
        folder / "compatibility.json",
    ]
    if sha(paths[-1]) != declaration["compatibility_sha256"]:
        raise ValueError("Reference compatibility receipt changed")
    for event in plan["events"]:
        receipt = folder / (event["name"] + ".json")
        trace = receipt.with_suffix(".npz")
        row = json.loads(receipt.read_text())
        if row["signature"] != signature or row["trace_sha256"] != sha(trace):
            raise ValueError("Previous matched trace mismatch")
        paths.extend((receipt, trace))
    return paths


def prepare(args):
    from fdmr_plugins.dsm2 import driver, output
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_runner import assimilation as a
    from fdmr_runner import delta

    if args.out.exists():
        raise FileExistsError("Use a fresh output directory")
    plan = json.loads((HERE / "plan.json").read_text())
    freeze = json.loads((HERE / "freeze.json").read_text())
    if sha(HERE / "plan.json") != freeze["plan_sha256"]:
        raise ValueError("Frozen plan changed")
    main = args.frozen / "run/qual_ec.inp"
    tide = output.tidefile(args.frozen / "run")
    grid = qd.grid(tide)
    first_time, c0 = qd.qual_start(main)
    end = stamp(plan["end"])
    if (
        first_time != stamp(plan["initial_time"])
        or c0 != plan["initial_ec"]
        or grid.dt != 300
    ):
        raise ValueError("Original initialization/water cadence changed")
    first, last = qd.record_of(grid, first_time), qd.record_of(grid, end)
    if grid.t0 + first * grid.dt != first_time or grid.t0 + last * grid.dt != end:
        raise ValueError("Original endpoint not an exact water record")
    config = a.settings(delta.load(args.frozen / "region"))
    points, entries, missing = a.points(config["held_out"], grid, main)
    if missing or [p[0] for p in points] != plan["stations"]:
        raise ValueError("Fixed observation locations changed")
    emm = points[plan["stations"].index("Sacramento R at Emmaton")]
    if grid.channel_ids[emm[1]] != 495 or abs(emm[2] / 0.3048 - 4177) > 1e-7:
        raise ValueError("Emmaton channel/end changed")
    paths = set(reference_files(args.reference, plan))
    prescribed_declaration = args.prescribed.parent / "declaration.json"
    prescribed_done = args.prescribed / "complete.json"
    prescribed_arrays = args.prescribed / "arrays.npz"
    old_decl = json.loads(prescribed_declaration.read_text())
    old_done = json.loads(prescribed_done.read_text())
    if old_done["signature"] != digest(old_decl) or old_done["arrays_sha256"] != sha(
        prescribed_arrays
    ):
        raise ValueError("Full prescribed reference provenance failed")
    if old_decl["plan"]["stations"] != plan["stations"]:
        raise ValueError("Full prescribed station order changed")
    paths.update((prescribed_declaration, prescribed_done, prescribed_arrays))
    inputs = driver.read(main)
    paths.update(inputs.files)
    paths.update(
        (
            main,
            tide,
            args.frozen / "run/config.inp",
            args.frozen / "gauges.sqlite",
            args.frozen / "runtime/dsstool",
        )
    )
    paths.update((args.frozen / "region").rglob("*.toml"))
    for table in ("NODE_CONCENTRATION", "RESERVOIR_CONCENTRATION"):
        for row in inputs.rows(table):
            if row["VARIABLE"].lower() == "ec" and row["FILE"].lower() != "constant":
                paths.add(Path(inputs.path(row["FILE"])))
    for package in ("fdmr_plugins", "fdmr_runner", "fdmr_adapters", "fdmr_store"):
        paths.update((ROOT / "python" / package).rglob("*.py"))
    paths.update(HERE.glob("*.py"))
    paths.update(p for p in (HERE / "source").rglob("*") if p.is_file())
    paths.update((HERE / "plan.json", HERE / "freeze.json"))
    paths.update(HERE.glob("amendment*.json"))
    paths.add(Path(importlib.util.find_spec("fdmr_py").origin))
    paths.add(HERE.parent / "salinity_matched_reference/score.py")
    paths.add(HERE.parent / "salinity_matched_reference/run.py")
    paths.add(HERE.parent / "salinity_attribution/metrics.py")
    hashes = {str(p.resolve()): sha(p) for p in sorted(paths)}
    times = grid.t0 + grid.dt * np.arange(last + 1, dtype=np.int64)
    src = qd.sources(main, grid, times, str(args.frozen / "runtime/dsstool"))
    arrays = {}
    names = {"conc": {}, "boundary": {}}
    for kind, items in (("conc", src.conc), ("boundary", src.boundary)):
        for i, (key, value) in enumerate(items.items()):
            name = kind + str(i)
            arrays[name] = value
            names[kind][str(key)] = name
    args.out.mkdir(parents=True)
    np.savez_compressed(args.out / "sources.npz", **arrays)
    declaration = {
        "schema": 1,
        "prepared_at_utc": datetime.now(UTC).isoformat(),
        "plan": plan,
        "freeze": freeze,
        "amendments": [
            json.loads(p.read_text()) for p in sorted(HERE.glob("amendment*.json"))
        ],
        "frozen": str(args.frozen),
        "reference": str(args.reference),
        "prescribed": str(args.prescribed),
        "tidefile": str(tide),
        "first": first,
        "last": last,
        "t0": grid.t0,
        "dt": grid.dt,
        "points": points,
        "entries": entries,
        "source_cache_names": names,
        "source_names": src.names,
        "source_cache_sha256": sha(args.out / "sources.npz"),
        "input_and_code_sha256": hashes,
        "python": sys.version,
        "numpy": np.__version__,
        "channel_ids": grid.channel_ids,
        "dispersion_m": grid.net.dispersion.tolist(),
        "lengths_m": grid.net.length.tolist(),
        "node_up": grid.net.up.tolist(),
        "node_down": grid.net.down.tolist(),
        "endpoint_targets": [
            p[0]
            for p in points
            if p[1] != "pool"
            and (abs(p[2]) < 1e-8 or abs(p[2] - grid.net.length[p[1]]) < 1e-8)
        ],
    }
    save(args.out / "declaration.json", declaration)
    verify(args.out, declaration)
    print(
        json.dumps(
            {
                "prepared": str(args.out),
                "plan_sha256": freeze["plan_sha256"],
                "records": last - first,
                "endpoint_targets": declaration["endpoint_targets"],
            }
        ),
        flush=True,
    )


def verify(folder, declaration):
    for path, expected in declaration["input_and_code_sha256"].items():
        if sha(path) != expected:
            raise ValueError("Frozen input or code changed: " + path)
    if sha(folder / "sources.npz") != declaration["source_cache_sha256"]:
        raise ValueError("Prepared source cache changed")


def worker(args):
    from fdmr_plugins import transport
    from fdmr_plugins.dsm2 import qual_driver as qd

    declaration = json.loads((args.out / "declaration.json").read_text())
    plan = declaration["plan"]
    verify(args.out, declaration)
    branch = plan["branches"][args.branch]
    folder = args.out / args.branch
    if folder.exists():
        raise FileExistsError("Preserve previous branch result/failed run")
    folder.mkdir()
    transport.COURANT = branch["courant"]
    qd.Transport = diagnostics.InstrumentedTransport
    grid = qd.grid(Path(declaration["tidefile"]), branch["cell_m"])
    if (
        grid.channel_ids != declaration["channel_ids"]
        or grid.net.dispersion.tolist() != declaration["dispersion_m"]
        or grid.net.length.tolist() != declaration["lengths_m"]
        or grid.net.up.tolist() != declaration["node_up"]
        or grid.net.down.tolist() != declaration["node_down"]
    ):
        raise ValueError("Numerical variant changed physical network")
    with np.load(args.out / "sources.npz") as arrays:
        names = declaration["source_cache_names"]
        src = qd.Sources(
            {k: arrays[v].copy() for k, v in names["conc"].items()},
            {int(k): arrays[v].copy() for k, v in names["boundary"].items()},
            declaration["source_names"],
        )
    first = declaration["first"]
    last = declaration["last"]
    state = None
    records, samples, adjacent, checks = [], [], [], []
    started_cpu, started_wall = time.process_time(), time.monotonic()

    def tally(record, block, flow, qext):
        if (record - declaration["first"]) % 3 == 0:
            adjacent.append(diagnostics.adjacent_values(block, declaration["points"]))

    while first < last:
        end = min(first + 7 * 86400 // grid.dt, last)
        rec, values, state, check = qd.run(
            Path(declaration["tidefile"]),
            src,
            grid,
            first,
            end,
            declaration["points"],
            plan["initial_ec"],
            scheme=plan["scheme"],
            land=plan["land"],
            every=3,
            start=state,
            tally=tally,
        )
        scale = diagnostics.inventory_scale(
            check["mass_start"], check["in"], check["out"]
        )
        check.update(
            first_record=first,
            last_record=end,
            normalized_residual=abs(check["unaccounted"]) / scale,
        )
        checks.append(check)
        if (
            check["normalized_residual"]
            > plan["gates"]["normalized_chunk_inventory_error"]
        ):
            save(
                folder / "failed.json",
                {"check": check, "reason": "Chunk inventory gate failed"},
            )
            raise ValueError("Chunk inventory gate failed")
        records.append(rec)
        samples.append(values)
        print(
            f"{args.branch} record {end}/{last}; cpu {time.process_time() - started_cpu:.1f}s",
            flush=True,
        )
        first = end
    records = np.concatenate(records)
    samples = np.concatenate(samples)
    times = grid.t0 + records * grid.dt
    if not np.isfinite(samples).all() or (samples < 0).any():
        raise ValueError("Invalid output cannot remove observation support")
    parity = {}
    if args.branch == "baseline":
        with np.load(Path(declaration["prescribed"]) / "arrays.npz") as old:
            exact = np.array_equal(records, old["records"]) and np.array_equal(
                samples, old["samples"]
            )
            parity["full_history"] = {"exact": exact, "samples": len(records)}
            if not exact:
                save(
                    folder / "failed.json",
                    {"reason": "Full-history prescribed baseline parity failed"},
                )
                raise ValueError("Full-history prescribed baseline parity failed")
    for event in plan["events"]:
        with np.load(Path(declaration["reference"]) / (event["name"] + ".npz")) as ref:
            ix = np.searchsorted(times, ref["times"])
            if not np.array_equal(times[ix], ref["times"]):
                raise ValueError("Historical reference sample clocks changed")
            if args.branch == "baseline":
                equal = np.array_equal(samples[ix], ref["archive_prescribed"])
                parity[event["name"]] = {
                    "exact": equal,
                    "maximum_difference": float(
                        abs(samples[ix] - ref["archive_prescribed"]).max()
                    ),
                }
                if not equal:
                    save(
                        folder / "failed.json",
                        {
                            "reason": "Baseline parity failed",
                            "event": event["name"],
                            "parity": parity,
                        },
                    )
                    raise ValueError(
                        "Baseline no longer reproduces prior prescribed trace"
                    )
    diagnostics_array = np.array(state.interval_diagnostics)
    if len(diagnostics_array) != last - declaration["first"] or len(adjacent) != len(
        samples
    ):
        raise ValueError("Incomplete interval or endpoint diagnostics")
    channel_mass = np.bincount(
        grid.net.channel_of, state.c * state.v, len(grid.channel_ids)
    )
    channel_volume = np.bincount(grid.net.channel_of, state.v, len(grid.channel_ids))
    np.savez_compressed(
        folder / "arrays.npz",
        records=records,
        times=times,
        samples=samples,
        adjacent=adjacent,
        interval_diagnostics=diagnostics_array,
        final_c=state.c,
        final_cn=state.cn,
        final_cp=state.cp,
        final_v=state.v,
        final_vp=state.vp,
        final_channel_mean=channel_mass / channel_volume,
    )
    verify(args.out, declaration)
    save(
        folder / "complete.json",
        {
            "signature": digest(declaration),
            "branch": args.branch,
            "options": branch,
            "arrays_sha256": sha(folder / "arrays.npz"),
            "checks": checks,
            "baseline_parity": parity,
            "cells": grid.net.cells,
            "substeps_most": state.substeps,
            "cpu_s": time.process_time() - started_cpu,
            "wall_s": time.monotonic() - started_wall,
            "intervals": len(diagnostics_array),
            "interval_column_names": [
                "substeps",
                "substep_seconds",
                "inventory_residual",
                "normalized_inventory_residual",
                "minimum_concentration",
                "mass_start",
                "mass_end",
                "incoming",
                "outgoing",
                "prescribed_junction_water_imbalance_term",
                "existing_volume_floor_term",
                "unexplained_inventory_residual",
                "normalized_unexplained_inventory_residual",
                "maximum_nonboundary_water_imbalance_m3s",
            ],
            "maximum_interval_normalized_residual": float(
                diagnostics_array[:, 3].max()
            ),
            "minimum_concentration": float(diagnostics_array[:, 4].min()),
            "raw_interval_inventory_gate_failures": int(
                (diagnostics_array[:, 3] > 1e-8).sum()
            ),
            "maximum_interval_normalized_unexplained_residual": float(
                diagnostics_array[:, 12].max()
            ),
            "maximum_nonboundary_water_imbalance_m3s": float(
                diagnostics_array[:, 13].max()
            ),
            "total_prescribed_junction_water_imbalance_term": float(
                diagnostics_array[:, 9].sum()
            ),
            "total_existing_volume_floor_term": float(diagnostics_array[:, 10].sum()),
            "sum_unexplained_interval_inventory_residual": float(
                diagnostics_array[:, 11].sum()
            ),
            "remaining_inventory": state.mass(),
            "initial_inventory": checks[0]["mass_start"],
            "total_in": state.inn,
            "total_out": state.out,
            "whole_inventory_residual": state.mass()
            - checks[0]["mass_start"]
            - state.inn
            + state.out,
            "endpoint_diagnostic": "Adjacent cell averages are different spatial support, not a new production observation operator.",
        },
    )


def analytic(args):
    from fdmr_plugins import transport

    declaration = json.loads((args.out / "declaration.json").read_text())
    plan = declaration["plan"]
    verify(args.out, declaration)
    target = args.out / "analytic.json"
    if target.exists():
        raise FileExistsError("Preserve prior analytic results")
    original = transport.COURANT
    results = {}
    started = time.process_time()
    try:
        for name, branch in plan["branches"].items():
            transport.COURANT = branch["courant"]
            setup = plan["analytic"]["reversal"]
            gaussian = [
                diagnostics.gaussian_reversal(case, setup, branch["cell_m"])
                for case in setup["cases"]
            ]
            uniform = diagnostics.gaussian_reversal(
                setup["cases"][0],
                setup,
                branch["cell_m"],
                plan["analytic"]["uniform"]["concentration"],
            )
            linear = [
                diagnostics.linear_junction(
                    plan["analytic"]["linear_junction"], branch["cell_m"], u
                )
                for u in plan["analytic"]["linear_junction"]["velocity_mps_cases"]
            ]
            results[name] = {
                "gaussian": gaussian,
                "uniform": uniform,
                "linear_junction": linear,
            }
            if (
                uniform["linf_error"] > 1e-10
                or max(r["normalized_inventory_residual"] for r in gaussian + [uniform])
                > 1e-10
            ):
                save(args.out / "analytic-failed.json", results)
                raise ValueError("Analytic uniformity/conservation failed")
    finally:
        transport.COURANT = original
    save(
        target,
        {
            "signature": digest(declaration),
            "results": results,
            "cpu_s": time.process_time() - started,
            "meaning": "Numerical error and output-operator diagnostics, not fitted field parameters or shifted observations.",
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--frozen", type=Path)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--prescribed", type=Path)
    parser.add_argument("--prepare", action="store_true")
    parser.add_argument("--analytic", action="store_true")
    parser.add_argument(
        "--branch", choices=["baseline", "time_half", "time_quarter", "space_half"]
    )
    args = parser.parse_args()
    if sum((args.prepare, args.analytic, args.branch is not None)) != 1:
        parser.error("Exactly one operation required")
    if args.prepare:
        if args.frozen is None or args.reference is None or args.prescribed is None:
            parser.error("--prepare requires --frozen, --reference and --prescribed")
        prepare(args)
    elif args.analytic:
        analytic(args)
    else:
        worker(args)
