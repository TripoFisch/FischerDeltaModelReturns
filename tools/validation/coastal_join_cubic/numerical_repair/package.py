"""Publish complete field evidence and provenance without duplicate task arrays."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import tarfile
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("compact_inputs", type=Path)
    parser.add_argument("independent", type=Path)
    parser.add_argument("independent_source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--extra", type=Path, action="append", default=[])
    args = parser.parse_args()
    candidate_path = args.root / "full-r1/results.json"
    candidate = json.loads(candidate_path.read_text())
    independent = json.loads(args.independent.read_text())
    if (
        not candidate["completed"]
        or not candidate["all_gates_pass"]
        or candidate["solver_failures"]
        or not independent["pass"]
        or independent["support"] != "full"
        or independent["producer_results_sha256"] != digest(candidate_path.read_bytes())
        or independent["plan_sha256"] != candidate["plan_sha256"]
        or len(independent["rows"]) != 1345
    ):
        raise ValueError("Complete independently verified full candidate required")
    args.output.mkdir(exist_ok=False)
    payload, retained = {}, {}
    for path in sorted(args.root.rglob("*")):
        if not path.is_file() or path.is_relative_to(args.output):
            continue
        relative = path.relative_to(args.root)
        if any(
            p in ("__pycache__", ".pytest_cache") for p in relative.parts
        ) or relative.parts[0].startswith("public"):
            continue
        data = path.read_bytes()
        name = relative.as_posix()
        retained[name] = {"bytes": len(data), "sha256": digest(data)}
        if relative.parts[0].startswith("source-") and len(relative.parts) > 1:
            continue
        selected = path.suffix in (".json", ".log", ".py", ".gz", ".md")
        if path.suffix == ".npz":
            selected = (
                path.name.startswith("coefficients-")
                or path.name.endswith("-returned.npz")
                or path.name == "free-map.npz"
            )
        if selected:
            payload["records/" + name] = data
    for path in sorted(args.compact_inputs.iterdir()):
        if path.is_file():
            payload["compact-inputs/" + path.name] = path.read_bytes()
    payload["independent/full-physical-audit.json"] = args.independent.read_bytes()
    for path in sorted((args.independent_source / "tools/validation").rglob("*")):
        if (
            path.is_file()
            and path.suffix in (".py", ".json")
            and "__pycache__" not in path.parts
        ):
            payload[
                "source/" + path.relative_to(args.independent_source).as_posix()
            ] = path.read_bytes()
    for filename in (
        "audit_cubic_compact_candidate.py",
        "candidate_additive_budget.py",
        "candidate-additive-budget-plan.json",
        "compact_cubic_audit.py",
        "cubic_sampler.py",
        "sampler.py",
    ):
        if "source/tools/validation/coastal_current_contest/" + filename not in payload:
            raise ValueError("Missing independent reproduction dependency: " + filename)
    if "source/tools/validation/coastal_join_cubic/independent_audit.py" not in payload:
        raise ValueError("Missing independent cubic physical audit")
    for external in args.extra:
        if external.is_file():
            payload["independent/" + external.name] = external.read_bytes()
        else:
            for path in sorted(external.rglob("*")):
                if (
                    path.is_file()
                    and path.suffix in (".py", ".json", ".log", ".npz", ".gz")
                    and "__pycache__" not in path.parts
                ):
                    payload[
                        "independent/"
                        + external.name
                        + "/"
                        + path.relative_to(external).as_posix()
                    ] = path.read_bytes()
    payload["records/compute-retained-manifest.json"] = (
        json.dumps(
            {
                "root": str(args.root),
                "files": retained,
                "scope": "Exact task solution arrays, full returned primal/slack/dual vectors and any conic systems remain on compute with hashes. Public evidence carries complete field coefficient parts, every task status/trace/certificate, all failed attempt histories, source snapshots, and independently audited field identities. Task solutions are not duplicated beside coefficient parts.",
            },
            indent=2,
        )
        + "\n"
    ).encode()
    payload["source/package.py.txt"] = Path(__file__).read_bytes()
    payload["source/reproduce.py"] = (
        Path(__file__).with_name("reproduce.py").read_bytes()
    )
    # Split bytes, not scientific records. Reproduction restores and verifies the
    # exact original file before reading it. Even incompressible input stays
    # under the web notebook's per-artifact cap.
    reassembled = {}
    for name in sorted(payload):
        data = payload[name]
        if len(data) <= 7_000_000:
            continue
        del payload[name]
        parts = []
        prefix = digest(name.encode())[:20]
        for index, start in enumerate(range(0, len(data), 7_000_000)):
            part = f"fragments/{prefix}-{index:03d}.bin"
            parts.append(part)
            payload[part] = data[start : start + 7_000_000]
        reassembled[name] = {"bytes": len(data), "sha256": digest(data), "parts": parts}
    groups, group, size = [], {}, 0
    for name, data in sorted(payload.items()):
        if group and size + len(data) + 1024 > 7_400_000:
            groups.append(group)
            group, size = {}, 0
        group[name] = data
        size += len(data) + 1024
    if group:
        groups.append(group)
    files, archives = {}, {}
    for index, group in enumerate(groups, 1):
        name = f"cubic-numerics-{index:02d}.tar.gz"
        target = args.output / name
        with tarfile.open(target, "w:gz") as archive:
            for filename, data in group.items():
                info = tarfile.TarInfo(filename)
                info.size, info.mtime = len(data), 0
                archive.addfile(info, io.BytesIO(data))
                files[filename] = {
                    "bytes": len(data),
                    "sha256": digest(data),
                    "archive": name,
                }
        if target.stat().st_size >= 8_000_000:
            raise ValueError(f"Public archive exceeds cap: {target}")
        archives[name] = {
            "bytes": target.stat().st_size,
            "sha256": digest(target.read_bytes()),
        }
    manifest = {
        "schema": 1,
        "files": files,
        "archives": archives,
        "reassembled": reassembled,
        "scope": "Numerical construction and complete retrospective physical verification. Physical admission is separate from native parity, observations, dye scores and deployment.",
        "production_promotion": False,
    }
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(
        json.dumps(
            {
                "payloads": len(files),
                "archives": len(archives),
                "archive_bytes": sum(x["bytes"] for x in archives.values()),
                "manifest_sha256": digest((args.output / "manifest.json").read_bytes()),
            }
        )
    )


if __name__ == "__main__":
    main()
