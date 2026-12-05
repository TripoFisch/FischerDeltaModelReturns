"""Run the final, predeclared 18-cloud comparison with unchanged outer clocks."""
from __future__ import annotations

import argparse
import concurrent.futures
import copy
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from run_restarts import rows, sha, tree, write


def legacy_rows(values):
    values = copy.deepcopy(values)
    for row in values:
        for mesh in row["meshes"]:
            mesh.pop("advection", None)
            mesh.get("diagnostics", {}).pop("coordinate_bits", None)
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("restarts", type=Path)
    parser.add_argument("prior", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    restarts, prior, out = args.restarts.resolve(), args.prior.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).resolve().parent
    started = time.monotonic()
    receipt = {"success": False, "started_utc": dt.datetime.now(dt.UTC).isoformat(), "cases": [], "fields": {},
               "plan_sha256": sha(here / "cloud-plan.json"), "executed_source_sha256": sha(__file__),
               "helper_source_sha256": sha(here / "run_restarts.py"), "restart_execution_sha256": sha(restarts / "execution.json")}
    shutil.copyfile(here / "cloud-plan.json", out / "plan.json")
    shutil.copyfile(__file__, out / "executed-run.py")
    shutil.copyfile(here / "run_restarts.py", out / "run_restarts.py")
    shutil.copyfile(here / "native_resource.py", out / "native_resource.py")
    receipt["resource_source_sha256"] = sha(here / "native_resource.py")
    env = dict(os.environ, CARGO_HOME="/home/fdmr/.cargo", RUSTUP_HOME="/home/fdmr/.rustup",
               CARGO_BUILD_JOBS="1", RAYON_NUM_THREADS="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    try:
        assert json.loads((restarts / "execution.json").read_text())["success"]
        original_manifest = json.loads((restarts / "source60-manifest.json").read_text())
        assert tree(restarts / "source60") == original_manifest
        source = out / "source"
        shutil.copytree(restarts / "source60", source)
        harness = source / "tools/validation/tracer_flush/src/main.rs"
        raw = harness.read_bytes()
        token = b'"coordinate_bits":wet.iter().map('
        assert raw.count(token) == 1
        harness.write_bytes(raw.replace(token, b'"coordinate_bits":wet.iter().take(1).map('))
        manifest = tree(source)
        assert {name for name in manifest if manifest[name] != original_manifest[name]} == {"tools/validation/tracer_flush/src/main.rs"}
        manifest_path = out / "source-manifest.json"
        write(manifest_path, manifest)
        command = ["/home/fdmr/.cargo/bin/cargo", "build", "--offline", "--locked", "--release", "--jobs", "1",
                   "--manifest-path", str(source / "tools/validation/tracer_flush/Cargo.toml"), "--target-dir", str(out / "target")]
        with (out / "build.log").open("wb") as log:
            subprocess.run(command, env=dict(env, FDMR_RESEARCH_SOURCE_SHA256=sha(manifest_path)), stdout=log, stderr=subprocess.STDOUT, check=True, timeout=600)
        binary = out / "target/release/tracer-flush-audit"
        identity = json.loads(subprocess.check_output([str(binary), "--identity"], env=env))
        assert identity == {"internal_max_dt_s": 60, "source_manifest_sha256": sha(manifest_path), "diagnostic_schema": 3}
        receipt["build"] = {"identity": identity, "binary_sha256": sha(binary), "command": command}
        for directory in ("specs", "runs", "reference"):
            (out / directory).mkdir()
        cases = []
        for site in ("richmond_deep", "chipps"):
            for seed in (2027, 2028, 2029):
                oldname = f"{site}-00-diffusive-{seed}-inner60-storage1-repair"
                original_path = prior / "repair-dye-specs" / (oldname + ".json")
                spec = json.loads(original_path.read_text())
                assert spec["storage"] is True and spec["parcels"] == 4096 and spec["end"] - spec["start"] == 336 * 3600
                assert spec["seed"] == seed and spec["track_gate"] is True and "integration_step_s" not in spec
                shutil.copyfile(original_path, out / "reference" / (oldname + ".json"))
                shutil.copyfile(prior / "repair-dye-runs" / (oldname + ".jsonl"), out / "reference" / (oldname + ".jsonl"))
                for network in spec["networks"]:
                    for kind in ("channels", "nodes", "links"):
                        for path in network[kind]:
                            if path not in receipt["fields"]:
                                receipt["fields"][path] = sha(path)
                for mesh in spec["meshes"]:
                    for path in mesh["days"]:
                        if path not in receipt["fields"]:
                            receipt["fields"][path] = sha(path)
                for label, tolerance in (("legacy", None), ("adaptive_1cm", 0.01), ("adaptive_1mm", 0.001)):
                    name = f"{site}-{seed}-{label}"
                    current = copy.deepcopy(spec)
                    current["advection_tolerance_m_per_60s"] = tolerance
                    spath = out / "specs" / (name + ".json")
                    write(spath, current)
                    cases.append({"name": name, "site": site, "seed": seed, "policy": label, "tolerance": tolerance,
                                  "spec_sha256": sha(spath), "reference_name": oldname})

        def execute(case):
            name = case["name"]
            spath, opath, lpath, rpath = (out / "specs" / (name + ".json"), out / "runs" / (name + ".jsonl"),
                                        out / "runs" / (name + ".log"), out / "runs" / (name + "-resources.json"))
            command = [sys.executable, str(out / "native_resource.py"), str(rpath), str(binary), str(spath), str(opath)]
            began = time.monotonic()
            with lpath.open("wb") as log:
                subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=1210)
            data = rows(opath)
            assert len(data) == 336
            for index, row in enumerate(data):
                assert row["hours"] == index + 1
                assert row["released"] == row["accounted"] == 4096
                assert row["lost_at_join"] == row["unsupported_at_join"] == 0
                for mesh in row["meshes"]:
                    a = mesh["advection"]
                    assert a["attempted"] == a["completed"] + sum(a[k] for k in ("boundary_fallback", "dry_fallback", "missing_field_fallback", "exhausted_fallback"))
                    assert a["max_accepted_error_ratio"] <= 1.0
            exact = case["policy"] != "legacy" or legacy_rows(data) == rows(out / "reference" / (case["reference_name"] + ".jsonl"))
            assert exact, (name, "fresh legacy differs from repaired cohort")
            return dict(case, elapsed_s=time.monotonic() - began, output_sha256=sha(opath), log_sha256=sha(lpath),
                        resources_sha256=sha(rpath), resources=json.loads(rpath.read_text()),
                        legacy_parity=exact if case["policy"] == "legacy" else None,
                        final_advection=[mesh["advection"] for mesh in data[-1]["meshes"]])

        for phase in ("legacy", "adaptive"):
            selected = [case for case in cases if (case["policy"] == "legacy") == (phase == "legacy")]
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
                futures = [pool.submit(execute, case) for case in selected]
                for future in concurrent.futures.as_completed(futures):
                    result = future.result()
                    receipt["cases"].append(result)
                    write(out / "execution.json", receipt)
                    print(json.dumps({"finished": result["name"], "elapsed_s": result["elapsed_s"], "resources": result["resources"]}), flush=True)
        assert len(receipt["cases"]) == 18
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
