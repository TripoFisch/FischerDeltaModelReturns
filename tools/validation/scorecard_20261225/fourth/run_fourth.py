"""Offline replay of the fourth round, including alternatives that failed."""

import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATES = ("flood", "autumn", "winter", "summer", "spring")
PRIMARY = ("control", "junction", "dispersion")
GROUPS = {
    "sandy": ["surge.py", "shore.py"],
    "bay": [
        "bay_data.py " + " ".join(m + "/" + p for p in DATES)
        for m in (
            "base",
            "profile",
            "remap",
            "mixed",
            "overturn",
            "channel",
            "critical",
            "strain",
            "consistent",
            "bed",
        )
    ],
    "nested": [
        "carquinez.py " + m for m in ("nested", "braked", "remap", "mixed", "shear")
    ],
    "rotterdam": ["rotterdam.py " + m for m in PRIMARY]
    + ["holdout.py " + m for m in PRIMARY],
    "sensitivity": [
        "rotterdam.py " + m
        for m in (
            "linked",
            "area",
            "quiet",
            "branch",
            "fresh",
            "column",
            "balance",
            "inlets",
            "turbulent",
        )
    ],
}


def run(job):
    env = os.environ.copy()
    p = HERE.parent
    extra = [p, p / "second", p / "third", HERE, p.parents[2] / "python"]
    env["PYTHONPATH"] = os.pathsep.join([*map(str, extra), env.get("PYTHONPATH", "")])
    env.setdefault("FDMR_RESULTS", str(HERE / "evidence"))
    print(job, flush=True)
    subprocess.run(
        [sys.executable, "-X", "utf8", *job.split()], cwd=HERE, env=env, check=True
    )


def check():
    base = Path(os.environ["FDMR_EVIDENCE_ROOT"])
    for path, digest in json.loads((HERE / "inputs.json").read_bytes())[
        "additional"
    ].items():
        file = base / Path(path).relative_to("checks-data")
        if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(path)


if __name__ == "__main__":
    check()
    jobs = [job for group in (sys.argv[1:] or GROUPS) for job in GROUPS[group]]
    with ThreadPoolExecutor(int(os.environ.get("FDMR_JOBS", "1"))) as pool:
        list(pool.map(run, jobs))
    if not sys.argv[1:]:
        run("verify.py --save")
