"""Offline, versioned sediment research driver. Never contacts a live provider."""

import argparse
import hashlib
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
BEN = TOOLS / "ssc216_benicia_20261230"
SIGNAL = TOOLS / "ssc216_signal_20261230"
FLOCS = TOOLS / "ssc216_collisions_20261230"
OWN = (HERE, BEN, SIGNAL, FLOCS)
DEPENDENCIES = [
    TOOLS / f"delta_{name}_20261230"
    for name in ("ssc_field", "ssc_checks", "holland_mud", "mud_age", "mud_clock")
]


def run(*args):
    env = os.environ.copy()
    env["PYTHONPATH"] = os.pathsep.join(
        [*map(str, (*OWN, *DEPENDENCIES)), env.get("PYTHONPATH", "")]
    )
    subprocess.run([sys.executable, "-B", *args], env=env, check=True)


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("test", "replay", "grade"))
    for key in ("water", "archive", "backfill", "observations", "model", "out"):
        parser.add_argument("--" + key, type=Path)
    p = parser.parse_args()
    if p.action == "test":
        checks = sorted(path for folder in OWN for path in folder.glob("check_*.py"))
        run("-m", "pytest", "-p", "no:cacheprovider", "-q", *checks)
        return
    if None in (p.water, p.archive, p.model):
        parser.error("Missing --water, --archive or --model")
    if p.action == "replay":
        p.model.mkdir(parents=True, exist_ok=False)
        for day in ("10-18", "11-02", "11-19"):
            for script in (
                HERE / "memory.py",
                HERE / "refine.py",
                FLOCS / "collide.py",
            ):
                run(script, p.water, p.model, day)
            for script in (BEN / "propagate.py", BEN / "weighted.py"):
                run(script, p.water, p.archive, p.model, day)
        return
    if None in (p.observations, p.backfill, p.out):
        parser.error("Missing --observations, --backfill or --out")
    p.out.mkdir(parents=True, exist_ok=False)

    def assess(script, name, *args):
        actual = p.out / (script.stem + ".json")
        run(script, *args, actual)
        expected = script.parent / name
        if digest(actual) != digest(expected):
            raise ValueError(
                f"Review reproduction mismatch for {expected.name} via {script.name}"
            )
        print("Exact match", script.name, flush=True)

    for script, name in (
        (HERE / "grade.py", "results.json"),
        (HERE / "grade_refine.py", "refined.json"),
        (FLOCS / "compare.py", "results.json"),
        (SIGNAL / "anchor.py", "results.json"),
        (BEN / "inland.py", "inland.json"),
        (BEN / "mallard.py", "weights.json"),
    ):
        assess(script, name, p.model, p.observations)
    for script, name in (
        (BEN / "benicia.py", "results.json"),
        (BEN / "gaps.py", "gaps.json"),
        (BEN / "shadow.py", "shadow.json"),
    ):
        assess(script, name, p.water, p.archive, p.backfill)


if __name__ == "__main__":
    main()
