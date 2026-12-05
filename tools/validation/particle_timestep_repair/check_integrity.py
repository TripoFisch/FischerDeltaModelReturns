"""Require exact dynamics and diagnostics after isolated native rebuilds."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from run import sha, write


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--old-specs", type=Path, required=True)
    parser.add_argument("--old-runs", type=Path, required=True)
    parser.add_argument("--new-specs", type=Path, required=True)
    parser.add_argument("--new-runs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    oldspec = json.loads((args.old_specs/"receipt.json").read_text())
    newspec = json.loads((args.new_specs/"receipt.json").read_text())
    if oldspec["cohort"] != "isolation" or newspec["cohort"] != "integrity" or len(newspec["cases"]) != 6:
        raise ValueError("Exact declared six integrity cases required")
    oldcases = {r["name"]: r for r in oldspec["cases"]}
    executions = []
    for specdir, rundir in ((args.old_specs, args.old_runs), (args.new_specs, args.new_runs)):
        ex = json.loads((rundir/"execution.json").read_text())
        if ex["success"] is not True or ex["spec_receipt_sha256"] != sha(specdir/"receipt.json"):
            raise ValueError("Complete exact prior/current execution required")
        executions.append({r["name"]: r for r in ex["cases"]})
    results = []
    for new in newspec["cases"]:
        old = oldcases[new["name"]]
        a, b = args.old_runs/(old["name"]+".jsonl"), args.new_runs/(new["name"]+".jsonl")
        if sha(old["file"]) != old["sha256"] or sha(new["file"]) != new["sha256"] or old["sha256"] != new["sha256"]:
            raise ValueError("Integrity replay specification changed")
        if sha(a) != executions[0][old["name"]]["output_sha256"] or sha(b) != executions[1][new["name"]]["output_sha256"]:
            raise ValueError("Executed output bytes changed")
        left = [json.loads(line) for line in a.read_text().splitlines()]
        right = [json.loads(line) for line in b.read_text().splitlines()]
        exact = left == right and len(left) == 336
        results.append({"name": new["name"], "rows": len(left), "exact_parsed_rows": exact,
                        "old_output_sha256": sha(a), "new_output_sha256": sha(b),
                        "old_binary_sha256": old["binary_sha256"], "new_binary_sha256": new["binary_sha256"]})
    receipt = {"success": all(r["exact_parsed_rows"] for r in results), "cases": results, "hourly_ledgers": sum(r["rows"] for r in results),
               "source_sha256": sha(__file__), "amendment_sha256": sha(Path(__file__).with_name("integrity-amendment.json")),
               "old_spec_receipt_sha256": sha(args.old_specs/"receipt.json"), "new_spec_receipt_sha256": sha(args.new_specs/"receipt.json")}
    write(args.out/"results.json", receipt)
    if not receipt["success"]:
        raise ValueError("Isolated-build identity/dynamics parity fails; candidate interpretation blocked")
    print(json.dumps({"integrity_cases": 6, "exact_hourly_rows": receipt["hourly_ledgers"]}), flush=True)


if __name__ == "__main__":
    main()
