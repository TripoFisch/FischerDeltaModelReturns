"""Fresh unchanged controls on the isolated cubic-capable binary; never candidates."""

from __future__ import annotations

import argparse
import concurrent.futures
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location(
    "original_dye_support_audit", HERE.parent / "run_baseline.py"
)
BASE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(BASE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ["prior", "build", "out"]:
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    began = time.monotonic()
    prior = json.loads((args.prior / "execution.json").read_text())
    build = json.loads(args.build.read_text())
    record = build["binaries"]["tracer-flush-audit"]
    binary = Path(record["path"])
    env = dict(
        os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1"
    )
    identity = json.loads(subprocess.check_output([str(binary), "--identity"], env=env))
    if (
        identity != record["identity"]
        or BASE.sha(binary) != record["sha256"]
        or identity["internal_max_dt_s"] != 60
        or identity["research_cubic_sampler"] is not True
        or identity["source_manifest_sha256"] != build["source_manifest_sha256"]
    ):
        raise ValueError("Exact isolated binary/runtime identity required")
    if not prior["success"] or len(prior["cases"]) != 8 or len(prior["fields"]) != 105:
        raise ValueError("Expected complete original eight matched controls")
    for path, digest in prior["fields"].items():
        if BASE.sha(path) != digest:
            raise ValueError("Frozen forcing changed")
    for folder in ["specs", "runs"]:
        (args.out / folder).mkdir()
    wrapper = args.out / "native_resource.py"
    shutil.copyfile(args.prior / "native_resource.py", wrapper)
    receipt = {
        "success": False,
        "scope": __doc__,
        "build": build,
        "prior_execution_sha256": BASE.sha(args.prior / "execution.json"),
        "plan_sha256": BASE.sha(HERE.parent / "p3-native-plan.json"),
        "runner_sha256": BASE.sha(__file__),
        "support_audit_sha256": BASE.sha(HERE.parent / "run_baseline.py"),
        "fields": prior["fields"],
        "cases": [],
    }
    try:
        cases = []
        for case in prior["cases"]:
            name = case["name"]
            path = args.prior / "specs" / (name + ".json")
            if BASE.sha(path) != case["spec_sha256"]:
                raise ValueError("Original specification changed")
            spec = json.loads(path.read_text())
            if any(mesh.get("cubic") or mesh.get("views") for mesh in spec["meshes"]):
                raise ValueError("This executor runs unchanged baseline controls only")
            shutil.copyfile(path, args.out / "specs" / path.name)
            cases.append(case)
        BASE.write(
            args.out / "preflight.json",
            {
                "cases": cases,
                "build": build,
                "fields": prior["fields"],
                "resources": {
                    "workers": 2,
                    "per_case_address_space_bytes": 2 * 1024**3,
                },
            },
        )

        def run(case):
            name = case["name"]
            path, output = (
                args.out / "specs" / (name + ".json"),
                args.out / "runs" / (name + ".jsonl"),
            )
            resource_path = args.out / "runs" / (name + "-resources.json")
            with (args.out / "runs" / (name + ".log")).open("wb") as log:
                subprocess.run(
                    [
                        sys.executable,
                        str(wrapper),
                        str(resource_path),
                        str(binary),
                        str(path),
                        str(output),
                    ],
                    env=env,
                    stdout=log,
                    stderr=subprocess.STDOUT,
                    check=True,
                    timeout=1210,
                )
            data, spec = BASE.rows(output), json.loads(path.read_text())
            tags_path = Path(str(output) + ".support.json")
            tags = json.loads(tags_path.read_text())
            BASE.audit(data, spec, tags)
            old = args.prior / "runs" / output.name
            if BASE.sha(old) != case["output_sha256"]:
                raise ValueError("Prior raw control changed")
            if data != BASE.rows(old):
                raise ValueError(
                    "Cubic-capable binary changed legacy control trajectories or ledgers"
                )
            old_tags = args.prior / "runs" / (output.name + ".support.json")
            if BASE.sha(old_tags) != case["support_tags_sha256"] or tags != json.loads(
                old_tags.read_text()
            ):
                raise ValueError(
                    "Cubic-capable binary changed legacy support histories"
                )
            return {
                "name": name,
                "site": case["site"],
                "mode": case["mode"],
                "seed": case["seed"],
                "spec_sha256": BASE.sha(path),
                "output_sha256": BASE.sha(output),
                "support_tags_sha256": BASE.sha(tags_path),
                "exact_legacy_parity": True,
                "resources": json.loads(resource_path.read_text()),
            }

        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            for future in concurrent.futures.as_completed(
                [pool.submit(run, case) for case in cases]
            ):
                checked = future.result()
                receipt["cases"].append(checked)
                BASE.write(args.out / "execution.json", receipt)
                print(
                    json.dumps(
                        {"finished": checked["name"], "exact_legacy_parity": True}
                    ),
                    flush=True,
                )
        if BASE.sha(binary) != record["sha256"] or any(
            BASE.sha(path) != digest for path, digest in prior["fields"].items()
        ):
            raise ValueError("Binary or frozen forcing changed during run")
        receipt["success"] = True
    except BaseException as error:
        receipt["error"] = repr(error)
        raise
    finally:
        receipt["elapsed_s"] = time.monotonic() - began
        BASE.write(args.out / "execution.json", receipt)


if __name__ == "__main__":
    main()
