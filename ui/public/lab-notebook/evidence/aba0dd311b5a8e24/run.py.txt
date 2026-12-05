"""Frozen 24-case restart diagnostic; source copies and targets are isolated."""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import struct
import time


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def tree(root):
    return {p.relative_to(root).as_posix(): sha(p) for p in sorted(root.rglob("*"))
            if p.is_file() and "target" not in p.parts and "__pycache__" not in p.parts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).resolve().parent
    started = time.monotonic()
    receipt = {"success": False, "declared_sha256": sha(here / "amendment.json"),
               "executed_source_sha256": sha(__file__), "started_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
               "builds": [], "cases": [], "fields": {}}
    shutil.copy2(here / "amendment.json", out / "amendment.json")
    shutil.copy2(here / "coordinate-amendment.json", out / "coordinate-amendment.json")
    receipt["coordinate_amendment_sha256"] = sha(here / "coordinate-amendment.json")
    shutil.copy2(__file__, out / "executed-run.py")
    try:
        frozen = root / "component-sources-v2/repair"
        expected = json.loads((root / "repair-builds/input-source-manifest.json").read_text())
        if tree(frozen) != expected:
            raise ValueError("Frozen repair source differs")
        write(out / "frozen-source-manifest.json", expected)
        priorpath = root / "repair-isolation-runs/richmond_deep-00-advection-2027-inner15-storage0-repair.jsonl"
        prior = [json.loads(line) for line in priorpath.read_text().splitlines()]
        specpath = root / "repair-isolation-specs/richmond_deep-00-advection-2027-inner15-storage0-repair.json"
        original = json.loads(specpath.read_text())
        assert original["storage"] is False and original["parcels"] == 4096
        assert original["mesh_diffusivity"] == original["network_dispersion"] == 0
        assert original["node_diffusivity"] is False and "integration_step_s" not in original
        receipt["prior_trajectory_sha256"] = sha(priorpath)
        receipt["prior_specification_sha256"] = sha(specpath)
        shutil.copy2(priorpath, out / "prior-point-trajectory.jsonl")
        shutil.copy2(specpath, out / "prior-specification.json")
        for network in original["networks"]:
            for name in ("channels", "nodes", "links"):
                for path in network[name]:
                    receipt["fields"][path] = sha(path)
        for mesh in original["meshes"]:
            for path in mesh["days"]:
                receipt["fields"][path] = sha(path)
        env = dict(os.environ, CARGO_HOME="/home/fdmr/.cargo", RUSTUP_HOME="/home/fdmr/.rustup",
                   CARGO_BUILD_JOBS="1", RAYON_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        binaries = {}
        for step in (60, 30, 15, 7.5):
            label = str(step).replace(".", "p")
            source = out / ("source" + label)
            shutil.copytree(frozen, source)
            core = source / "crates/fdmr-compute/src/lib.rs"
            raw = core.read_bytes()
            assert raw.count(b"pub const MAX_DT: f64 = 60.0;") == 1
            core.write_bytes(raw.replace(b"pub const MAX_DT: f64 = 60.0;", f"pub const MAX_DT: f64 = {float(step)};".encode()))
            harness = source / "tools/validation/tracer_flush/src/main.rs"
            raw = harness.read_bytes()
            release_token = b'    let release=&spec["release"];'
            assert raw.count(release_token) == 1
            raw = raw.replace(release_token, b'''    let restart_xy=spec["restart_coordinate_bits"].as_array().map(|b| (f64::from_bits(b[0].as_str().unwrap().parse::<u64>().unwrap()),f64::from_bits(b[1].as_str().unwrap().parse::<u64>().unwrap())));
''' + release_token)
            xy_token = b'x:fl(&release["x"]),y:fl(&release["y"])'
            assert raw.count(xy_token) == 1
            raw = raw.replace(xy_token, b'x:restart_xy.map_or_else(||fl(&release["x"]),|p|p.0),y:restart_xy.map_or_else(||fl(&release["y"]),|p|p.1)')
            raw = raw.replace(b'"tagged_xy":tagged,', b'"coordinate_bits":wet.iter().map(|p|json!([p.0.to_bits().to_string(),p.1.to_bits().to_string()])).collect::<Vec<_>>(),"tagged_xy":tagged,')
            token = b'    let mut out=fs::File::create(&args[2]).unwrap();'
            assert raw.count(token) == 1
            hook = b'''    let native_initial:Vec<_>=meshes.iter().map(|m| {let m=m.borrow(); let states=m.parcel_states();json!({"time":m.time(),"states":states.iter().map(|p|json!([p.0,p.1,p.2])).collect::<Vec<_>>(),"coordinate_bits":states.iter().map(|p|json!([p.0.to_bits().to_string(),p.1.to_bits().to_string()])).collect::<Vec<_>>()})}).collect();
    eprintln!("{}",json!({"native_initial":native_initial,"region_time":region.time()}));
'''
            harness.write_bytes(raw.replace(token, hook + token))
            manifest = tree(source)
            changed = {name for name in manifest if manifest[name] != expected[name]}
            assert changed == ({"tools/validation/tracer_flush/src/main.rs"} | ({"crates/fdmr-compute/src/lib.rs"} if step != 60 else set()))
            mpath = out / ("source" + label + "-manifest.json")
            write(mpath, manifest)
            build_env = dict(env, FDMR_RESEARCH_SOURCE_SHA256=sha(mpath))
            target = out / ("target" + label)
            assert not target.exists()
            command = ["/home/fdmr/.cargo/bin/cargo", "build", "--offline", "--locked", "--release", "--jobs", "1",
                       "--manifest-path", str(source / "tools/validation/tracer_flush/Cargo.toml"), "--target-dir", str(target)]
            began = time.monotonic()
            with (out / ("build" + label + ".log")).open("wb") as log:
                subprocess.run(command, env=build_env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=600)
            binary = target / "release/tracer-flush-audit"
            identity = json.loads(subprocess.check_output([str(binary), "--identity"], env=env))
            assert identity == {"internal_max_dt_s": step, "source_manifest_sha256": sha(mpath), "diagnostic_schema": 2}
            binaries[step] = binary
            receipt["builds"].append({"step_s": step, "command": command, "identity": identity,
                                      "sha256": sha(binary), "elapsed_s": time.monotonic() - began})
            write(out / "execution.json", receipt)
            print(json.dumps({"built": step, "elapsed_s": time.monotonic() - began}), flush=True)
        (out / "specs").mkdir()
        (out / "runs").mkdir()
        for restart in (48, 72, 120):
            row = next(r for r in prior if r["hours"] == restart)
            bay = row["meshes"][0]
            xq, yq = bay["x_quantiles"], bay["diagnostics"]["y_quantiles"]
            assert xq[0] == xq[-1] and yq[0] == yq[-1] and bay["in_water"] == 4096
            configurations = [(step, 0.0, 0.0) for step in (60, 30, 15, 7.5)]
            configurations += [(7.5, x, y) for x, y in ((0.01, 0), (-0.01, 0), (0, 0.01), (0, -0.01))]
            for index, (step, dx, dy) in enumerate(configurations):
                name = f"restart{restart}-case{index}"
                spec = copy.deepcopy(original)
                spec.update(start=row["t"], end=row["t"] + 6 * 3600, parcels=1,
                            snapshot_hours=[1, 2, 3, 4, 5, 6], snapshot_max_tag=1)
                spec["release"]["x"], spec["release"]["y"] = xq[0] + dx, yq[0] + dy
                spec["restart_coordinate_bits"] = [str(struct.unpack(">Q", struct.pack(">d", value))[0]) for value in (xq[0] + dx, yq[0] + dy)]
                spath = out / "specs" / (name + ".json")
                write(spath, spec)
                opath = out / "runs" / (name + ".jsonl")
                logpath = out / "runs" / (name + ".log")
                command = [str(binaries[step]), str(spath), str(opath)]
                began = time.monotonic()
                with logpath.open("wb") as log:
                    subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=180)
                native = json.loads(logpath.read_text().splitlines()[0])
                assert native["region_time"] == row["t"]
                assert native["native_initial"][0] == {"time": row["t"], "states": [[xq[0] + dx, yq[0] + dy, -1]], "coordinate_bits": [spec["restart_coordinate_bits"]]}
                assert all(m["time"] == row["t"] and not m["states"] for m in native["native_initial"][1:])
                output = [json.loads(line) for line in opath.read_text().splitlines()]
                assert len(output) == 6
                exact = []
                for hour, item in enumerate(output, 1):
                    assert item["hours"] == hour and item["t"] == row["t"] + hour * 3600
                    assert abs(item["accounted"] - 1) <= 1e-10 and item["released"] == 1 and item["in_water"] == 1
                    assert item["lost_at_join"] == item["unsupported_at_join"] == item["mesh_to_sea"] == 0
                    m = item["meshes"][0]
                    assert m["handed_on"] == 0 and m["in_water"] == 1 and m["diagnostics"]["wet_count"] == 1
                    if step == 15 and dx == dy == 0:
                        old = next(r for r in prior if r["hours"] == restart + hour)["meshes"][0]
                        exact.append(m["x_quantiles"][0] == old["x_quantiles"][0] and
                                     m["diagnostics"]["y_quantiles"][0] == old["diagnostics"]["y_quantiles"][0])
                if exact and not all(exact):
                    raise ValueError("One-parcel continuation differs from original coordinate-identical cohort")
                case = {"name": name, "restart_h": restart, "step_s": step, "perturbation_m": [dx, dy],
                        "initial_xy": [xq[0] + dx, yq[0] + dy], "initial_t": row["t"], "command": command,
                        "spec_sha256": sha(spath), "output_sha256": sha(opath), "log_sha256": sha(logpath),
                        "binary_sha256": sha(binaries[step]), "elapsed_s": time.monotonic() - began,
                        "exact_prior_continuation": exact}
                receipt["cases"].append(case)
                write(out / "execution.json", receipt)
                print(json.dumps({"finished": name, "step_s": step, "elapsed_s": case["elapsed_s"]}), flush=True)
        assert len(receipt["cases"]) == 24
        assert all(sha(path) == digest for path, digest in receipt["fields"].items())
        receipt["success"] = True
    except BaseException as error:
        receipt["error"] = repr(error)
        raise
    finally:
        receipt["elapsed_s"] = time.monotonic() - started
        receipt["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        write(out / "execution.json", receipt)


if __name__ == "__main__":
    main()
