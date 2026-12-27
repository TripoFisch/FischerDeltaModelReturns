"""Check the published Pompton commands and run the original tests in fresh processes."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FLOW = HERE.parent/"pompton_flow_20261227"
ORDERS = (
    ("pompton",),
    ("pompton_flow",),
    ("pompton", "pompton_flow"),
    ("pompton_flow", "pompton"),
    ("green_passaic", "pompton", "pompton_flow"),
)


def digest():
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(FLOW.glob("*.json"))}


def execute():
    original = digest()
    results = []
    for cmd in ("route", "components", "correction"):
        proc = subprocess.run([sys.executable, "-B", cmd+".py"], cwd=FLOW, capture_output=True, text=True)
        assert proc.returncode == 0, proc.stderr
        assert digest() == original
        print(cmd, "unchanged", flush=True)
    for order in ORDERS:
        tests = [f"python/tests/test_{name}.py" for name in order]
        run = subprocess.run(
            [sys.executable, "-B", "-m", "pytest", "-q", "--tb=short", "-p", "no:cacheprovider", *tests],
            cwd=ROOT, capture_output=True, text=True,
        )
        marker = "No module named 'river_trial'"
        missing = run.stdout.count(marker)
        if run.returncode:
            assert run.returncode == 1 and missing == 5, (run.stdout, run.stderr)
        result = dict(tests=list(order), status=run.returncode, missing=missing,
                      summary=run.stdout.strip().splitlines()[-1].split(" in ")[0])
        print(result, flush=True)
        results.append(result)
    assert digest() == original
    return dict(reports=original, runs=results)


if __name__ == "__main__":
    report = execute()
    print(json.dumps(report))
    sys.exit(any(row["status"] != 0 for row in report["runs"]))
