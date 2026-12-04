"""Run the fixed transport windows sequentially; gate only on preregistered physics."""
import argparse
import hashlib
import json
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path


def physical_gate(result):
    checks = {"prior_ec_pointwise_parity": all(result["baseline_pointwise_parity"].values())}
    for name, branch in result["branches"].items():
        checks[name + "_roundtrip"] = branch["origin_roundtrip_maximum_ec_error_uScm"] <= 1e-6
        residual = branch["audit"]["residual_over_throughput"]
        checks[name + "_budget"] = residual is not None and abs(residual) <= 1e-6
    return checks


def main(plan, frozen, reference, output):
    script = Path(__file__).with_name("transport_followup.py")
    paths = [plan, script, Path(__file__)]
    hashes = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    receipt = {"started_utc": datetime.now(UTC).isoformat(), "frozen_sha256": hashes, "events": []}
    for event in json.loads(plan.read_bytes())["events"]:
        if hashes != {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}:
            raise ValueError("declared code or plan changed during suite")
        name = event["name"]
        dest = output / (name + ".json")
        command = [sys.executable, str(script), str(plan), name, str(frozen), str(dest)]
        if not name.startswith("reserved_"):
            command += ["--reference", str(reference / (name + ".json"))]
        started = datetime.now(UTC).isoformat()
        completed = subprocess.run(command, check=False)
        entry = {"name": name, "started_utc": started, "finished_utc": datetime.now(UTC).isoformat(),
                 "command": command, "returncode": completed.returncode}
        if dest.exists():
            entry["result_sha256"] = hashlib.sha256(dest.read_bytes()).hexdigest()
            entry["physical_gate"] = physical_gate(json.loads(dest.read_bytes()))
        receipt["events"].append(entry)
        (output / "suite-receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8", newline="\n")
        if completed.returncode or not all(entry.get("physical_gate", {"failed": False}).values()):
            raise ValueError("physical/parity gate failed; no later windows run")
    print("All fixed windows finished without score-based selection", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("plan", "frozen", "reference", "output"):
        parser.add_argument(field, type=Path)
    args = parser.parse_args()
    main(args.plan, args.frozen, args.reference, args.output)
