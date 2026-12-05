"""Frozen, bounded particle repair builds and replays; never changes live sources."""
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
SITES = ("chipps", "delta", "richmond_deep", "gate_inside")
STEPS = (60, 30, 15)
SNAPSHOTS = (24, 48, 72, 168, 240, 318, 336)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False)+"\n")


def environment():
    result = dict(os.environ, CARGO_HOME="/home/fdmr/.cargo", RUSTUP_HOME="/home/fdmr/.rustup", CARGO_BUILD_JOBS="1")
    for key in ("RAYON_NUM_THREADS", "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        result[key] = "1"
    return result


def tree(root):
    return {p.relative_to(root).as_posix(): sha(p) for p in sorted(root.rglob("*"))
            if p.is_file() and "target" not in p.parts and "__pycache__" not in p.parts}


def cases(cohort):
    if cohort == "isolation":
        return [(s, 0, "advection", 2027, step, storage) for s in ("chipps", "richmond_deep")
                for step in STEPS for storage in (True, False)]
    if cohort == "dye":
        return [(s, phase, "diffusive", seed, 60, True) for s in SITES for phase in (0, 6, 12, 18)
                for seed in (2027, 2028, 2029)]
    if cohort == "refinement":
        return [(s, 0, "diffusive", seed, step, True) for s in SITES for seed in (2027, 2028, 2029)
                for step in (30, 15)]
    if cohort == "attribution":
        return [(s, 0, "advection", 2027, step, True) for s in ("chipps", "richmond_deep") for step in (30, 15)]
    if cohort == "integrity":
        return [(s, 0, "advection", 2027, step, True) for s in ("chipps", "richmond_deep") for step in STEPS]
    raise ValueError("Unknown fixed cohort")


def build(args):
    args.out.mkdir(parents=True, exist_ok=False)
    source_manifest = tree(args.source)
    write(args.out/"input-source-manifest.json", source_manifest)
    receipt = {"branch": args.branch, "input_source": str(args.source.resolve()),
               "input_source_manifest_sha256": sha(args.out/"input-source-manifest.json"),
               "plan_sha256": sha(HERE/"plan.json"), "source_sha256": sha(__file__), "builds": [], "success": False}
    args.cache.mkdir(parents=True, exist_ok=True)
    (args.out/"bin").mkdir()
    for step in STEPS:
        source = args.out/f"source{step}"
        shutil.copytree(args.source, source, ignore=shutil.ignore_patterns("target", "__pycache__"))
        path = source/"crates/fdmr-compute/src/lib.rs"
        original = b"pub const MAX_DT: f64 = 60.0;"
        if path.read_bytes().count(original) != 1:
            raise ValueError("Research source is not unchanged production MAX_DT60")
        if step != 60:
            path.write_bytes(path.read_bytes().replace(original, f"pub const MAX_DT: f64 = {step}.0;".encode()))
        manifest = tree(source)
        changed = [key for key in manifest if source_manifest[key] != manifest[key]]
        if changed != ([] if step == 60 else ["crates/fdmr-compute/src/lib.rs"]):
            raise ValueError("Unexpected research source mutation")
        write(args.out/f"source{step}-manifest.json", manifest)
        target = args.cache/f"{args.branch}-inner{step}"
        if target.exists():
            raise ValueError("Each branch and inner step requires a fresh isolated Cargo target")
        build_env = environment()
        build_env["FDMR_RESEARCH_SOURCE_SHA256"] = sha(args.out/f"source{step}-manifest.json")
        command = ["/home/fdmr/.cargo/bin/cargo", "build", "--offline", "--locked", "--release", "--jobs", "1",
                   "--manifest-path", str(source/"tools/validation/tracer_flush/Cargo.toml"), "--target-dir", str(target)]
        began = time.monotonic()
        with (args.out/f"build{step}.log").open("wb") as stream:
            subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, env=build_env, timeout=600, check=True)
        binary = args.out/"bin"/f"tracer-{step}"
        shutil.copy2(target/"release/tracer-flush-audit", binary)
        binary.chmod(0o555)
        identity = json.loads(subprocess.check_output([str(binary.resolve()), "--identity"], env=environment(), timeout=10))
        if identity != {"internal_max_dt_s": step, "source_manifest_sha256": build_env["FDMR_RESEARCH_SOURCE_SHA256"], "diagnostic_schema": 2}:
            raise ValueError("Compiled native identity differs from the declared source or timestep")
        receipt["builds"].append({"inner_s": step, "binary": str(binary.resolve()), "sha256": sha(binary),
                                  "source_manifest_sha256": sha(args.out/f"source{step}-manifest.json"),
                                  "command": command, "identity": identity, "elapsed_s": time.monotonic()-began})
        write(args.out/"builds.json", receipt)
        print(json.dumps({"built": args.branch, "inner_s": step, "sha256": sha(binary)}), flush=True)
    receipt["success"] = True
    write(args.out/"builds.json", receipt)


