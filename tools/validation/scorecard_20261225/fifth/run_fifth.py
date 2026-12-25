"""Offline replay of the fifth round, including alternatives that failed."""

import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
GROUPS = {
    "rotterdam": ["rhine.py local", "rhine.py pools", "rhine.py prior jan25"]
    + [
        "rhine.py " + m + " jan25 pia oct"
        for m in ("bottom", "native", "spread", "fresh", "fans", "single")
    ],
    "benicia": ["flushing.py column", "flushing.py bed"]
    + ["flushing.py " + m + " flood summer" for m in ("power", "inventory", "surface")],
    "holdouts": [
        "external.py " + m + " jan24 aug25" for m in ("base", "dispersion", "local")
    ]
    + ["external.py " + m + " oct24 feb25" for m in ("base", "mixed", "column")],
    "sandy": [
        f"shelf.py {event} 8 {mode}"
        for event in ("sandy wave", "dec observed", "jan observed")
        for mode in ("wind", "fixed", "subtidal", "flood")
    ]
    + ["shelf.py sandy original 8 wind", "shelf.py sandy wave 5 wind"],
}


def run(job):
    env = os.environ.copy()
    p = HERE.parent
    extra = [p, p / "second", p / "third", p / "fourth", HERE, p.parents[2] / "python"]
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
                "Usage: python run_fifth.py preferred {rotterdam|benicia} PERIOD"
            )
        run("benchmark.py " + sys.argv[2] + " " + sys.argv[3])
        raise SystemExit(0)
    if sys.argv[1:] == ["daily"]:
        run("daily.py prior local mixed column")
        raise SystemExit(0)
    if sys.argv[1:] == ["test"]:
        run("-m unittest test_transport")
        raise SystemExit(0)
    check()
    run("profile_clocks.py")
    jobs = [job for group in (sys.argv[1:] or GROUPS) for job in GROUPS[group]]
    with ThreadPoolExecutor(int(os.environ.get("FDMR_JOBS", "1"))) as pool:
        list(pool.map(run, jobs))
    if not sys.argv[1:]:
        run("verify_fifth.py --save")
