"""Record bounded research units after all declared replay jobs have finished."""
from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path
import statistics
import subprocess

UNITS = ("fdmr-particle-baseline-j1.service", "fdmr-particle-baseline-j2.service",
         "fdmr-particle-baseline-rest-j3.service", "fdmr-particle-repair-j4.service", "fdmr-particle-score-j6.service")
PROPERTIES = ("ActiveState", "SubState", "Result", "ExecMainStatus", "CPUUsageNSec", "MemoryPeak", "CPUQuotaPerSecUSec",
              "MemoryHigh", "MemoryMax", "MemorySwapMax", "Slice", "ExecMainStartTimestamp", "ExecMainExitTimestamp")
PROPERTIES += ("ExecMainStartTimestampMonotonic", "ExecMainExitTimestampMonotonic")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.out.exists():
        raise ValueError("Use a fresh resource receipt path")
    rows = []
    for unit in UNITS:
        command = ["systemctl", "show", unit, "--no-pager"]
        for property_name in PROPERTIES:
            command.extend(("-p", property_name))
        values = dict(line.split("=", 1) for line in subprocess.check_output(command, text=True).splitlines())
        if values["ActiveState"] not in ("active", "failed") or values["SubState"] not in ("exited", "failed"):
            raise ValueError("A declared job has not finished")
        expected = "exit-code" if unit in (UNITS[0], UNITS[3]) else "success"
        if values["Result"] != expected:
            raise ValueError("Unexpected job failure; retain and diagnose before publication")
        elapsed = (int(values["ExecMainExitTimestampMonotonic"])-int(values["ExecMainStartTimestampMonotonic"]))/1e6
        rows.append({"unit": unit, "properties": values, "wall_elapsed_s": elapsed})
    root = args.out.resolve().parent
    scored = json.loads((root/"all-scores/results.json").read_text())
    if scored.get("primary_168_complete") is not True:
        raise ValueError("Complete primary matrix required for runtime comparison")
    executed = {}
    for item in scored["receipts"]:
        directory = Path(item["runs"])
        if not directory.is_absolute():
            directory = root/directory
        receipt = json.loads((directory/"execution.json").read_text())
        executed.update({c["name"]: c for c in receipt["cases"]})
    grouped = {branch: {} for branch in ("baseline", "repair")}
    for case in scored["cases"]:
        if case["branch"] in grouped:
            key = tuple(case[k] for k in ("site", "phase_hour", "mode", "seed", "inner_s", "storage"))
            grouped[case["branch"]][key] = case
    if grouped["baseline"].keys() != grouped["repair"].keys() or len(grouped["baseline"]) != 84:
        raise ValueError("All84 runtime pairs required")
    runtime_pairs = []
    for key, base in grouped["baseline"].items():
        fixed = grouped["repair"][key]
        baseline_s, repair_s = executed[base["name"]]["elapsed_s"], executed[fixed["name"]]["elapsed_s"]
        runtime_pairs.append({"baseline": base["name"], "repair": fixed["name"], "baseline_wall_s": baseline_s,
                              "repair_wall_s": repair_s, "repair_over_baseline": repair_s/baseline_s})
    ratios = [pair["repair_over_baseline"] for pair in runtime_pairs]
    result = {"recorded_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "units": rows,
              "total_CPU_seconds": sum(int(row["properties"]["CPUUsageNSec"])/1e9 for row in rows),
              "sum_unit_wall_seconds": sum(row["wall_elapsed_s"] for row in rows),
              "research_elapsed_span_seconds": (max(int(row["properties"]["ExecMainExitTimestampMonotonic"]) for row in rows)-min(int(row["properties"]["ExecMainStartTimestampMonotonic"]) for row in rows))/1e6,
              "largest_unit_memory_peak_bytes": max(int(row["properties"]["MemoryPeak"]) for row in rows),
              "runtime_pairs": runtime_pairs,
              "runtime_ratio_summary": {"pairs": 84, "median": statistics.median(ratios), "mean": statistics.mean(ratios), "minimum": min(ratios), "maximum": max(ratios),
                                        "maximum_case_wall_seconds": max(max(p["baseline_wall_s"], p["repair_wall_s"]) for p in runtime_pairs),
                                        "interpretation": "Matched case wall times under4-worker bounded jobs, not a controlled performance benchmark. Host load, cache and scheduling differ."},
              "retained_failure": "j1 built all baseline binaries but could not read a root-owned frozen input as fdmr. No replay ran. j2 used the same bounds as root, leaving source permissions unchanged.",
              "retained_scoring_failure": "j4 completed every model replay, then its score guard rejected literal path differences between frozen copied fields and byte-identical original fields. j6 requires a strict mesh/day bijection and both actual SHA256 values, while retaining cross-cohort full forcing-map equality. No model replay or input was changed.",
              "limits": "Replay jobs sequential, each at most4 CPU equivalents/10GiB/zero swap, inside the shared8CPU/22GiB research slice. Other independently assigned audit/manufactured-test jobs are not counted here."}
    args.out.write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({"jobs": len(rows), "CPU_seconds": result["total_CPU_seconds"], "largest_memory_peak_bytes": result["largest_unit_memory_peak_bytes"]}), flush=True)


if __name__ == "__main__":
    main()
