"""Replay the saved scenarios using the same observation archives and native solver."""

import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from gates import PERIODS
from verdict import BAY, BAY_SCREEN, DUTCH, NL, NY, SCREEN, SELECTED

HERE = Path(__file__).resolve().parent
GROUPS = {
    "inlet": ["inlet.py mask"]
    + ["inlet.py sandy " + m for m in NY]
    + ["inlet.py sandy " + m + " 5" for m in ("river", "banks")]
    + [
        "inlet.py " + event + " " + m
        for m in ("river", "banks", "hook")
        for event in ("dec", "jan")
    ],
    "rotterdam": [
        "front.py " + m + " " + " ".join(PERIODS["nl"]) for m in ("local", *NL)
    ],
    "screens": ["front.py " + m + " aug25 extra sep24" for m in SCREEN]
    + ["flush.py " + m + " flood" for m in ("energy", *BAY_SCREEN)],
    "benicia": ["flush.py " + m + " " + " ".join(PERIODS["bay"]) for m in BAY],
    "reserved": ["unseen.py bay " + m for m in ("base", "energy", SELECTED)]
    + (["unseen.py nl " + m for m in ("base", "local", DUTCH)] if DUTCH else []),
}


def run(task):
    env = os.environ.copy()
    p = HERE.parent
    paths = (
        [p]
        + [p / d for d in ("second", "third", "fourth", "fifth", "sixth")]
        + [HERE, p.parents[2] / "python"]
    )
    env["PYTHONPATH"] = os.pathsep.join([*map(str, paths), env.get("PYTHONPATH", "")])
    env.setdefault("FDMR_RESULTS", str(HERE / "evidence"))
    # Do not use a shell or interpolate the names into code.
    print(task, flush=True)
    subprocess.run(
        [sys.executable, "-X", "utf8", *task.split()], env=env, cwd=HERE, check=True
    )


def check():
    base = Path(os.environ["FDMR_EVIDENCE_ROOT"])
    for name, sha in json.loads((HERE / "inputs.json").read_bytes())[
        "additional"
    ].items():
        file = base / Path(name).relative_to("checks-data")
        if hashlib.sha256(file.read_bytes()).hexdigest() != sha:
            raise ValueError(name)


if __name__ == "__main__":
    if sys.argv[1:] == ["test"]:
        run("-m unittest tests_seventh")
    elif sys.argv[1:2] == ["preferred"]:
        if (
            len(sys.argv) != 4
            or sys.argv[2] not in ("rotterdam", "benicia")
            or not sys.argv[3].isalnum()
        ):
            raise SystemExit(
                "Usage: python run_seventh.py preferred {rotterdam|benicia} PERIOD"
            )
        run("approved.py " + " ".join(sys.argv[2:]))
    else:
        check()
        with ThreadPoolExecutor(int(os.environ.get("FDMR_JOBS", "1"))) as pool:
            list(
                pool.map(
                    run,
                    [
                        task
                        for group in sys.argv[1:] or GROUPS
                        for task in GROUPS[group]
                    ],
                )
            )
        if not sys.argv[1:]:
            for method in ("base", "energy", SELECTED):
                run("compare_traces.py bay " + method)
            for method in ("local", DUTCH):
                run("compare_traces.py nl " + method)
            run("verdict.py --save")
