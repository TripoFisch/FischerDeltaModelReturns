"""Run frozen native comparisons after a successful independent build receipt."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("source", type=Path)
    args = p.parse_args()
    root, source = args.root.resolve(), args.source.resolve()
    if not source.is_relative_to(root) or not source.is_dir():
        raise ValueError("source must be an existing frozen child")
    receipt = root / "experiment-queue.json"
    if receipt.exists():
        raise ValueError("do not overwrite a prior queue")
    state = {"status": "waiting-for-build", "source": str(source), "commands": []}
    def save():
        pending = receipt.with_suffix(".pending")
        pending.write_text(json.dumps(state, indent=2) + "\n")
        pending.replace(receipt)
    save()
    try:
        deadline = time.monotonic() + 1800
        while True:
            build_file = root / "build-final.json"
            build = json.loads(build_file.read_text()) if build_file.exists() else {"status": "waiting"}
            if build["status"] == "failed":
                raise ValueError("build failed; no numerical experiments started")
            if build["status"] == "passed":
                break
            if time.monotonic() >= deadline:
                raise TimeoutError("bounded build wait expired")
            time.sleep(2)
        binary = Path(build["binary"])
        if hashlib.sha256(binary.read_bytes()).hexdigest() != build["binary_sha256"]:
            raise ValueError("tested binary differs")
        state.update(status="running", binary_sha256=build["binary_sha256"])
        save()
        env = {**os.environ, "PYTHONPATH": str(binary.parent)}
        scripts = source / "tools/validation/gate_native_midpoint"
        commands = [
            [sys.executable, str(scripts / "run_pure.py"), str(root / "pure-trial"), "--mode", "trial"],
            [sys.executable, str(scripts / "run_pure.py"), str(root / "pure-adaptive"), "--mode", "adaptive"],
        ]
        for family in ("mode", "dye"):
            for method in ("default", "midpoint"):
                commands.append([sys.executable, str(scripts / "run_block.py"), str(root / (family + "-" + method)),
                                 "--family", family, "--method", method])
        commands.append([sys.executable, str(scripts / "audit_block.py"),
                         "--mode-default", str(root / "mode-default"), "--mode-midpoint", str(root / "mode-midpoint"),
                         "--dye-default", str(root / "dye-default"), "--dye-midpoint", str(root / "dye-midpoint"),
                         "--receipt", str(root / "block-independent-audit.json")])
        for command in commands:
            row = {"command": command}
            state["commands"].append(row)
            save()
            start = time.monotonic()
            result = subprocess.run(command, cwd=source, env=env, check=False, timeout=7200)
            row.update(returncode=result.returncode, wall_seconds=time.monotonic() - start)
            save()
        state["status"] = "passed" if all(r["returncode"] == 0 for r in state["commands"]) else "completed-with-failures"
    except BaseException as error:
        state.update(status="failed", error=repr(error))
        raise
    finally:
        save()
    if state["status"] != "passed":
        raise SystemExit("some comparisons failed; complete queue receipts retained")


if __name__ == "__main__":
    main()
