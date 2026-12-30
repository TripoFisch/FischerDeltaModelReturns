"""Verify source receipts and three paired error budgets offline."""

from pathlib import Path
import hashlib
import json
import os
import subprocess
import sys

directory = Path(__file__).resolve().parent
prior = directory.parent / "hope216_margin_20261230"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory():
    result = dict(results={}, scripts={}, plans={})
    for group, names in {
        "results": ["bounds.json", "shelf.json", "switch.json"],
        "scripts": ["sensitivity.py", "shelfcalc.py", "overflow.py", "verify216.py"],
        "plans": ["headloss.md", "shelf.md", "overflow.md"],
    }.items():
        result[group] = {k: sha(directory / k) for k in names}
    result["source"] = sha(prior / "checks.json")
    return result


if __name__ == "__main__":
    assert __debug__ and len(sys.argv) == 3 and "fetch" not in sys.argv
    pinned = inventory()
    source = json.loads((prior / "checks.json").read_text())
    checks = directory / "checks.json"
    if checks.is_file():
        assert json.loads(checks.read_text()) == pinned
    for group in ("results", "plans", "scripts"):
        for name, digest in source[group].items():
            assert sha(prior / name) == digest
    for method in ("sensitivity.py", "shelfcalc.py", "overflow.py"):
        subprocess.run(
            [sys.executable, "-B", directory / method, *sys.argv[1:]],
            check=True,
            stdout=subprocess.DEVNULL,
            env=dict(
                os.environ,
                OPENBLAS_NUM_THREADS="1",
                OMP_NUM_THREADS="1",
                PROJ_NETWORK="OFF",
            ),
            timeout=90,
        )
    assert pinned == inventory()
    if not checks.is_file():
        with checks.open("x") as f:
            json.dump(pinned, f, indent=2, sort_keys=True)
            f.write("\n")
    print("Three paired tests and earlier evidence verified")
