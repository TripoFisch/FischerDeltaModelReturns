"""Exercise the actual generated notebook's downloadable dependency closure."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notebook", type=Path, help="Actual generated ui/public/lab-notebook directory")
    parser.add_argument("destination", type=Path, help="New empty download-only directory")
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    args.destination.mkdir(exist_ok=False)
    manifest_path = args.notebook / "manifest.json"
    manifest = json.loads(manifest_path.read_text())
    entry = next(e for e in manifest["entries"] if e["id"] == "gate-transport-candidate-20261206")
    copied = []
    prefix = "tools/validation/gate_transport_candidate/"
    for evidence in entry["evidence"]:
        download = args.notebook / evidence["url"]
        assert sha(download) == evidence["sha256"]
        if not evidence["source"].startswith(prefix):
            continue
        relative = evidence["source"][len(prefix):]
        target = args.destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(download, target)
        copied.append({**evidence, "restored_relative_path": relative})
    receipt = {"scope": "Actual generated notebook evidence URLs; no source-repository files used to assemble the download-only tree",
               "generated_manifest_sha256": sha(manifest_path), "entry_record_sha256": entry["record_sha256"],
               "verifier_sha256": sha(Path(__file__)), "copied": copied, "checks": []}
    for script, extra in (("reproduce.py", []), ("reproduce_coupled.py", []),
                          ("decompose_coupled.py", ["--check", "evidence/coupled-a/component-sensitivity.json"])):
        started = time.perf_counter()
        command = [sys.executable, script, "--temporary-parent", str(args.destination), *extra]
        result = subprocess.run(command, cwd=args.destination, capture_output=True, text=True)
        row = {"command": ["python", *command[1:]], "returncode": result.returncode,
               "seconds": time.perf_counter() - started, "stdout": result.stdout, "stderr": result.stderr}
        receipt["checks"].append(row)
        if result.returncode:
            break
    receipt["passed"] = len(receipt["checks"]) == 3 and all(r["returncode"] == 0 for r in receipt["checks"])
    with args.receipt.open("x") as stream:
        json.dump(receipt, stream, indent=2)
        stream.write("\n")
    print(json.dumps({"passed": receipt["passed"], "downloaded_files": len(copied),
                      "checks": [{k: r[k] for k in ("command", "returncode", "seconds")} for r in receipt["checks"]]}, indent=2))
    return 0 if receipt["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
