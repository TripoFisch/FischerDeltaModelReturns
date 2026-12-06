"""Offline verification of all retained trials, including failures.

Compressed tar fragments are individually hashed, decompressed in order and
checked against a per-member manifest before extraction. No model is rerun.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile
import tempfile

from audit import audit_package


HERE = Path(__file__).resolve().parent


def digest(data):
    return hashlib.sha256(data).hexdigest()


def relative_path(value):
    p = PurePosixPath(value)
    if not value or p.is_absolute() or ".." in p.parts or "\\" in value or ":" in value:
        raise ValueError(f"invalid evidence path: {value}")
    return p


def check_bytes(data, receipt):
    if len(data) != receipt["bytes"] or digest(data) != receipt["sha256"]:
        raise ValueError("evidence differs from retained size/hash")


def extract(here, destination, manifest):
    for record in manifest["files"]:
        check_bytes((here / relative_path(record["path"])).read_bytes(), record)
    seen = set()
    for group in manifest["groups"]:
        archive_path = destination / (group["name"] + ".tar")
        with archive_path.open("xb") as stream:
            for part in group["parts"]:
                data = gzip.decompress((here / relative_path(part["path"])).read_bytes())
                check_bytes(data, part["uncompressed"])
                stream.write(data)
        expected = {m["path"]: m for m in group["members"]}
        if len(expected) != len(group["members"]):
            raise ValueError("duplicate declared archive member")
        found = set()
        with tarfile.open(archive_path) as archive:
            for member in archive:
                name = relative_path(member.name).as_posix()
                if not member.isfile() or name not in expected or name in seen:
                    raise ValueError(f"unexpected or duplicate archive member: {name}")
                data = archive.extractfile(member).read()
                check_bytes(data, expected[name])
                path = destination / name
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(data)
                found.add(name)
                seen.add(name)
        if found != set(expected):
            raise ValueError("missing archive member")


def verify(here, destination):
    manifest = json.loads((here / "evidence/manifest.json").read_text())
    extract(here, destination, manifest)
    receipts = []
    for matrix in manifest["matrices"]:
        root = destination / relative_path(matrix["results"])
        published = json.loads((root / "results.json").read_text())
        plan_path = here / relative_path(matrix["plan"])
        if digest(plan_path.read_bytes()) != published["plan_sha256"]:
            raise ValueError("matrix/plan identity differs")
        plan = json.loads(plan_path.read_text())
        expected = {f"{c['family']}-l{n}-dt{dt}" for c in plan["cases"]
                    for n in c["layers"] for dt in c["dt_s"]}
        actual = [c["path"] for c in published["cases"]]
        if set(actual) != expected or len(actual) != len(expected):
            raise ValueError("retained matrix does not contain its complete declared cohort")
        receipt = audit_package(root)
        if receipt["status"] != "pass":
            raise ValueError(f"{matrix['name']}: independent evidence audit failed")
        completed = sum(c["case_status"] == "completed" for c in receipt["cases"])
        if completed != matrix["completed"] or len(receipt["cases"]) != matrix["cases"]:
            raise ValueError("completion status changed")
        receipts.append({"matrix": matrix["name"], "cases": len(receipt["cases"]),
                         "completed": completed, "audit": receipt["status"],
                         "scalar_checks": receipt["scalar_checks"]})
    return {"passed": True, "files": len(manifest["files"]), "matrices": receipts,
            "scope": "Offline hashes, complete declared cohorts and independently reconstructed raw budgets. Failed cases remain failures; no native rerun or observed skill claim."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--temp-root", type=Path, help="optional writable parent for temporary extraction")
    parser.add_argument("--extract-to", type=Path, help="retain evidence in a new directory after verification")
    args = parser.parse_args()
    if args.extract_to:
        args.extract_to.mkdir(parents=True, exist_ok=False)
        result = verify(HERE, args.extract_to)
    else:
        with tempfile.TemporaryDirectory(prefix="gate-prototype-", dir=args.temp_root) as temp:
            result = verify(HERE, Path(temp))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
