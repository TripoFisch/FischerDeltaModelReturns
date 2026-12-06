"""Reproduce all coupled audits from this downloadable package alone.

No native solver or checkout is required. Only temporary files are written;
the complete 94-case report, original-baseline parity and 78 sensitivity
comparisons are independently recomputed from hash-verified raw evidence.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path, PurePosixPath
import shutil
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence/coupled-a"


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checked_extract(archive, destination, expected):
    """Refuse duplicates, links, unexpected members and escaping paths."""
    seen = set()
    with tarfile.open(archive) as tf:
        for member in tf:
            name = PurePosixPath(member.name)
            require(not name.is_absolute() and ".." not in name.parts and "\\" not in member.name
                    and ":" not in member.name, "unsafe archive path")
            if member.isdir():
                continue
            key = name.as_posix()
            require(member.isfile() and key in expected and key not in seen, "unexpected or duplicate archive member")
            seen.add(key)
            target = destination.joinpath(*name.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with tf.extractfile(member) as source, target.open("xb") as output:
                shutil.copyfileobj(source, output)
            meta = expected[key]
            require(sha(target) == meta["sha256"], "archive member hash mismatch: " + key)
            if "bytes" in meta:
                require(target.stat().st_size == meta["bytes"], "archive member size mismatch: " + key)
    require(seen == set(expected), "missing archive members")
    return len(seen)


def unpack(destination, evidence=EVIDENCE):
    frozen = read(evidence / "manifest.json")
    source_archive = evidence / "coupled-a-source.tar.gz"
    require(sha(source_archive) == frozen["inputs"][source_archive.name], "source archive changed")
    source = destination / "source"
    checked_extract(source_archive, source, {k: {"sha256": v} for k, v in frozen["source_files"].items()})
    declaration = read(evidence / "archive.json")
    archive = destination / "returned.tar.xz"
    with archive.open("xb") as stream:
        for part in declaration["parts"]:
            path = evidence / part["file"]
            require(path.stat().st_size == part["bytes"] and sha(path) == part["sha256"], "fragment changed")
            data = gzip.decompress(path.read_bytes())
            require(len(data) == part["uncompressed_bytes"] and hashlib.sha256(data).hexdigest() == part["uncompressed_sha256"], "fragment payload changed")
            stream.write(data)
    require(archive.stat().st_size == declaration["archive_bytes"] and sha(archive) == declaration["archive_sha256"], "assembled archive changed")
    raw = destination / "returned"
    count = checked_extract(archive, raw, declaration["members"])
    # Preserve original bytes: reuse the current untouched baseline only if its
    # complete NPZ hash equals the original public receipt, otherwise use the
    # separately retained original NPZ. No equivalent-array substitution.
    prior = source / "tools/validation/gate_coupling_prototype"
    receipts = {m["path"]: m for g in read(prior / "evidence/manifest.json")["groups"] for m in g["members"]}
    groups = {"primary": "d", "refinement": "e", "fine_grid": "f", "fine_cfl": "g"}
    research = destination / "prior-research"
    baseline_files = 0
    for group, matrix in groups.items():
        for case in sorted((raw / "results/DonorCell" / group).iterdir()):
            if case.name.endswith("-zero-dye"):
                continue
            prefix = f"matrix-{matrix}/results/{case.name}/"
            expected = {k: v for k, v in receipts.items() if k.startswith(prefix) and k.endswith(".npz")}
            require(bool(expected), "missing original reference declaration")
            for key, receipt in expected.items():
                file = case / Path(key).name
                if not file.is_file() or sha(file) != receipt["sha256"]:
                    file = raw / "reference-extras" / key
                require(file.stat().st_size == receipt["bytes"] and sha(file) == receipt["sha256"], "unverified original reference")
                target = research / f"gate-coupling-harness-20261206{matrix}/results" / case.name / file.name
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(file, target)
                baseline_files += 1
    analysis = read(evidence / "analysis/manifest.json")
    sensitivity = evidence / "analysis/coupled_sensitivity.py"
    require(sha(sensitivity) == analysis["source_files"][sensitivity.name], "sensitivity source changed")
    scorer_dir = source / "tools/validation/gate_transport_candidate"
    shutil.copyfile(sensitivity, scorer_dir / sensitivity.name)
    return raw, scorer_dir, research, count, baseline_files


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compare_values(actual, expected):
    counts = {"values": 0, "floats": 0, "max_float_abs_difference": 0.}

    def walk(a, b, path="result"):
        counts["values"] += 1
        if isinstance(b, dict):
            require(isinstance(a, dict) and a.keys() == b.keys(), path)
            for key in b:
                walk(a[key], b[key], path + "." + key)
        elif isinstance(b, list):
            require(isinstance(a, list) and len(a) == len(b), path)
            for i, (x, y) in enumerate(zip(a, b)):
                walk(x, y, path + f"[{i}]")
        elif isinstance(b, float):
            require(math.isfinite(a) and math.isfinite(b), path)
            counts["floats"] += 1
            counts["max_float_abs_difference"] = max(counts["max_float_abs_difference"], abs(a - b))
            require(math.isclose(a, b, abs_tol=1e-12, rel_tol=1e-12), f"{path}: {a} != {b}")
        else:
            require(a == b and type(a) is type(b), path)
    walk(actual, expected)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--temporary-parent", type=Path, help="Location with about 2 GB free")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="gate-coupled-audit-", dir=args.temporary_parent) as temp:
        raw, source, research, files, references = unpack(Path(temp))
        scorer = load(source / "coupled_score.py", "frozen_coupled_scorer")
        result = scorer.score(raw / "results", research)
        require(result["hard_gates_pass"], "coupled hard gate failed")
        comparisons = compare_values(result, read(raw / "comparison.json"))
        sensitivity = load(source / "coupled_sensitivity.py", "frozen_coupled_sensitivity")
        retained = read(raw / "sensitivity.json")
        require(retained["pairs"] == sensitivity.pairs() and not retained["errors"], "sensitivity cohort changed")
        recomputed = []
        for scheme in ("DonorCell", "LimitedLinearMinmod"):
            for pair in sensitivity.pairs():
                row = sensitivity.compare(raw / "results" / scheme, pair)
                row["scheme"] = scheme
                recomputed.append(row)
        sensitivity_comparison = compare_values(recomputed, retained["comparisons"])
    print(json.dumps({"passed": True, "verified_raw_files": files, "original_reference_files": references,
                      "counts": result["counts"], "report_comparison": comparisons,
                      "sensitivity_comparisons": len(recomputed), "sensitivity_report_comparison": sensitivity_comparison}, indent=2))


if __name__ == "__main__":
    main()
