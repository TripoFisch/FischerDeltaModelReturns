"""Four fixed research-only inner-step/exchange isolations; no live code changes."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time

HERE = Path(__file__).resolve().parent
SITES = ("chipps", "richmond_deep")
STEPS = (30, 15)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")


def source_tree(root):
    return {p.relative_to(root).as_posix(): sha(p) for p in sorted(root.rglob("*")) if p.is_file()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    plan = json.loads((HERE/"plan.json").read_text())
    write(out/"declaration.json", {"plan": plan, "plan_sha256": sha(HERE/"plan.json"), "run_source_sha256": sha(__file__)})
    start = time.monotonic()
    receipt = {"success": False, "source": str(root/"native-i6"), "builds": [], "cases": [], "specs": []}
    try:
        specs = out/"specs"
        specs.mkdir()
        for site in SITES:
            base = root/"eval-i2-specs"/f"{site}-00-advection-2027-control.json"
            data = json.loads(base.read_text())
            expected = {"seed": 2027, "parcels": 4096, "storage": True, "mesh_diffusivity": 0,
                        "network_dispersion": 0, "node_diffusivity": False, "track_gate": True}
            if any(data.get(k) != v for k, v in expected.items()) or "integration_step_s" in data or data["end"]-data["start"] != 336*3600:
                raise ValueError("Fixed full-run control specification differs")
            for step in (60, 30, 15):
                previous = root/"eval-i2-convergence-specs"/f"{site}-00-advection-2027-control-dt{step}.json"
                other = json.loads(previous.read_text())
                if other.pop("integration_step_s", None) != step or other != data:
                    raise ValueError("Coupled and full-run specs differ beyond the declared integration override")
            for step in STEPS:
                name = f"{site}-inner{step}-exchange300"
                path = specs/(name+".json")
                shutil.copy2(base, path)
                receipt["specs"].append({"site": site, "step": step, "name": name, "path": str(path), "sha256": sha(path), "original": str(base)})
        write(out/"specification-receipt.json", receipt["specs"])
        frozen = root/"native-i6"
        bins = out/"bin"
        bins.mkdir()
        original_max = frozen/"crates/fdmr-compute/src/lib.rs"
        old = b"pub const MAX_DT: f64 = 60.0;"
        if original_max.read_bytes().count(old) != 1:
            raise ValueError("Frozen source MAX_DT identity differs")
        env = dict(os.environ, CARGO_BUILD_JOBS="1", RAYON_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
                   CARGO_HOME="/home/fdmr/.cargo", RUSTUP_HOME="/home/fdmr/.rustup")
        for step in STEPS:
            source = out/f"source{step}"
            source.mkdir()
            for name in ("Cargo.toml", "Cargo.lock"):
                if (frozen/name).is_file():
                    shutil.copy2(frozen/name, source/name)
            shutil.copytree(frozen/"crates", source/"crates", ignore=shutil.ignore_patterns("target", "__pycache__"))
            shutil.copytree(frozen/"tools/validation/tracer_flush", source/"tools/validation/tracer_flush", ignore=shutil.ignore_patterns("target"))
            before = source_tree(source)
            changed = source/"crates/fdmr-compute/src/lib.rs"
            changed.write_bytes(changed.read_bytes().replace(old, f"pub const MAX_DT: f64 = {step}.0;".encode()))
            after = source_tree(source)
            differences = [k for k in before if before[k] != after[k]]
            if differences != ["crates/fdmr-compute/src/lib.rs"]:
                raise ValueError("Research source changes exceeded one MAX_DT constant")
            write(out/f"source{step}-manifest.json", {"before_sha256": before, "after_sha256": after, "only_changed": differences})
            command = ["/home/fdmr/.cargo/bin/cargo", "build", "--offline", "--locked", "--release", "--jobs", "1", "--manifest-path",
                       str(source/"tools/validation/tracer_flush/Cargo.toml"), "--target-dir", str(root/"target")]
            began = time.monotonic()
            with (out/f"build{step}.log").open("w") as log:
                subprocess.run(command, cwd=source, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=180, check=True)
            binary = bins/f"tracer-flush-inner{step}"
            shutil.copy2(root/"target/release/tracer-flush-audit", binary)
            binary.chmod(0o555)
            build = {"step": step, "command": command, "elapsed_s": time.monotonic()-began, "binary": str(binary),
                     "binary_sha256": sha(binary), "source_manifest_sha256": sha(out/f"source{step}-manifest.json")}
            receipt["builds"].append(build)
            write(out/"execution.json", receipt)
            print(json.dumps({"built": step, "elapsed_s": build["elapsed_s"], "binary_sha256": build["binary_sha256"]}), flush=True)
        runs = out/"runs"
        runs.mkdir()
        def case(spec):
            binary = bins/f"tracer-flush-inner{spec['step']}"
            path = runs/(spec["name"]+".jsonl")
            command = [str(binary), spec["path"], str(path)]
            began = time.monotonic()
            with (runs/(spec["name"]+".log")).open("w") as log:
                result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, timeout=240)
            value = {**spec, "command": command, "exit_code": result.returncode, "elapsed_s": time.monotonic()-began,
                     "output_sha256": sha(path) if path.is_file() else None, "binary_sha256": sha(binary)}
            print(json.dumps({"finished": spec["name"], "exit_code": result.returncode, "elapsed_s": value["elapsed_s"]}), flush=True)
            return value
        # Longer15-second cases first; order is operational, not score-dependent.
        ordered = sorted(receipt["specs"], key=lambda x: (x["step"], x["site"]))
        with ThreadPoolExecutor(max_workers=2) as executor:
            receipt["cases"] = list(executor.map(case, ordered))
        receipt["success"] = all(x["exit_code"] == 0 for x in receipt["cases"]) and len(receipt["cases"]) == 4
        receipt["elapsed_s"] = time.monotonic()-start
        receipt["completed_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        write(out/"execution.json", receipt)
        if not receipt["success"]:
            raise ValueError("At least one declared isolation case failed")
    except Exception as error:
        receipt["error"] = {"type": type(error).__name__, "message": str(error)}
        receipt["elapsed_s"] = time.monotonic()-start
        write(out/"execution.json", receipt)
        raise


if __name__ == "__main__":
    main()
