"""Verify the complete retained evidence and independently reproduce all 48 controls.

Reads the package; writes only to a temporary extraction directory. No native
execution, network access, evidence overwrite, or production installation.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path, PurePosixPath
import tarfile
import tempfile


ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence/matrix-a"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def unpack(destination):
    declaration = read(EVIDENCE / "archive.json")
    archive = destination / "returned.tar.gz"
    with archive.open("xb") as stream:
        for part in declaration["parts"]:
            path = EVIDENCE / part["file"]
            assert path.stat().st_size == part["bytes"] and sha(path) == part["sha256"]
            data = gzip.decompress(path.read_bytes())
            assert len(data) == part["uncompressed_bytes"]
            assert hashlib.sha256(data).hexdigest() == part["uncompressed_sha256"]
            stream.write(data)
    assert archive.stat().st_size == declaration["archive_bytes"]
    assert sha(archive) == declaration["archive_sha256"]
    raw = read(EVIDENCE / "raw-manifest.json")
    assert sha(EVIDENCE / "raw-manifest.json") == declaration["raw_manifest_sha256"]
    seen = set()
    with tarfile.open(archive) as tf:
        for member in tf:
            name = PurePosixPath(member.name)
            assert not name.is_absolute() and ".." not in name.parts and name.parts[0] == "results"
            if member.isdir():
                continue
            assert member.isfile()
            key = PurePosixPath(*name.parts[1:]).as_posix()
            assert key in raw and key not in seen
            seen.add(key)
            data = tf.extractfile(member).read()
            assert len(data) == raw[key]["bytes"] and hashlib.sha256(data).hexdigest() == raw[key]["sha256"]
            target = destination.joinpath(*name.parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    assert seen == set(raw)
    return destination / "results", len(seen)


def compare_values(actual, expected):
    counts = {"values": 0, "floats": 0, "max_float_abs_difference": 0.}

    def walk(a, b, path="result"):
        counts["values"] += 1
        if isinstance(b, dict):
            assert isinstance(a, dict) and a.keys() == b.keys(), path
            for key in b:
                walk(a[key], b[key], path + "." + key)
        elif isinstance(b, list):
            assert isinstance(a, list) and len(a) == len(b), path
            for i, (x, y) in enumerate(zip(a, b)):
                walk(x, y, path + f"[{i}]")
        elif isinstance(b, float):
            assert math.isfinite(a) and math.isfinite(b), path
            counts["floats"] += 1
            counts["max_float_abs_difference"] = max(counts["max_float_abs_difference"], abs(a - b))
            assert math.isclose(a, b, abs_tol=1e-12, rel_tol=1e-12), (path, a, b)
        else:
            assert a == b and type(a) is type(b), (path, a, b)
    walk(actual, expected)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--temporary-parent", type=Path, help="Optional location with about 400 MB free")
    args = parser.parse_args()
    frozen = read(EVIDENCE / "manifest.json")
    for name, expected in frozen["scorer_files"].items():
        assert sha(ROOT / name) == expected, name
    prior = EVIDENCE / "prior-returned-manifest.json"
    assert sha(prior) == frozen["prior_manifest_sha256"]
    spec = importlib.util.spec_from_file_location("candidate_reproduction", ROOT / "compare.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    with tempfile.TemporaryDirectory(prefix="gate-candidate-", dir=args.temporary_parent) as temp:
        results, files = unpack(Path(temp))
        result = module.compare(results, prior)
        assert result["status"] == "pass" and result["hard_gates_pass"]
        comparison = compare_values(result, read(EVIDENCE / "comparison.json"))
    print(json.dumps({"passed": True, "verified_raw_files": files, "retained_report_comparison": comparison,
                      "counts": result["counts"], "accuracy_checks": sum(result[s]["scalar_checks"] for s in ("baseline", "candidate")),
                      "booking_checks": sum(r["checks"] for r in result["booking_audits"])}, indent=2))


if __name__ == "__main__":
    main()
