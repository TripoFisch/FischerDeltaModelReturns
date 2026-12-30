"""Collect deterministic receipts without retaining data files or service names."""

from __future__ import annotations

import argparse
import csv
import json
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

from renewal_cases import CASES, scenario
from renewal_policy import POLICIES, ROOT, SOURCE_SHA

HERE = Path(__file__).resolve().parent
INPUTS = {
    "plan.json": (
        HERE / "plan.json",
        "c12e459d4dc925a2f5323db93f6177774e992a164f950590b6de303f78943eea",
    ),
    "schedule.md": (
        HERE / "schedule.md",
        "99d528d83f4b97056d663d14692dec8f25c1f235dd928aa95521b319c0fbc279",
    ),
    "regions/rhine-meuse/sea.toml": (
        ROOT / "regions/rhine-meuse/sea.toml",
        "334e3f8ab04b1e6518242c462b016b0187b201803e67bc3c36ab75f92f47d15f",
    ),
    "python/fdmr_adapters/cmems.py": (
        ROOT / "python/fdmr_adapters/cmems.py",
        "cdd4221585a7551a256dca20d311e63d5af1dcf0cbe05a369a5faff0394622d4",
    ),
    "python/tests/test_sea.py": (
        ROOT / "python/tests/test_sea.py",
        "7593e64a61aa15fecc4830699dcd25ed93ad8978fc5bb7c1b279186a4605c930",
    ),
    "python/fdmr_runner/coast.py": (
        ROOT / "python/fdmr_runner/coast.py",
        "9ab6bd9e3402897a2b2e972394cc32eb21a2244d1a557900fb1241fdf8987757",
    ),
}


def verify():
    sources = {"python/fdmr_runner/sea.py": SOURCE_SHA}
    for key, (file, digest) in INPUTS.items():
        if sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Expected registered version of {key}")
        sources[key] = digest
    return sources


def summary(rows):
    history = [r for r in rows if r["state"] != "published"]
    last = rows[-1]
    retry = rows[1:]
    peak = max(history, key=lambda x: x["retained_bytes"])
    return {
        "initial_files": rows[0]["files"],
        "initial_bytes": rows[0]["retained_bytes"],
        "held": len(history),
        "subset_calls": sum(len(r["requests"]) for r in retry),
        "descriptions": 4 * len(rows),
        "static": 1,
        "service_failures": sum(len(r["failed"]) for r in retry),
        "malformed": sum(len(r["malformed"]) for r in retry),
        "complete_responses": sum(r["responses"] for r in retry),
        "supported_responses": sum(r["good"] for r in retry),
        "probes_refused": sum(r["screen_rejected"] for r in retry),
        "probes_kept": sum(r["screen_reused"] for r in retry),
        "transferred": sum(r["sent_bytes"] for r in retry),
        "max_held_files": max(r["files"] for r in history),
        "max_held_bytes": peak["retained_bytes"],
        "max_held_rejected": max(r["rejected"] for r in history),
        "last_held_bytes": history[-1]["retained_bytes"],
        "recovered": last["hour"],
        "checked": last["public_issue"],
        "end": last["end"],
        "from_recovery": last["end"] - last["hour"],
        "from_check": last["end"] - last["public_issue"],
        "common_hours": last["coverage_count"],
        "final_files": last["files"],
        "final_bytes": last["retained_bytes"],
    }


def run_once(label, case):
    with TemporaryDirectory() as base, redirect_stdout(StringIO()):
        return scenario(case, label, Path(base))


def evaluate(labels, cases, output):
    data = {"inputs": verify(), "cases": {}}
    all_rows = []
    for case in cases:
        sets = {}
        for label in labels:
            rows = run_once(label, case)
            sets[label] = summary(rows)
            all_rows.extend(rows)
            s = sets[label]
            print(
                case,
                label,
                "requests",
                s["subset_calls"],
                "max",
                s["max_held_files"],
                s["max_held_bytes"],
                "recovery",
                s["recovered"],
                "checked",
                s["checked"],
                "end",
                s["end"],
                flush=True,
            )
        data["cases"][case] = sets
    output.mkdir(parents=True, exist_ok=True)
    with (output / "attempts.csv").open("x", encoding="utf-8", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(all_rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(all_rows)
    with (output / "results.json").open("x", encoding="utf-8") as fp:
        json.dump(data, fp, sort_keys=True, allow_nan=False, indent=2)
        fp.write("\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("output", type=Path)
    ap.add_argument("--policy", choices=POLICIES, action="append")
    ap.add_argument("--case", choices=CASES, action="append")
    args = ap.parse_args()
    evaluate(args.policy or POLICIES, args.case or CASES, args.output)
