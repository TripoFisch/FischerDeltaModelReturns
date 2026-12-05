"""Reproduce published restart/cloud arithmetic and verify every source record."""
from __future__ import annotations

import argparse
import json
import math
import tarfile
from pathlib import Path

from retained_context import calculate as context_score
from run_restarts import sha
from score import score as restart_score
from score_clouds import score as cloud_score


def compare(expected, actual, path="result"):
    if isinstance(expected, dict):
        assert expected.keys() == actual.keys(), path
        return sum(compare(value, actual[key], path + "." + key) for key, value in expected.items())
    if isinstance(expected, list):
        assert len(expected) == len(actual), path
        return sum(compare(a, b, path + f"[{index}]") for index, (a, b) in enumerate(zip(expected, actual)))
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
    evidence, out = here / "evidence", args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    manifest = json.loads((evidence / "raw-manifest.json").read_text())
    seen = set()
    for item in manifest["archives"]:
        path = evidence / item["name"]
        assert sha(path) == item["sha256"] and path.stat().st_size == item["bytes"] < 8_000_000
        with tarfile.open(path) as bundle:
            members = bundle.getmembers()
            names = {member.name for member in members}
            assert all(member.isfile() for member in members)
            assert len(names) == len(members) == item["files"] and not seen.intersection(names)
            seen.update(names)
            bundle.extractall(out, filter="data")
    assert seen == manifest["files"].keys()
    for name, expected in manifest["files"].items():
        assert sha(out / name) == expected, name
    source_manifests = 0
    for attempt in ("tests-attempt1", "tests-attempt2", "tests-attempt3"):
        execution = json.loads((out / attempt / "execution.json").read_text())
        for name, expected in execution["source_manifest"].items():
            assert sha(out / attempt / "source" / name) == expected
        source_manifests += 1
    execution = json.loads((out / "restarts-attempt1/execution.json").read_text())
    for build in execution["builds"]:
        label = str(build["step_s"]).replace(".", "p")
        mpath = out / "restarts-attempt1" / ("source" + label + "-manifest.json")
        assert sha(mpath) == build["identity"]["source_manifest_sha256"]
        assert build["identity"]["internal_max_dt_s"] == build["step_s"]
        for name, expected in json.loads(mpath.read_text()).items():
            assert sha(out / "restarts-attempt1" / ("source" + label) / name) == expected
        source_manifests += 1
    cloud = json.loads((out / "clouds-attempt2/execution.json").read_text())
    mpath = out / "clouds-attempt2/source-manifest.json"
    assert sha(mpath) == cloud["build"]["identity"]["source_manifest_sha256"]
    assert cloud["build"]["identity"]["internal_max_dt_s"] == 60
    for name, expected in json.loads(mpath.read_text()).items():
        assert sha(out / "clouds-attempt2/source" / name) == expected
    source_manifests += 1
    historical = json.loads((out / "retained-context/historical-builds.json").read_text())
    for step in (15, 30):
        build = next(b for b in historical["builds"] if b["inner_s"] == step)
        mpath = out / "retained-context" / f"source{step}-manifest.json"
        assert sha(mpath) == build["source_manifest_sha256"] == build["identity"]["source_manifest_sha256"]
        assert build["identity"]["internal_max_dt_s"] == step
        for name, expected in json.loads(mpath.read_text()).items():
            assert sha(out / "retained-context" / f"source{step}" / name) == expected
        source_manifests += 1
    restarts = restart_score(out / "restarts-attempt1")
    clouds = cloud_score(out / "clouds-attempt2")
    context = context_score(out / "retained-context", out / "clouds-attempt2")
    comparisons = compare(json.loads((evidence / "restart-results.json").read_text()), restarts)
    comparisons += compare(json.loads((evidence / "cloud-results.json").read_text()), clouds)
    comparisons += compare(json.loads((evidence / "retained-fixed-step-context.json").read_text()), context)
    receipt = {"success": True, "raw_files_verified": len(seen), "source_manifests_verified": source_manifests,
               "scalar_comparisons": comparisons, "restart_cases": restarts["cases"], "restart_ledgers": restarts["ledgers"],
               "cloud_cases": clouds["cases"], "cloud_ledgers": clouds["hourly_ledgers"], "exact_legacy_cloud_rows": clouds["exact_legacy_rows"],
               "historical_context_cases": context["retained_cases"], "additional_native_cases": context["new_cases"],
               "scope": "Public archive/source/identity verification and arithmetic reproduction; fresh native execution requires separately hashed forcing retained on compute."}
    (out / "public-reproduction.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
