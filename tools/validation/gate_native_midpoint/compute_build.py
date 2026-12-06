"""Bounded external systemd service builds a frozen research source directory."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("source", type=Path)
    args = p.parse_args()
    root, source = args.root.resolve(), args.source.resolve()
    if not source.is_relative_to(root) or not source.is_dir():
        raise ValueError("source must be an existing frozen child directory")
    receipt = root / "build-final.json"
    if receipt.exists():
        raise ValueError("use a new build receipt; do not overwrite an attempt")
    state = {"status": "running", "source": str(source), "commands": []}
    def save():
        pending = receipt.with_suffix(".pending")
        pending.write_text(json.dumps(state, indent=2) + "\n")
        pending.replace(receipt)
    save()
    env = {**os.environ, "CARGO_BUILD_JOBS": "2", "RUST_TEST_THREADS": "1",
           "CARGO_TARGET_DIR": str(root / "target-a")}
    cargo = "/home/fdmr/.cargo/bin/cargo"
    def run(command, **extra):
        start = time.monotonic()
        row = {"command": command}
        state["commands"].append(row)
        save()
        result = subprocess.run(command, cwd=source, env={**env, **extra}, check=False, timeout=1200)
        row.update(returncode=result.returncode, wall_seconds=time.monotonic() - start)
        save()
        result.check_returncode()
    try:
        run([cargo, "fmt", "--all"])
        state["formatted_source_sha256"] = {
            str(path.relative_to(source)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted((source / "crates").rglob("*")) if path.is_file()}
        save()
        run([cargo, "clippy", "--offline", "-p", "fdmr-math", "-p", "fdmr-py", "--all-targets",
             "--features", "fdmr-math/hydraulic-midpoint,fdmr-py/hydraulic-midpoint", "--", "-D", "warnings"])
        run([cargo, "build", "--release", "--offline", "-p", "fdmr-py", "--features", "hydraulic-midpoint"])
        binary = root / "python-final/fdmr_py.so"
        binary.parent.mkdir(exist_ok=False)
        shutil.copyfile(root / "target-a/release/libfdmr_py.so", binary)
        state["binary"] = str(binary)
        state["binary_sha256"] = hashlib.sha256(binary.read_bytes()).hexdigest()
        save()
        run([sys.executable, "-m", "pytest", "--import-mode=importlib",
             "python/tests/test_layered_midpoint.py", "-q", "-p", "no:cacheprovider"],
            PYTHONPATH=str(binary.parent))
        run([cargo, "test", "--release", "--offline", "-p", "fdmr-math",
             "--features", "hydraulic-midpoint", "midpoint"])
        fixture = source / "crates/fdmr-math/tests/transport_baseline_identity.rs"
        fixture.parent.mkdir(exist_ok=True)
        shutil.copyfile(source / "tools/validation/gate_transport_candidate/baseline_identity.rs", fixture)
        baseline = (source / "tools/validation/gate_transport_candidate/evidence/native-b/baseline-identity-b.csv").read_bytes()
        for label, features in (("off", "layered"), ("on", "hydraulic-midpoint,hydraulic-diagnostics")):
            output = root / ("default-" + label + "-final.csv")
            run([cargo, "test", "--release", "--offline", "-p", "fdmr-math", "--features", features,
                 "--test", "transport_baseline_identity"], FDMR_IDENTITY_OUT=str(output))
            if output.read_bytes() != baseline:
                raise ValueError("default witness differs with feature " + label)
        state.update(status="passed", default_witness_records=len(baseline.splitlines()),
                     default_witness_sha256=hashlib.sha256(baseline).hexdigest())
    except BaseException as error:
        state.update(status="failed", error=repr(error))
        raise
    finally:
        save()


if __name__ == "__main__":
    main()
