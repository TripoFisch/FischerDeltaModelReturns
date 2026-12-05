"""Verify complete audit outputs, source identities, binding receipts and CPU ratios."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import tarfile
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def calculate(root, evidence):
    tests = {}
    for attempt in ("tests-attempt1", "tests-final-contract1", "tests-final-contract2"):
        execution = read(root / attempt / "execution.json")
        for name, digest in execution["source_manifest"].items():
            assert sha(root / attempt / "source" / name) == digest
        tests[attempt] = {"success": execution["success"], "native_tests_passed": sum(map(int, re.findall(
            r"test result: ok\. (\d+) passed", (root / attempt / "1.log").read_text())))}
    assert tests["tests-attempt1"]["success"] and tests["tests-final-contract2"]["success"]
    assert not tests["tests-final-contract1"]["success"]
    assert "items_after_statements" in (root / "tests-final-contract1/2.log").read_text()
    benchmark = read(root / "benchmark-attempt1/execution.json")
    assert benchmark["success"] and benchmark["excluded_output_fields"] == [] and len(benchmark["cases"]) == 12
    for build in benchmark["builds"]:
        stem = "source-" + build["arm"]
        manifest = root / "benchmark-attempt1" / (stem + "-manifest.json")
        assert sha(manifest) == build["identity"]["source_manifest_sha256"]
        for name, digest in read(manifest).items():
            assert sha(root / "benchmark-attempt1" / stem / name) == digest
    cases = {}
    ledgers = 0
    for case in benchmark["cases"]:
        stem = case["arm"] + "-" + case["name"]
        output = root / "benchmark-attempt1/runs" / (stem + ".jsonl")
        assert sha(output) == case["output_sha256"] == case["reference_sha256"]
        assert sha(root / "benchmark-attempt1/reference" / (case["name"] + ".jsonl")) == sha(output)
        assert sha(root / "benchmark-attempt1/specs" / (case["name"] + ".json")) == case["spec_sha256"]
        resource = root / "benchmark-attempt1/runs" / (stem + "-resources.json")
        assert sha(resource) == case["resources_sha256"] and read(resource) == case["resources"]
        assert case["resources"]["exit_code"] == 0 and case["complete_raw_parity"]
        cases[case["arm"], case["name"]] = case
        ledgers += len(output.read_text().splitlines())
    comparisons = []
    for name in sorted({case["name"] for case in benchmark["cases"]}):
        frozen, optimized = [cases[arm, name]["resources"] for arm in ("frozen", "optimized")]
        a, b = [value["user_s"] + value["system_s"] for value in (frozen, optimized)]
        comparisons.append({"name": name, "frozen_cpu_s": a, "optimized_cpu_s": b, "speedup": a / b,
                            "frozen_wall_s": frozen["wall_s"], "optimized_wall_s": optimized["wall_s"],
                            "frozen_rss_KiB": frozen["max_rss_KiB"], "optimized_rss_KiB": optimized["max_rss_KiB"]})
    final = read(root / "final-contract2/execution.json")
    assert final["success"] and len(final["cases"]) == 2 and final["excluded_output_fields"] == []
    manifest = root / "final-contract2/source-manifest.json"
    assert sha(manifest) == final["identity"]["source_manifest_sha256"]
    for name, digest in read(manifest).items():
        assert sha(root / "final-contract2/source" / name) == digest
    final_ledgers = 0
    for case in final["cases"]:
        output = root / "final-contract2/runs" / (case["name"] + ".jsonl")
        assert sha(output) == case["output_sha256"] == case["reference_sha256"]
        assert sha(output) == sha(root / "benchmark-attempt1/reference" / output.name)
        assert sha(root / "final-contract2/specs" / (case["name"] + ".json")) == case["spec_sha256"]
        final_ledgers += len(output.read_text().splitlines())
    py_before = read(root / "invalid-load-before/result.json")
    py_after = read(root / "final-contract2/invalid-load-after/result.json")
    assert py_before["malformed_day_rejected"] and not py_before["valid_retry_succeeds"]
    assert py_after["malformed_day_rejected"] and py_after["valid_retry_succeeds"]
    for label, result in (("before", py_before), ("after", py_after)):
        assert sha(root / "bindings" / label / "libfdmr_py.so") == result["library_sha256"]
        assert sha(root / "executed/check_load_recovery.py") == result["source_sha256"]
        receipt = read(evidence / ("wasm-arity-" + label + ".json"))
        assert receipt["cases"][0]["accepted"]
        assert all(row["accepted"] == (label == "before") for row in receipt["cases"][1:])
        assert sha(evidence / ("wasm-" + label) / "fdmr_wasm_bg.wasm") == receipt["wasm_sha256"]
        assert sha(evidence / ("wasm-" + label) / "fdmr_wasm.js") == receipt["js_sha256"]
    return {"success": True, "benchmark_cases": 12, "benchmark_raw_rows": ledgers,
            "excluded_scientific_fields": [], "final_source_parity_cases": 2, "final_source_raw_rows": final_ledgers,
            "forcing_files": len(benchmark["fields"]), "forcing_manifest_same": final["fields"] == benchmark["fields"],
            "tests": tests, "paired_performance": comparisons,
            "python_valid_retry_before": False, "python_valid_retry_after": True,
            "wasm_malformed_cases_accepted_before": 3, "wasm_malformed_cases_accepted_after": 0,
            "scope": "Exact numerical behavior and performance/input contracts, not accuracy against observations. Default legacy remains unchanged."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--write-summary", action="store_true")
    args = parser.parse_args()
    evidence = Path(__file__).resolve().parent / "evidence"
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    manifest = read(evidence / "compute-manifest.json")
    seen = set()
    for name, record in manifest["archives"].items():
        path = evidence / name
        assert sha(path) == record["sha256"] and path.stat().st_size == record["bytes"] < 8_000_000
        with tarfile.open(path) as bundle:
            members = bundle.getmembers()
            names = {member.name for member in members}
            assert all(member.isfile() for member in members) and len(names) == len(members) == record["members"]
            assert not seen.intersection(names)
            seen.update(names)
            bundle.extractall(out, filter="data")
    assert seen == manifest["files"].keys()
    for name, record in manifest["files"].items():
        path = out / name
        assert sha(path) == record["sha256"] and path.stat().st_size == record["bytes"]
    summary = calculate(out, evidence)
    if args.write_summary:
        (evidence / "audit-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    else:
        assert summary == read(evidence / "audit-summary.json")
    receipt = {"success": True, "raw_files_verified": len(seen), "benchmark_cases": 12, "final_source_cases": 2,
               "reproduced_summary": True, "scope": "Archive/source identity and arithmetic reproduction. Fresh native runs require retained environmental forcing on compute; no forcing is fabricated."}
    (out / "reproduction.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
