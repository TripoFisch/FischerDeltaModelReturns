"""Verify all public bytes and independently reproduce the complete candidate."""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path


def inside(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Unsafe public payload path")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    manifest = json.loads((root / "manifest.json").read_text())
    for name, expected in manifest["files"].items():
        data = inside(root, name).read_bytes()
        if (
            len(data) != expected["bytes"]
            or hashlib.sha256(data).hexdigest() != expected["sha256"]
        ):
            raise ValueError("Public payload differs: " + name)
    for name, expected in manifest.get("reassembled", {}).items():
        parts = []
        for part in expected["parts"]:
            if part not in manifest["files"]:
                raise ValueError("Unverified fragment")
            parts.append(inside(root, part).read_bytes())
        data = b"".join(parts)
        if (
            len(data) != expected["bytes"]
            or hashlib.sha256(data).hexdigest() != expected["sha256"]
        ):
            raise ValueError("Reassembled original differs: " + name)
        path = inside(root, name)
        if path.exists() and path.read_bytes() != data:
            raise ValueError("Do not overwrite different prior evidence: " + name)
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_bytes(data)
    print(
        json.dumps(
            {
                "verified_payloads": len(manifest["files"]),
                "exact_original_files_reassembled": len(
                    manifest.get("reassembled", {})
                ),
                "production_promotion": False,
            }
        ),
        flush=True,
    )
    script = (
        root
        / "source/tools/validation/coastal_current_contest/audit_cubic_compact_candidate.py"
    )
    subprocess.run(
        [
            sys.executable,
            str(script),
            str(root / "compact-inputs"),
            str(root / "records/full-r1"),
            str(root / "independent/full-physical-audit.json"),
            str(root / "reproduced-full-physical-audit.json"),
        ],
        check=True,
    )
    # The budget reader accepts a directory containing the exact audited file.
    # Make a byte-identical local alias rather than publishing it twice.
    reference = root / "reproduced-reference"
    reference.mkdir(exist_ok=True)
    audit_bytes = (root / "independent/full-physical-audit.json").read_bytes()
    target = reference / "audit.json"
    if target.exists() and target.read_bytes() != audit_bytes:
        raise ValueError("Do not overwrite a different prior audit alias")
    if not target.exists():
        target.write_bytes(audit_bytes)
    source = root / "source/tools/validation/coastal_current_contest"
    subprocess.run(
        [
            sys.executable,
            str(source / "candidate_additive_budget.py"),
            str(root / "compact-inputs"),
            str(root / "records/full-r1"),
            str(reference),
            str(root / "records/reference-budget"),
            str(source / "candidate-additive-budget-plan.json"),
            str(root / "reproduced-additive-budget"),
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
