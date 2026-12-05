"""Retain exact audit records and sources without build caches or forcing copies."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    records = {}
    directories = ["tests-attempt1", "tests-final-contract1", "tests-final-contract2",
                   "benchmark-attempt1", "final-contract2", "invalid-load-before"]
    for directory in directories:
        for path in sorted((root / directory).rglob("*")):
            name = path.relative_to(root)
            if path.is_file() and not any(part.startswith("target") for part in name.parts):
                records[name.as_posix()] = path.read_bytes()
    for name in ("source-attempt1.tar.gz", "source-final-contract1.tar.gz", "source-final-contract2.tar.gz",
                 "run_tests.py", "run_benchmark.py", "run_final_contract.py", "native_resource.py",
                 "check_load_recovery.py", "plan.json", "contract-plan.json", "package_compute.py"):
        records["executed/" + name] = (root / name).read_bytes()
    for label, folder in (("before", "tests-attempt1"), ("after", "final-contract2")):
        records[f"bindings/{label}/libfdmr_py.so"] = (root / folder / "target/release/libfdmr_py.so").read_bytes()
    records["bindings/after/fdmr_wasm.wasm"] = (root / "final-contract2/target/wasm32-unknown-unknown/release/fdmr_wasm.wasm").read_bytes()
    for unit in ("fdmr-adaptive-audit-benchmark-k1", "fdmr-adaptive-audit-final-tests-k1",
                 "fdmr-adaptive-audit-final-tests-k2", "fdmr-adaptive-audit-final-contract-k2"):
        value = subprocess.check_output(["systemctl", "show", unit,
            "--property=ActiveState,Result,CPUUsageNSec,MemoryPeak,CPUQuotaPerSecUSec,MemoryMax,MemorySwapMax,Slice"])
        records["resources/" + unit + ".txt"] = value
    assert json.loads(records["benchmark-attempt1/execution.json"])["success"]
    assert json.loads(records["final-contract2/execution.json"])["success"]
    groups, group, estimate = [], [], 0
    for name, data in sorted(records.items()):
        size = len(gzip.compress(data, mtime=0)) + 1024
        assert size < 7_700_000, name
        if group and estimate + size > 7_700_000:
            groups.append(group)
            group, estimate = [], 0
        group.append(name)
        estimate += size
    if group:
        groups.append(group)
    manifest = {"files": {}, "archives": {}, "excluded": "Build caches/targets and environmental forcing are excluded. Exact native libraries and source/forcing identities are retained. No raw diagnostic output field is excluded."}
    for index, names in enumerate(groups, 1):
        name = f"compute-records-{index:02}.tar.gz"
        output = out / name
        with tarfile.open(output, "w:gz") as bundle:
            for member in names:
                data = records[member]
                info = tarfile.TarInfo(member)
                info.size, info.mode, info.mtime = len(data), 0o644, 0
                bundle.addfile(info, io.BytesIO(data))
                manifest["files"][member] = {"sha256": sha(data), "bytes": len(data), "archive": name}
        data = output.read_bytes()
        assert len(data) < 8_000_000, name
        manifest["archives"][name] = {"sha256": sha(data), "bytes": len(data), "members": len(names)}
    (out / "compute-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({"files": len(records), "archives": manifest["archives"]}, indent=2))


if __name__ == "__main__":
    main()
