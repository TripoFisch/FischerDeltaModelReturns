"""Publish new candidate evidence with a hash-bound existing-controls dependency."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import tarfile
from pathlib import Path


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ["root", "controls_public", "out"]:
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    payload = args.out / "payload"
    payload.mkdir()

    def copy(source, name):
        target = payload / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)

    for path in sorted((args.root / "candidate-radar-s1").rglob("*")):
        if path.is_file():
            copy(
                path,
                Path("candidate") / path.relative_to(args.root / "candidate-radar-s1"),
            )
    executed = args.root / "evaluator-source-s1"
    for folder in [
        "coastal_current_contest",
        "coastal_currents",
        "coastal_flux_e3_eval",
    ]:
        for path in (executed / "tools/validation" / folder).glob("*"):
            if path.is_file() and path.suffix in [".py", ".json"]:
                copy(path, Path("source/tools/validation") / folder / path.name)
    for name in ["reproduce_candidate.py", "package_candidate.py"]:
        copy(
            Path(__file__).with_name(name),
            Path("source/tools/validation/coastal_current_contest") / name,
        )
    copy(
        args.root / "candidate-radar-independent-s1.json",
        Path("audit/independent-candidate-metrics.json"),
    )
    copy(
        args.root / "audit_candidate_metrics_s1.py",
        Path("audit/independent-candidate-metrics.py"),
    )
    for original, destination in [
        ("native-oracle-s1/results.json", "native/oracle-results.json"),
        ("native-oracle-s1/preparation.json", "native/oracle-preparation.json"),
        ("native-s5-build.json", "native/build.json"),
        ("source-s5-manifest.json", "native/source-manifest.json"),
        ("baseline-s1/execution.json", "native/baseline-execution.json"),
        ("source-s5/cubic-research.patch", "native/core-research.patch"),
        ("native-oracle-diagnostic-plan.json", "native/diagnostic-plan.json"),
        ("clippy-s5.log", "native/clippy.log"),
    ]:
        copy(args.root / original, Path(destination))
    for path in (args.root / "patch-s6").iterdir():
        if path.is_file():
            copy(path, Path("native/source/p3_native") / path.name)
    copy(
        args.root
        / "native-oracle-source-s1/tools/validation/coastal_join_dye/p3_native/probe.py",
        Path("native/source/p3_native/probe.py"),
    )
    copy(
        args.root / "replay-source-s1/p3_native/replay_baseline.py",
        Path("native/source/p3_native/replay_baseline.py"),
    )
    for name in ["run_baseline.py", "p3-native-plan.json"]:
        copy(args.root / "replay-source-s1" / name, Path("native/source") / name)
    harness = args.root / "source-s5/tools/validation/tracer_flush"
    for path in harness.rglob("*"):
        if path.is_file():
            copy(path, Path("native/compiled-harness") / path.relative_to(harness))
    copy(
        args.root.parent / "coastal-native-p3-source-s1.tar",
        Path("native/history/base-source-a707.tar"),
    )
    for index in range(2, 7):
        copy(
            args.root.parent / f"coastal-native-p3-patch-s{index}.tar",
            Path(f"native/history/patch-s{index}.tar"),
        )
    for unit in [
        *[f"fdmr-native-cubic-s{i}" for i in range(1, 6)],
        "fdmr-native-cubic-baseline-s1",
        "fdmr-cubic-native-oracle-s1",
        "fdmr-cubic-radar-candidate-s1",
    ]:
        text = subprocess.check_output(
            ["journalctl", "-u", unit, "--no-pager", "-o", "short-iso"], text=True
        )
        path = payload / "logs" / (unit + ".txt")
        path.parent.mkdir(exist_ok=True)
        path.write_text(text)
    files = {
        p.relative_to(payload).as_posix(): {"sha256": sha(p), "bytes": p.stat().st_size}
        for p in sorted(payload.rglob("*"))
        if p.is_file()
    }
    groups, group, size = [], [], 0
    for name, entry in files.items():
        if entry["bytes"] >= 7_600_000:
            raise ValueError("Oversized individual evidence payload: " + name)
        if group and size + entry["bytes"] > 7_600_000:
            groups.append(group)
            group, size = [], 0
        group.append(name)
        size += entry["bytes"]
    if group:
        groups.append(group)
    archives = {}
    for index, members in enumerate(groups, 1):
        path = args.out / f"candidate-evidence-{index:02d}.tar.gz"
        with tarfile.open(path, "w:gz", compresslevel=6) as archive:
            for name in members:
                archive.add(payload / name, arcname=name, recursive=False)
        if path.stat().st_size >= 8_000_000:
            raise ValueError("Evidence archive exceeds public notebook limit")
        archives[path.name] = {
            "sha256": sha(path),
            "bytes": path.stat().st_size,
            "members": members,
        }
    old = json.loads((args.controls_public / "manifest.json").read_text())
    manifest = {
        "schema": 1,
        "payload": files,
        "archives": archives,
        "results_sha256": sha(payload / "candidate/results.json"),
        "dependencies": {
            "original_controls": {
                "manifest_sha256": sha(args.controls_public / "manifest.json"),
                "notebook_id": "coastal-current-contest-20261205",
                "archives": old["archives"],
            }
        },
        "scope": "New matched candidate vectors/results, methods, independent arithmetic review and isolated native implementation proof. The six earlier public matched-control archives are required for score reproduction; unchanged arrays are not duplicated. Full coefficient/physical certification is in the separate cubic-repair entry. Generated native FDFs and138MB native query output remain compute-retained and hash-bound; public native receipts do not independently reproduce those5.77million queries without the original fields. The included base source, patch and harness reproduce manufactured tests. Failed radar screens forbid candidate dye and production promotion.",
    }
    (args.out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    shutil.copyfile(args.out / "manifest.json", payload / "manifest.json")
    for source, name in [
        (payload / "candidate/results.json", "results.json"),
        (payload / "native/oracle-results.json", "native-oracle.json"),
        (
            payload / "audit/independent-candidate-metrics.json",
            "independent-metrics.json",
        ),
    ]:
        shutil.copyfile(source, args.out / name)
    categories = {
        prefix: sum(
            p["bytes"] for name, p in files.items() if name.startswith(prefix + "/")
        )
        for prefix in ["candidate", "source", "native", "audit", "logs"]
    }
    print(
        json.dumps(
            {
                "payload_files": len(files),
                "archive_count": len(archives),
                "archive_bytes": sum(p["bytes"] for p in archives.values()),
                "payload_categories_bytes": categories,
                "manifest_sha256": sha(args.out / "manifest.json"),
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
