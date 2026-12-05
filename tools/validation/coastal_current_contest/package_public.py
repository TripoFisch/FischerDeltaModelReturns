"""Package exact scored arrays and raw provider evidence below the 8MB cap."""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import tarfile
from pathlib import Path

from acquire import sha, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--source", default="source-n3")
    parser.add_argument("--controls", default="controls-n2")
    args = parser.parse_args()
    root, out = args.root.resolve(), args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    stage = out/"payload"
    stage.mkdir()

    def copy(source, name):
        target = stage/name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)

    for p in sorted((root/args.controls).rglob("*")):
        if p.is_file():
            copy(p, Path("controls")/p.relative_to(root/args.controls))
    for p in sorted((root/"acquire-n1").rglob("*")):
        if p.is_file() and p.parent.name != "cache":
            copy(p, Path("acquisition")/p.relative_to(root/"acquire-n1"))
    for p in sorted((root/args.source).rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            copy(p, Path("source")/p.relative_to(root/args.source))
    copy(Path(__file__), Path("source/tools/validation/coastal_current_contest/package_public.py"))
    for path in ["python/fdmr_adapters/__init__.py", "python/fdmr_adapters/hfradar.py", "python/fdmr_adapters/http.py"]:
        source = Path("/srv/fdmr-compute/research/radar-provider-restore-20261205k/source-final")/path
        copy(source, Path("acquisition-source")/path)
    # Preserve the exact acquisition producer, even though local lint cleanup
    # later reordered imports and narrowed its terminal exception handling.
    copy(root/"source-n1/tools/validation/coastal_current_contest/acquire.py", Path("history/acquire-n1.py"))
    for name in ["results.json", "preparation.json"]:
        copy(root/"controls-n1"/name, Path("history/controls-n1")/name)
    copy(root/"source-n2/tools/validation/coastal_current_contest/controls.py", Path("history/controls-n1.py"))
    logs = {}
    for unit in ["fdmr-radar-contest-acquire-n1", "fdmr-radar-contest-controls-n1", "fdmr-radar-contest-controls-n2"]:
        text = subprocess.check_output(["journalctl", "-u", unit, "--no-pager", "-o", "short-iso"], text=True)
        p = stage/"logs"/(unit+".txt")
        p.parent.mkdir(exist_ok=True)
        p.write_text(text)
        logs[unit] = p.relative_to(stage).as_posix()
    payload = {p.relative_to(stage).as_posix(): {"sha256": sha(p), "bytes": p.stat().st_size}
               for p in sorted(stage.rglob("*")) if p.is_file()}
    groups, group, size = [], [], 0
    for name, item in payload.items():
        if item["bytes"] >= 7_600_000:
            raise ValueError("Individual payload exceeds safe archive cap: "+name)
        if group and size+item["bytes"] > 7_600_000:
            groups.append(group)
            group, size = [], 0
        group.append(name)
        size += item["bytes"]
    if group:
        groups.append(group)
    artifacts = {}
    for i, members in enumerate(groups, 1):
        path = out/f"evidence-{i:02d}.tar.gz"
        with tarfile.open(path, "w:gz", compresslevel=6) as archive:
            for member in members:
                archive.add(stage/member, arcname=member, recursive=False)
        if path.stat().st_size >= 8_000_000:
            raise ValueError("Compressed public archive exceeds notebook cap")
        artifacts[path.name] = {"sha256": sha(path), "bytes": path.stat().st_size, "members": members}
    manifest = {"schema": 1, "payload": payload, "archives": artifacts, "logs": logs,
                "results_sha256": sha(stage/"controls/results.json"),
                "coverage": "Exact scored knot vectors, observations, masks, locations, all score panels, raw provider responses and decoding source. Full uncompressed provider cache and original model field archives stay on compute, hash-bound by preparation receipts. Public reproduction recomputes decoding and every control statistic; it does not rerun model transformations or prove forecast issue-time independence."}
    write(out/"manifest.json", manifest)
    shutil.copyfile(out/"manifest.json", stage/"manifest.json")
    # Results are directly readable without extracting all numerical evidence.
    shutil.copyfile(stage/"controls/results.json", out/"results.json")
    print(json.dumps({"payload_files": len(payload), "archives": len(artifacts),
                      "total_archive_bytes": sum(x["bytes"] for x in artifacts.values()),
                      "manifest_sha256": sha(out/"manifest.json")}), flush=True)


if __name__ == "__main__":
    main()
