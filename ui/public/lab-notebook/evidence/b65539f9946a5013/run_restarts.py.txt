"""Execute the declared 15 exact-state restart cases with isolated native builds."""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import os
import shutil
import struct
import subprocess
import time
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def tree(root):
    return {p.relative_to(root).as_posix(): sha(p) for p in sorted(root.rglob("*"))
            if p.is_file() and "target" not in p.parts and "__pycache__" not in p.parts}


def rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines()]


def point(row):
    bits = row["meshes"][0]["diagnostics"]["coordinate_bits"][0]
    return [struct.unpack(">d", int(value).to_bytes(8, "big"))[0] for value in bits]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Verified formatted core snapshot")
    parser.add_argument("prior", type=Path, help="Original particle-timestep JROOT")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out, source_root, prior = args.output.resolve(), args.source.resolve(), args.prior.resolve()
    out.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).resolve().parent
    old = prior / "trajectory-restarts-j3"
    receipt = {"success": False, "started_utc": dt.datetime.now(dt.UTC).isoformat(),
               "source_manifest": tree(source_root), "plan_sha256": sha(here / "plan.json"),
               "executed_source_sha256": sha(__file__), "builds": [], "cases": [], "fields": {}}
    shutil.copyfile(here / "plan.json", out / "plan.json")
    shutil.copyfile(__file__, out / "executed-run.py")
    started = time.monotonic()
    env = dict(os.environ, CARGO_HOME="/home/fdmr/.cargo", RUSTUP_HOME="/home/fdmr/.rustup",
               CARGO_BUILD_JOBS="1", RAYON_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    try:
        reference = {}
        (out / "reference").mkdir()
        for hour in (48, 72, 120):
            for index, step in ((0, 60), (2, 15), (3, 7.5)):
                path = old / "runs" / f"restart{hour}-case{index}.jsonl"
                target = out / "reference" / f"restart{hour}-legacy{step}.jsonl"
                shutil.copyfile(path, target)
                reference[hour, step] = rows(path)
        binaries = {}
        for step in (60, 15, 3.75):
            label = str(step).replace(".", "p")
            source = out / ("source" + label)
            shutil.copytree(old / "source60", source)
            for name in receipt["source_manifest"]:
                target = source / name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source_root / name, target)
            core = source / "crates/fdmr-compute/src/lib.rs"
            raw = core.read_bytes()
            assert raw.count(b"pub const MAX_DT: f64 = 60.0;") == 1
            core.write_bytes(raw.replace(b"pub const MAX_DT: f64 = 60.0;", f"pub const MAX_DT: f64 = {float(step)};".encode()))
            harness = source / "tools/validation/tracer_flush/src/main.rs"
            raw = harness.read_bytes()
            raw = raw.replace(b'"diagnostic_schema":2', b'"diagnostic_schema":3')
            token = b'        for p in arr(&m["days"]) { engine.load_day(&bytes(p)).unwrap(); }'
            assert raw.count(token) == 1
            raw = raw.replace(token, token + b'\n        engine.set_advection_tolerance(spec["advection_tolerance_m_per_60s"].as_f64());')
            token = b'            // Opt-in research diagnostics:'
            assert raw.count(token) == 1
            raw = raw.replace(token, b'''            let a=m.advection_diagnostics();
            row["advection"]=json!({"attempted":a.attempted,"completed":a.completed,"boundary_fallback":a.boundary_fallback,"dry_fallback":a.dry_fallback,"missing_field_fallback":a.missing_field_fallback,"exhausted_fallback":a.exhausted_fallback,"trials":a.trials,"rejected":a.rejected,"accepted_intervals":a.accepted_intervals,"time_splits":a.time_splits,"triangle_changes":a.triangle_changes,"max_accepted_error_ratio":a.max_accepted_error_ratio});
''' + token)
            harness.write_bytes(raw)
            manifest_path = out / ("source" + label + "-manifest.json")
            write(manifest_path, tree(source))
            target = out / ("target" + label)
            assert not target.exists()
            build_env = dict(env, FDMR_RESEARCH_SOURCE_SHA256=sha(manifest_path))
            command = ["/home/fdmr/.cargo/bin/cargo", "build", "--offline", "--locked", "--release", "--jobs", "1",
                       "--manifest-path", str(source / "tools/validation/tracer_flush/Cargo.toml"), "--target-dir", str(target)]
            began = time.monotonic()
            with (out / ("build" + label + ".log")).open("wb") as log:
                subprocess.run(command, env=build_env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=600)
            binary = target / "release/tracer-flush-audit"
            identity = json.loads(subprocess.check_output([str(binary), "--identity"], env=env))
            assert identity == {"internal_max_dt_s": step, "source_manifest_sha256": sha(manifest_path), "diagnostic_schema": 3}
            binaries[step] = binary
            receipt["builds"].append({"step_s": step, "command": command, "identity": identity,
                                      "sha256": sha(binary), "elapsed_s": time.monotonic() - began})
            write(out / "execution.json", receipt)
        (out / "specs").mkdir()
        (out / "runs").mkdir()
        configurations = [("legacy60", 60, None), ("legacy15", 15, None), ("legacy3p75", 3.75, None),
                          ("adaptive_1cm", 60, 0.01), ("adaptive_1mm", 60, 0.001)]
        for hour in (48, 72, 120):
            original = json.loads((old / "specs" / f"restart{hour}-case0.json").read_text())
            for label, step, tolerance in configurations:
                name = f"restart{hour}-{label}"
                spec = copy.deepcopy(original)
                spec["advection_tolerance_m_per_60s"] = tolerance
                for network in spec["networks"]:
                    for kind in ("channels", "nodes", "links"):
                        for path in network[kind]:
                            if path not in receipt["fields"]:
                                receipt["fields"][path] = sha(path)
                for mesh in spec["meshes"]:
                    for path in mesh["days"]:
                        if path not in receipt["fields"]:
                            receipt["fields"][path] = sha(path)
                spath, opath, lpath = out / "specs" / (name + ".json"), out / "runs" / (name + ".jsonl"), out / "runs" / (name + ".log")
                write(spath, spec)
                command = [str(binaries[step]), str(spath), str(opath)]
                began = time.monotonic()
                with lpath.open("wb") as log:
                    subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=300)
                initial = json.loads(lpath.read_text().splitlines()[0])
                assert initial["region_time"] == spec["start"]
                assert initial["native_initial"][0]["coordinate_bits"] == [spec["restart_coordinate_bits"]]
                assert all(m["time"] == spec["start"] for m in initial["native_initial"])
                assert all(not m["states"] for m in initial["native_initial"][1:])
                data = rows(opath)
                assert len(data) == 6
                exact = []
                for i, row in enumerate(data):
                    assert row["t"] == spec["start"] + (i + 1) * 3600 and row["hours"] == i + 1
                    assert row["released"] == row["in_water"] == row["accounted"] == 1
                    assert row["lost_at_join"] == row["unsupported_at_join"] == row["mesh_to_sea"] == 0
                    assert row["meshes"][0]["handed_on"] == 0
                    if tolerance is None and step in (60, 15):
                        exact.append(point(row) == point(reference[hour, step][i]))
                    a = row["meshes"][0]["advection"]
                    assert a["completed"] + sum(a[k] for k in ("boundary_fallback", "dry_fallback", "missing_field_fallback", "exhausted_fallback")) == a["attempted"]
                    assert a["max_accepted_error_ratio"] <= 1.0
                assert all(exact), (name, "default-off exact continuation failed")
                case = {"name": name, "restart_h": hour, "step_s": step, "tolerance": tolerance,
                        "initial_coordinate_bits": spec["restart_coordinate_bits"], "spec_sha256": sha(spath),
                        "output_sha256": sha(opath), "log_sha256": sha(lpath), "binary_sha256": sha(binaries[step]),
                        "elapsed_s": time.monotonic() - began, "exact_prior_continuation": exact,
                        "final_advection_diagnostics": data[-1]["meshes"][0]["advection"]}
                receipt["cases"].append(case)
                write(out / "execution.json", receipt)
                print(json.dumps({"case": name, "elapsed_s": case["elapsed_s"], "advection": case["final_advection_diagnostics"]}), flush=True)
        assert len(receipt["cases"]) == 15
        assert all(sha(path) == digest for path, digest in receipt["fields"].items())
        receipt["success"] = True
    except BaseException as error:
        receipt["error"] = repr(error)
        raise
    finally:
        receipt["elapsed_s"] = time.monotonic() - started
        receipt["finished_utc"] = dt.datetime.now(dt.UTC).isoformat()
        write(out / "execution.json", receipt)


if __name__ == "__main__":
    main()
