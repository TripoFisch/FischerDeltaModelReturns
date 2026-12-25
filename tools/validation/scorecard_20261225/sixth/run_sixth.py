"""Offline replay of the sixth round, including alternatives that failed."""

import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
GROUPS = {
    "benicia": ["rebound.py " + m + " flood" for m in ("bed", "width")]
    + ["rebound.py energy flood autumn spring summer winter oct24 feb25"]
    + ["fresh.py bay " + m for m in ("base", "column", "energy")],
    "rotterdam": [
        "wedge.py " + m + " aug25 extra sep24 jan25 oct autumn late pia jan24"
        for m in ("layered", "mapped", "limited", "taper", "area", "kinetic_bed")
    ],
    "alternatives": [
        "wedge.py " + m + " aug25 jan25 late" for m in ("column", "protected")
    ]
    + ["wedge.py " + m + " aug25 sep24 jan25" for m in ("midpoints", "bed_profile")]
    + ["wedge.py kinetic aug25 extra sep24"],
    "sandy": ["forcing.py " + k for k in ("dec", "jan", "sandy", "sandy 5")],
    "traces": ["traces.py bay column energy", "traces.py nl local limited"],
}


def run(job):
    env = os.environ.copy()
    p = HERE.parent
    extra = [
        p,
        p / "second",
        p / "third",
        p / "fourth",
        p / "fifth",
        HERE,
        p.parents[2] / "python",
    ]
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
    if sys.argv[1:2] == ["preferred"]:
        if len(sys.argv) != 4:
            raise SystemExit(
                "Usage: python run_sixth.py preferred {rotterdam|benicia} PERIOD"
            )
        run("preferred.py " + sys.argv[2] + " " + sys.argv[3])
        raise SystemExit(0)
    if sys.argv[1:] == ["test"]:
        run("-m unittest tests_sixth")
        raise SystemExit(0)
    check()
    groups = sys.argv[1:] or GROUPS
    with ThreadPoolExecutor(int(os.environ.get("FDMR_JOBS", "1"))) as pool:
        list(pool.map(run, [job for g in groups for job in GROUPS[g]]))
    if "sandy" in groups:
        run("waves.py sandy dec jan")
        run("sensitivity.py")
        run("traces.py wave")
    if not sys.argv[1:]:
        run("decide.py --save")
