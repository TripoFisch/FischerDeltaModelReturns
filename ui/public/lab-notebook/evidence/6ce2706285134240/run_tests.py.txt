"""Check the post-science refactor from an isolated frozen source archive."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import tarfile
import time
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    source = out / "source"
    source.mkdir()
    with tarfile.open(args.archive) as bundle:
        bundle.extractall(source, filter="data")
    env = dict(os.environ, CARGO_HOME="/home/fdmr/.cargo", RUSTUP_HOME="/home/fdmr/.rustup", CARGO_BUILD_JOBS="1",
               OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", RAYON_NUM_THREADS="1")
    cargo = "/home/fdmr/.cargo/bin/cargo"
    target = str(out / "target")
    commands = [[cargo, "fmt", "--all"],
                [cargo, "test", "--release", "--offline", "--locked", "--target-dir", target],
                [cargo, "clippy", "--offline", "--locked", "--all-targets", "--target-dir", target, "--", "-D", "warnings"],
                [cargo, "check", "--release", "--offline", "--locked", "-p", "fdmr-wasm", "--target", "wasm32-unknown-unknown", "--target-dir", target]]
    receipt = {"success": False, "commands": [], "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "archive_sha256": hashlib.sha256(args.archive.read_bytes()).hexdigest()}
    started = time.monotonic()
    try:
        for index, command in enumerate(commands):
            with (out / f"{index}.log").open("wb") as log:
                run = subprocess.run(command, cwd=source, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=600, check=False)
            receipt["commands"].append({"command": command, "returncode": run.returncode})
            if run.returncode:
                raise RuntimeError(f"command{index} failed:{run.returncode}")
        receipt["success"] = True
    finally:
        receipt["elapsed_s"] = time.monotonic() - started
        receipt["source_manifest"] = {p.relative_to(source).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(source.rglob("*")) if p.is_file()}
        (out / "execution.json").write_text(json.dumps(receipt, indent=2) + "\n")


if __name__ == "__main__":
    main()