def prepare(args):
    args.out.mkdir(parents=True, exist_ok=False)
    priorpath = args.prior/"eval-i2-specs/receipt.json"
    prior = json.loads(priorpath.read_text())
    builds = json.loads((args.builds/"builds.json").read_text())
    if builds.get("success") is not True or builds["plan_sha256"] != sha(HERE/"plan.json"):
        raise ValueError("Frozen successful build required")
    lookup = {x["inner_s"]: x for x in builds["builds"]}
    priorcases = {x["name"]: x for x in prior["cases"]}
    result = {"created_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "branch": builds["branch"],
              "cohort": args.cohort, "plan_sha256": sha(HERE/"plan.json"), "source_sha256": sha(__file__),
              "prior_receipt_sha256": sha(priorpath), "build_receipt_sha256": sha(args.builds/"builds.json"),
              "cases": [], "fields": {}}
    for site, phase, mode, seed, step, storage in cases(args.cohort):
        oldname = f"{site}-{phase:02d}-{mode}-{seed}-control"
        old = priorcases[oldname]
        source = Path(old["file"])
        if sha(source) != old["sha256"]:
            raise ValueError("Prior frozen specification changed")
        spec = json.loads(source.read_text())
        if spec["parcels"] != 4096 or spec["storage"] is not True or "integration_step_s" in spec:
            raise ValueError("Prior comparison setup differs")
        if (spec["end"]-spec["start"])/3600 != 336-phase:
            raise ValueError("Source support differs")
        for network in spec["networks"]:
            for key in ("channels", "nodes", "links"):
                for field in network[key]:
                    if field not in result["fields"]:
                        result["fields"][field] = sha(field)
        for mesh in spec["meshes"]:
            for field in mesh["days"]:
                if field not in result["fields"]:
                    result["fields"][field] = sha(field)
        spec["storage"] = storage
        spec.update(particle_diagnostics=True, snapshot_hours=[h for h in SNAPSHOTS if h <= 336-phase], snapshot_max_tag=128)
        name = f"{site}-{phase:02d}-{mode}-{seed}-inner{step}-storage{int(storage)}-{builds['branch']}"
        file = args.out/(name+".json")
        file.write_text(json.dumps(spec, separators=(",", ":"), allow_nan=False)+"\n")
        binary = lookup[step]
        result["cases"].append({"name": name, "site": site, "phase_hour": phase, "mode": mode, "seed": seed,
                                "inner_s": step, "storage": storage, "branch": builds["branch"], "duration_h": 336-phase,
                                "file": str(file.resolve()), "sha256": sha(file), "binary": binary["binary"],
                                "binary_sha256": binary["sha256"], "prior_name": oldname, "prior_spec_sha256": sha(source)})
    write(args.out/"receipt.json", result)
    print(json.dumps({"prepared": len(result["cases"]), "branch": builds["branch"], "cohort": args.cohort}), flush=True)


def execute(args):
    path = args.specs/"receipt.json"
    specs = json.loads(path.read_text())
    expected = cases(specs["cohort"])
    actual = [(c["site"], c["phase_hour"], c["mode"], c["seed"], c["inner_s"], c["storage"]) for c in specs["cases"]]
    if actual != expected or specs["plan_sha256"] != sha(HERE/"plan.json"):
        raise ValueError("Declared cohort or plan changed")
    if not 1 <= args.workers <= 4:
        raise ValueError("Bounded maximum4 workers")
    for field, expected_sha in specs["fields"].items():
        if sha(field) != expected_sha:
            raise ValueError("Frozen source field changed")
    for case in specs["cases"]:
        if sha(case["file"]) != case["sha256"] or sha(case["binary"]) != case["binary_sha256"]:
            raise ValueError("Spec/binary changed before launch")
    args.out.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    def one(case):
        output = args.out/(case["name"]+".jsonl")
        log = args.out/(case["name"]+".log")
        command = [case["binary"], case["file"], str(output)]
        began = time.monotonic()
        with log.open("wb") as stream:
            try:
                status = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, env=environment(), timeout=1800).returncode
                error = None
            except subprocess.TimeoutExpired:
                status, error = -1, "30-minute per-case time bound"
        result = {"name": case["name"], "command": command, "exit_code": status, "error": error,
                  "elapsed_s": time.monotonic()-began, "spec_sha256": sha(case["file"]), "binary_sha256": sha(case["binary"]),
                  "output_sha256": sha(output) if output.exists() else None, "log_sha256": sha(log)}
        print(json.dumps({"finished": case["name"], "exit_code": status, "elapsed_s": result["elapsed_s"]}), flush=True)
        return result
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(one, specs["cases"]))
    receipt = {"success": all(r["exit_code"] == 0 for r in results), "cases": results, "workers": args.workers,
               "elapsed_s": time.monotonic()-started, "source_sha256": sha(__file__), "plan_sha256": sha(HERE/"plan.json"),
               "spec_receipt_sha256": sha(path), "completed_utc": dt.datetime.now(dt.timezone.utc).isoformat()}
    write(args.out/"execution.json", receipt)
    if not receipt["success"]:
        raise ValueError("Incomplete declared cohort; preserve failure and do not score partial outcomes")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    buildp = commands.add_parser("build")
    buildp.add_argument("--source", type=Path, required=True)
    buildp.add_argument("--out", type=Path, required=True)
    buildp.add_argument("--cache", type=Path, required=True)
    buildp.add_argument("--branch", choices=("baseline", "repair", "shoreline_only", "storage_only"), required=True)
    prep = commands.add_parser("prepare")
    prep.add_argument("--prior", type=Path, required=True)
    prep.add_argument("--builds", type=Path, required=True)
    prep.add_argument("--out", type=Path, required=True)
    prep.add_argument("--cohort", choices=("isolation", "dye", "refinement", "attribution", "integrity"), required=True)
    run = commands.add_parser("execute")
    run.add_argument("--specs", type=Path, required=True)
    run.add_argument("--out", type=Path, required=True)
    run.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    {"build": build, "prepare": prepare, "execute": execute}[args.command](args)


if __name__ == "__main__":
    main()
