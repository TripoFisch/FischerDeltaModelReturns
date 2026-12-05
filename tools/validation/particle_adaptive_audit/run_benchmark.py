"""Twelve declared frozen/optimized parity and CPU measurements; no new physics."""
from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def tree(root):
    return {p.relative_to(root).as_posix(): sha(p) for p in sorted(root.rglob("*")) if p.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("science", type=Path)
    parser.add_argument("tested", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    science, tested, out = args.science.resolve(), args.tested.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).resolve().parent
    receipt = {"success": False, "started_utc": dt.datetime.now(dt.UTC).isoformat(), "builds": [], "cases": [],
               "plan_sha256": sha(here / "plan.json"), "runner_sha256": sha(__file__), "excluded_output_fields": [],
               "resource_source_sha256": sha(here / "native_resource.py")}
    began = time.monotonic()
    env = dict(os.environ, CARGO_HOME="/home/fdmr/.cargo", RUSTUP_HOME="/home/fdmr/.rustup", CARGO_BUILD_JOBS="1",
               RAYON_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    for name in ("plan.json", "native_resource.py", "run_benchmark.py"):
        shutil.copyfile(here / name, out / name)
    for directory in ("specs", "runs", "reference"):
        (out / directory).mkdir()
    try:
        check = json.loads((tested / "execution.json").read_text())
        assert check["success"] and tree(tested / "source") == check["source_manifest"]
        original = json.loads((science / "clouds-attempt2/source-manifest.json").read_text())
        assert tree(science / "clouds-attempt2/source") == original
        binaries = {}
        for arm in ("frozen", "optimized"):
            source = out / ("source-" + arm)
            shutil.copytree(science / "clouds-attempt2/source", source)
            if arm == "optimized":
                for name in check["source_manifest"]:
                    target = source / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(tested / "source" / name, target)
            manifest = tree(source)
            changed = sorted(name for name in manifest if manifest[name] != original.get(name))
            expected = [] if arm == "frozen" else ["crates/fdmr-compute/src/mesh/adaptive.rs", "crates/fdmr-compute/src/mesh/adaptive/tests.rs", "crates/fdmr-compute/src/series.rs"]
            assert changed == expected and original.keys() <= manifest.keys(), changed
            mpath = out / ("source-" + arm + "-manifest.json")
            write(mpath, manifest)
            command = ["/home/fdmr/.cargo/bin/cargo", "build", "--release", "--offline", "--locked", "--jobs", "1",
                       "--manifest-path", str(source / "tools/validation/tracer_flush/Cargo.toml"), "--target-dir", str(out / ("target-" + arm))]
            with (out / ("build-" + arm + ".log")).open("wb") as log:
                subprocess.run(command, env=dict(env, FDMR_RESEARCH_SOURCE_SHA256=sha(mpath)), stdout=log, stderr=subprocess.STDOUT, timeout=600, check=True)
            binary = out / ("target-" + arm) / "release/tracer-flush-audit"
            identity = json.loads(subprocess.check_output([str(binary), "--identity"], env=env))
            assert identity == {"internal_max_dt_s": 60, "source_manifest_sha256": sha(mpath), "diagnostic_schema": 3}
            binaries[arm] = binary
            receipt["builds"].append({"arm": arm, "command": command, "identity": identity, "binary_sha256": sha(binary), "changed_sources": changed})
        selected = [(f"restart{hour}-adaptive_1mm", "restarts-attempt1", 6) for hour in (48, 72, 120)]
        selected += [("richmond_deep-2027-adaptive_1mm", "clouds-attempt2", 336),
                     ("chipps-2027-adaptive_1mm", "clouds-attempt2", 336),
                     ("richmond_deep-2027-legacy", "clouds-attempt2", 336)]
        fields = json.loads((science / "clouds-attempt2/execution.json").read_text())["fields"]
        assert all(sha(path) == digest for path, digest in fields.items())
        receipt["fields"] = fields
        cases = []
        for name, origin, hours in selected:
            spec = science / origin / "specs" / (name + ".json")
            reference = science / origin / "runs" / (name + ".jsonl")
            shutil.copyfile(spec, out / "specs" / spec.name)
            shutil.copyfile(reference, out / "reference" / reference.name)
            for arm in ("frozen", "optimized"):
                cases.append({"name": name, "arm": arm, "hours": hours, "spec_sha256": sha(spec), "reference_sha256": sha(reference)})

        def execute(case):
            label = case["arm"] + "-" + case["name"]
            output, logpath, resource = (out / "runs" / (label + suffix) for suffix in (".jsonl", ".log", "-resources.json"))
            command = [sys.executable, str(out / "native_resource.py"), str(resource), str(binaries[case["arm"]]), str(out / "specs" / (case["name"] + ".json")), str(output)]
            started = time.monotonic()
            with logpath.open("wb") as log:
                subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=1210, check=True)
            actual = sha(output)
            assert actual == case["reference_sha256"], (label, "complete raw scientific output differs from frozen study")
            return dict(case, output_sha256=actual, log_sha256=sha(logpath), resources_sha256=sha(resource),
                        resources=json.loads(resource.read_text()), elapsed_s=time.monotonic() - started, complete_raw_parity=True)

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            for future in concurrent.futures.as_completed([pool.submit(execute, case) for case in cases]):
                case = future.result()
                receipt["cases"].append(case)
                write(out / "execution.json", receipt)
                print(json.dumps({"finished": case["name"], "arm": case["arm"], "resources": case["resources"]}), flush=True)
        assert len(receipt["cases"]) == 12
        assert all(sha(path) == digest for path, digest in fields.items())
        receipt["success"] = True
    except BaseException as error:
        receipt["error"] = repr(error)
        raise
    finally:
        receipt["elapsed_s"] = time.monotonic() - began
        receipt["finished_utc"] = dt.datetime.now(dt.UTC).isoformat()
        write(out / "execution.json", receipt)


if __name__ == "__main__":
    main()
