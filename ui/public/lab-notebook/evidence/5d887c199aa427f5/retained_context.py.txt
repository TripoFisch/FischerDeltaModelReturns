"""Retain matched historical fixed15/30 runs as descriptive context, not new trials."""
from __future__ import annotations

import argparse
import json
import shutil
import statistics
from pathlib import Path

from run_restarts import rows, sha, tree, write
from score_clouds import difference, fractions


def calculate(root, clouds):
    metadata = json.loads((root / "context.json").read_text())
    assert sha(__file__) == metadata["source_sha256"]
    prior_receipt = json.loads((root / "historical-spec-receipt.json").read_text())
    current_receipt = json.loads((clouds / "execution.json").read_text())
    assert prior_receipt["fields"] == current_receipt["fields"]
    historical = {}
    for case in metadata["cases"]:
        name = case["name"]
        spec = root / "specs" / (name + ".json")
        output = root / "runs" / (name + ".jsonl")
        assert sha(spec) == case["spec_sha256"] and sha(output) == case["output_sha256"]
        original = json.loads((clouds / "reference" / (case["reference60"] + ".json")).read_text())
        assert json.loads(spec.read_text()) == original
        data = rows(output)
        assert [r["hours"] for r in data] == list(range(1, 337))
        historical[case["site"], case["seed"], case["inner_s"]] = [fractions(row) for row in data]
    current = {}
    for case in json.loads((clouds / "execution.json").read_text())["cases"]:
        current[case["site"], case["seed"], case["policy"]] = [fractions(row) for row in rows(clouds / "runs" / (case["name"] + ".jsonl"))]
    comparisons = []
    for site in ("richmond_deep", "chipps"):
        metrics = historical[site, 2027, 15][0]
        fixed = {step: {metric: [statistics.mean(historical[site, seed, step][hour][metric] for seed in (2027, 2028, 2029)) for hour in range(336)] for metric in metrics} for step in (15, 30)}
        comparisons.append({"site": site, "comparison": "retained30_minus_retained15", "fractions": {metric: difference(fixed[30][metric], fixed[15][metric]) for metric in metrics}})
        for policy in ("legacy", "adaptive_1cm", "adaptive_1mm"):
            means = {metric: [statistics.mean(current[site, seed, policy][hour][metric] for seed in (2027, 2028, 2029)) for hour in range(336)] for metric in metrics}
            comparisons.append({"site": site, "comparison": policy + "_minus_retained15", "fractions": {metric: difference(means[metric], fixed[15][metric]) for metric in metrics}})
    return {"success": True, "retained_cases": 12, "new_cases": 0, "specs_identical_to_current_releases": True,
            "identical_forcing_files": len(prior_receipt["fields"]),
            "cases": metadata["cases"], "comparisons": comparisons,
            "interpretation": "Post-outcome descriptive fixed-step context. Historical elapsed times are not current per-case CPU benchmarks. All arms are numerical solutions rather than truth; stochastic paths differ across outer step counts."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prior", type=Path)
    parser.add_argument("clouds", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prior, clouds, out = args.prior.resolve(), args.clouds.resolve(), args.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    for directory in ("specs", "runs"):
        (out / directory).mkdir()
    build_root = prior / "repair-builds"
    builds = json.loads((build_root / "builds.json").read_text())
    execution = json.loads((prior / "repair-refinement-runs/execution.json").read_text())
    assert builds["success"] and execution["success"]
    spec_receipt = prior / "repair-refinement-specs/receipt.json"
    assert sha(spec_receipt) == execution["spec_receipt_sha256"]
    shutil.copyfile(spec_receipt, out / "historical-spec-receipt.json")
    shutil.copyfile(build_root / "builds.json", out / "historical-builds.json")
    shutil.copyfile(prior / "repair-refinement-runs/execution.json", out / "historical-execution.json")
    entries = []
    for step in (15, 30):
        source = build_root / ("source" + str(step))
        manifest = build_root / ("source" + str(step) + "-manifest.json")
        expected = json.loads(manifest.read_text())
        assert tree(source) == expected
        build = next(b for b in builds["builds"] if b["inner_s"] == step)
        assert sha(manifest) == build["source_manifest_sha256"] == build["identity"]["source_manifest_sha256"]
        assert build["identity"]["internal_max_dt_s"] == step
        assert sha(build["binary"]) == build["sha256"]
        shutil.copytree(source, out / source.name)
        shutil.copyfile(manifest, out / manifest.name)
        for site in ("richmond_deep", "chipps"):
            for seed in (2027, 2028, 2029):
                name = f"{site}-00-diffusive-{seed}-inner{step}-storage1-repair"
                spec = prior / "repair-refinement-specs" / (name + ".json")
                output = prior / "repair-refinement-runs" / (name + ".jsonl")
                case = next(c for c in execution["cases"] if c["name"] == name)
                assert sha(spec) == case["spec_sha256"] and sha(output) == case["output_sha256"]
                assert case["binary_sha256"] == build["sha256"] and case["exit_code"] == 0
                shutil.copyfile(spec, out / "specs" / spec.name)
                shutil.copyfile(output, out / "runs" / output.name)
                entries.append({"name": name, "site": site, "seed": seed, "inner_s": step,
                                "spec_sha256": sha(spec), "output_sha256": sha(output), "binary_sha256": build["sha256"],
                                "historical_elapsed_s": case["elapsed_s"],
                                "reference60": f"{site}-00-diffusive-{seed}-inner60-storage1-repair"})
    write(out / "context.json", {"cases": entries, "source_sha256": sha(__file__)})
    result = calculate(out, clouds)
    write(out / "results.json", result)
    print(json.dumps({k: result[k] for k in ("success", "retained_cases", "new_cases", "specs_identical_to_current_releases")}))


if __name__ == "__main__":
    main()
