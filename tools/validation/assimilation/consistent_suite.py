"""All four fixed consistent-initialization cases, retaining any failed cases."""
import argparse
import hashlib
import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def physical_gate(result):
    checks = {"legacy_origin_state_parity": result["legacy_origin_parity"]}
    for name, budget in (("archive_warmup", result["consistent_warmup"]["archive_budget"]),
                         ("own_warmup_analysis", result["own_warmup_and_analysis_budget"])):
        residual = budget["unaccounted_over_throughput"]
        checks[name + "_budget"] = residual is not None and abs(residual) <= 1e-6
    expected = sum(row["kappa_volume_added"] for row in result["analysis"])
    actual = result["own_warmup_and_analysis_budget"]["assimilated"]
    checks["analysis_inventory_counter"] = abs(expected - actual) <= 1e-10 * max(1., abs(expected))
    for name, branch in result["branches"].items():
        residual = branch["audit"]["residual_over_throughput"]
        checks[name + "_independent_budget"] = residual is not None and abs(residual) <= 1e-6
    return checks


def main(plan, frozen, references, output):
    script = Path(__file__).with_name("consistent_initialization.py")
    kernel = Path(__file__).with_name("transport_followup.py")
    paths = [plan, script, kernel, Path(__file__)]
    hashes = {str(p): digest(p) for p in paths}
    output.mkdir(parents=True, exist_ok=True)
    receipt = {"started_utc": datetime.now(UTC).isoformat(), "frozen_sha256": hashes, "events": []}
    log = output / "run.log"
    for event in json.loads(plan.read_bytes())["events"]:
        if hashes != {str(p): digest(p) for p in paths}:
            raise ValueError("frozen code or plan changed during suite")
        name = event["name"]
        dest = output / (name + ".json")
        reference = references / (name + ".json")
        command = [sys.executable, str(script), str(plan), name, str(frozen), str(reference), str(dest)]
        started = datetime.now(UTC).isoformat()
        offset = log.stat().st_size if log.exists() else 0
        completed = subprocess.run(command, check=False)
        entry = {"name": name, "started_utc": started, "finished_utc": datetime.now(UTC).isoformat(),
                 "command": command, "returncode": completed.returncode, "reference_sha256": digest(reference)}
        if dest.exists():
            entry["result_sha256"] = digest(dest)
            entry["physical_gate"] = physical_gate(json.loads(dest.read_bytes()))
        entry["interpretable"] = completed.returncode == 0 and all(entry.get("physical_gate", {"failed": False}).values())
        if log.exists():
            case_log = output / (name + ".log")
            case_log.write_bytes(log.read_bytes()[offset:])
            entry["case_log_sha256"] = digest(case_log)
        receipt["events"].append(entry)
        (output / "suite-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8", newline="\n")
    if not all(event["interpretable"] for event in receipt["events"]):
        raise ValueError("one or more cases failed; all predeclared cases attempted, failures retained without tuning")
    print("All four consistent-initialization cases passed physical gates", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("plan", "frozen", "references", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    main(args.plan, args.frozen, args.references, args.output)
