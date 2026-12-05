"""Verify the public archives and reproduce all 24 restart diagnostic scores."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import tarfile

from score import score


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def compare(expected, actual, path="result"):
    if isinstance(expected, dict):
        assert expected.keys() == actual.keys(), path
        return sum(compare(value, actual[key], path + "." + key) for key, value in expected.items())
    if isinstance(expected, list):
        assert len(expected) == len(actual), path
        return sum(compare(a, b, path + f"[{i}]") for i, (a, b) in enumerate(zip(expected, actual)))
    if isinstance(expected, (float, int)) and not isinstance(expected, bool):
        assert math.isclose(expected, actual, rel_tol=1e-10, abs_tol=1e-10), (path, expected, actual)
    else:
        assert expected == actual, (path, expected, actual)
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent
    evidence = here / "evidence"
    manifest = json.loads((evidence / "raw-manifest.json").read_text())
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    seen = set()
    for archive in manifest["archives"]:
        path = evidence / archive["name"]
        assert sha(path) == archive["sha256"]
        assert path.stat().st_size == archive["bytes"] <= 8_000_000
        with tarfile.open(path) as bundle:
            members = bundle.getmembers()
            names = {member.name for member in members}
            assert all(member.isfile() for member in members), path
            assert len(names) == len(members) == archive["files"], path
            assert not seen.intersection(names), path
            seen.update(names)
            bundle.extractall(output, filter="data")
    assert seen == manifest["files"].keys()
    for name, expected in manifest["files"].items():
        assert sha(output / name) == expected, name
    accepted = output / "accepted"
    execution = json.loads((accepted / "execution.json").read_text())
    for build in execution["builds"]:
        label = str(build["step_s"]).replace(".", "p")
        manifest_path = accepted / ("source" + label + "-manifest.json")
        assert sha(manifest_path) == build["identity"]["source_manifest_sha256"]
        assert build["identity"]["internal_max_dt_s"] == build["step_s"]
        for name, expected in json.loads(manifest_path.read_text()).items():
            assert sha(accepted / ("source" + label) / name) == expected
    actual = score(accepted)
    expected = json.loads((evidence / "results.json").read_text())
    compared = compare(expected, actual)
    receipt = {"success": True, "raw_files_verified": len(manifest["files"]), "scalar_scores_compared": compared,
               "archives_verified": len(manifest["archives"]),
               "max_archive_bytes": max(item["bytes"] for item in manifest["archives"]),
               "publication_asset_limit_bytes": 8_000_000,
               "cases": actual["cases"], "ledgers": actual["ledgers"],
               "exact_original_continuation_points": actual["one_parcel_continuation_exact_points"],
               "native_source_manifests_verified": len(execution["builds"]),
               "scope": "Reproduces arithmetic and native/source records. Full solver execution still requires the separately hashed forcing retained on compute."}
    (output / "public-reproduction.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
