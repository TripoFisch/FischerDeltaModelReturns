"""Extract hash-verified public archives and reproduce the candidate score offline."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path


def extract(source: Path, destination: Path) -> dict:
    manifest = json.loads((source / "manifest.json").read_text())
    destination.mkdir()
    for name, entry in manifest["archives"].items():
        path = source / name
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != entry["sha256"] or path.stat().st_size != entry["bytes"]:
            raise ValueError(f"Archive identity mismatch: {name}")
        with tarfile.open(path) as archive:
            archive.extractall(destination, filter="data")
    shutil.copyfile(source / "manifest.json", destination / "manifest.json")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("controls", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir()
    candidate = extract(args.candidate, args.out / "candidate")
    controls = extract(args.controls, args.out / "controls")
    script = (
        args.out
        / "candidate/source/tools/validation/coastal_current_contest/reproduce_candidate.py"
    )
    run = subprocess.run(
        [
            sys.executable,
            str(script),
            str(args.out / "candidate"),
            str(args.out / "controls"),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    receipt = json.loads(run.stdout)
    receipt["archives_verified"] = len(candidate["archives"]) + len(
        controls["archives"]
    )
    receipt["payloads_verified"] = len(candidate["payload"]) + len(controls["payload"])
    receipt["fresh_extraction"] = True
    text = json.dumps(receipt, indent=2) + "\n"
    (args.out / "verification.json").write_text(text)
    print(text, end="", flush=True)


if __name__ == "__main__":
    main()
