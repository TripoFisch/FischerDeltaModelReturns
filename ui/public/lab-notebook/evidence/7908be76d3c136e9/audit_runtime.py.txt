"""Read-only completeness, timing-window and default-identity runtime audit."""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import statistics


def audit(folder):
    result = json.loads((folder / "results.json").read_text())
    plan = json.loads((folder / "plan.json").read_text())
    source_hash = hashlib.sha256((folder / "runtime_benchmark.py").read_bytes()).hexdigest()
    assert source_hash == plan["source_sha256"] == result["source_sha256"]
    variants = ("untouched", "candidate_default", "candidate_opt_in")
    expected = {(c, repetition, position, v) for c in plan["cases"]
                for repetition, order in enumerate(itertools.permutations(variants)) for position, v in enumerate(order)}
    actual = {(s["case"], s["repetition"], s["position"], s["variant"]) for s in result["samples"]}
    assert actual == expected and len(result["samples"]) == len(expected) == 54
    summaries = []
    for case in plan["cases"]:
        rows = [s for s in result["samples"] if s["case"] == case]
        assert len({r["advances"] for r in rows}) == 1
        assert len({r["native_substeps"] for r in rows}) == 1
        default_hashes = {r["final_state_sha256"] for r in rows if r["variant"] != "candidate_opt_in"}
        assert len(default_hashes) == 1
        for variant in variants:
            values = [r for r in rows if r["variant"] == variant]
            assert len({r["final_state_sha256"] for r in values}) == 1
            binary = plan["extensions"]["baseline" if variant == "untouched" else "candidate"]
            assert all(v["binary_sha256"] == binary and all(math.isfinite(v[k]) for k in ("wall_seconds", "cpu_seconds"))
                       and min(v["wall_seconds"], v["cpu_seconds"]) >= .5 for v in values)
            summary = next(s for s in result["summary"] if s["case"] == case and s["variant"] == variant)
            for kind in ("wall_seconds", "cpu_seconds"):
                numbers = [v[kind] for v in values]
                baseline = [r[kind] for r in rows if r["variant"] == "untouched"]
                assert summary[kind] == {"min": min(numbers), "median": statistics.median(numbers), "max": max(numbers),
                                         "median_ratio_to_untouched": statistics.median(numbers) / statistics.median(baseline)}
            summaries.append(summary)
    return {"passed": True, "auditor_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "samples": len(actual), "case_count": len(plan["cases"]),
            "minimum_wall_seconds": min(r["wall_seconds"] for r in result["samples"]),
            "minimum_cpu_seconds": min(r["cpu_seconds"] for r in result["samples"]),
            "all_default_state_and_port_hashes_equal": True, "all_variants_have_same_native_substep_count_per_case": True,
            "summary": summaries, "scope": "Timing evidence audit; no statistical speed or physical skill criterion"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = audit(args.directory)
    if args.output:
        with args.output.open("x") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
    else:
        print(json.dumps(report, indent=2))
