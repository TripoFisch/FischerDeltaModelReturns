"""Reproduce five old shoreline failures, then corrected compute tests and Clippy."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tarfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    for name, expected in json.loads((here / "manifest.json").read_text())["files"].items():
        actual = hashlib.sha256((here / name).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError("Evidence hash mismatch: " + name)
    cargo = shutil.which("cargo")
    if cargo is None:
        raise RuntimeError("Cargo must be installed and on PATH")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    source = output / "source"
    source.mkdir()
    with tarfile.open(here / "evidence/source-before.tar.gz") as archive:
        archive.extractall(source, filter="data")
    module = source / "crates/fdmr-compute/src/mesh/mod.rs"
    original = module.read_bytes()
    token = b"t.centroid(i).0 > 500.0"
    if original.count(token) != 1:
        raise ValueError("The frozen source test helper differs")
    module.write_bytes(original.replace(token, b"t.triangle_centre(i).0 > 500.0"))
    geometry = source / "crates/fdmr-compute/src/mesh/geometry.rs"
    env = dict(os.environ, CARGO_BUILD_JOBS="1", RAYON_NUM_THREADS="1",
               OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    common = ["--locked", "--jobs", "1", "-p", "fdmr-compute",
              "--target-dir", str(output / "target")]
    if args.offline:
        common.append("--offline")
    receipt = []
    for variant in ("before", "after"):
        geometry.write_bytes((here / f"evidence/geometry-{variant}.rs").read_bytes())
        command = [cargo, "test", "--release", *common]
        if variant == "before":
            command += ["shoreline_tests"]
        command += ["--", "--nocapture"]
        completed = subprocess.run(command, cwd=source, env=env, capture_output=True, timeout=600)
        log = completed.stdout + completed.stderr
        (output / f"{variant}.log").write_bytes(log)
        expected = 101 if variant == "before" else 0
        required = b"0 passed; 5 failed" if variant == "before" else b"99 passed; 0 failed"
        if completed.returncode != expected or required not in log:
            raise RuntimeError(f"Unexpected {variant} result; see {output / (variant + '.log')}")
        receipt.append({"variant": variant, "command": command, "returncode": completed.returncode,
                        "log_sha256": hashlib.sha256(log).hexdigest()})
    command = [cargo, "clippy", *common, "--all-targets", "--", "-D", "warnings"]
    completed = subprocess.run(command, cwd=source, env=env, capture_output=True, timeout=600)
    log = completed.stdout + completed.stderr
    (output / "clippy.log").write_bytes(log)
    if completed.returncode != 0:
        raise RuntimeError("Clippy failed; see " + str(output / "clippy.log"))
    receipt.append({"variant": "clippy", "command": command, "returncode": 0,
                    "log_sha256": hashlib.sha256(log).hexdigest()})
    (output / "execution.json").write_text(json.dumps({"success": True, "checks": receipt}, indent=2) + "\n")
    print(json.dumps({"success": True, "old_failed": 5, "new_passed": 99}))


if __name__ == "__main__":
    main()
