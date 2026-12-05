"""Check the bounded input-contract repairs against one sparse and one dense run."""
from __future__ import annotations

import argparse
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


def tree(root):
    return {p.relative_to(root).as_posix(): sha(p) for p in sorted(root.rglob("*")) if p.is_file()}


def write(path, data):
    Path(path).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tested", type=Path)
    parser.add_argument("benchmark", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    tested, baseline, out = args.tested.resolve(), args.benchmark.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).resolve().parent
    receipt = {"success": False, "commands": [], "cases": [], "excluded_output_fields": [],
               "runner_sha256": sha(__file__), "tested_execution_sha256": sha(tested / "execution.json")}
    began = time.monotonic()
    env = dict(os.environ, CARGO_HOME="/home/fdmr/.cargo", RUSTUP_HOME="/home/fdmr/.rustup", CARGO_BUILD_JOBS="1",
               RAYON_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    try:
        check = json.loads((tested / "execution.json").read_text())
        assert check["success"] and check["source_manifest"] == tree(tested / "source")
        reference = json.loads((baseline / "execution.json").read_text())
        assert reference["success"] and all(sha(p) == h for p, h in reference["fields"].items())
        receipt["fields"] = reference["fields"]
        source = out / "source"
        shutil.copytree(baseline / "source-optimized", source)
        for name in check["source_manifest"]:
            target = source / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(tested / "source" / name, target)
        manifest = out / "source-manifest.json"
        write(manifest, tree(source))
        env["FDMR_RESEARCH_SOURCE_SHA256"] = sha(manifest)
        target = out / "target"
        cargo = "/home/fdmr/.cargo/bin/cargo"

        def run(command, name, timeout=600):
            start = time.monotonic()
            with (out / (name + ".log")).open("wb") as log:
                result = subprocess.run(command, cwd=source, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=timeout, check=False)
            receipt["commands"].append({"command": command, "log": name + ".log", "returncode": result.returncode,
                                        "elapsed_s": time.monotonic() - start})
            assert result.returncode == 0, name

        run([cargo, "build", "--release", "--offline", "--locked", "--jobs", "1", "--manifest-path",
             str(source / "tools/validation/tracer_flush/Cargo.toml"), "--target-dir", str(target)], "build-native")
        binary = target / "release/tracer-flush-audit"
        receipt["identity"] = json.loads(subprocess.check_output([str(binary), "--identity"], env=env))
        assert receipt["identity"] == {"internal_max_dt_s": 60, "diagnostic_schema": 3, "source_manifest_sha256": sha(manifest)}
        receipt["binary_sha256"] = sha(binary)
        (out / "runs").mkdir()
        (out / "specs").mkdir()
        for name in ("restart120-adaptive_1mm", "richmond_deep-2027-adaptive_1mm"):
            spec = out / "specs" / (name + ".json")
            shutil.copyfile(baseline / "specs" / spec.name, spec)
            output = out / "runs" / (name + ".jsonl")
            resources = out / "runs" / (name + "-resources.json")
            run([sys.executable, str(here / "native_resource.py"), str(resources), str(binary), str(spec), str(output)], name, 1210)
            expected = sha(baseline / "reference" / output.name)
            assert sha(output) == expected, name
            receipt["cases"].append({"name": name, "output_sha256": sha(output), "reference_sha256": expected,
                                     "spec_sha256": sha(spec), "resources": json.loads(resources.read_text()), "complete_raw_parity": True})
        for package, extra in (("fdmr-py", []), ("fdmr-wasm", ["--target", "wasm32-unknown-unknown"])):
            run([cargo, "build", "--release", "--offline", "--locked", "-p", package,
                 "--target-dir", str(target), *extra], "build-" + package)
        run([sys.executable, str(here / "check_load_recovery.py"), str(target / "release/libfdmr_py.so"),
             str(out / "invalid-load-after"), "--expect-recovery"], "invalid-load-after")
        receipt["wasm_sha256"] = sha(target / "wasm32-unknown-unknown/release/fdmr_wasm.wasm")
        assert all(sha(p) == h for p, h in reference["fields"].items())
        receipt["success"] = True
    except BaseException as error:
        receipt["error"] = repr(error)
        raise
    finally:
        receipt["elapsed_s"] = time.monotonic() - began
        write(out / "execution.json", receipt)


if __name__ == "__main__":
    main()
