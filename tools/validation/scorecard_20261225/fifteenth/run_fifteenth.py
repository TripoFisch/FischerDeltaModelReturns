"""Reproduce the archived experiments or run a preferred historical method."""

import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
os.environ.setdefault("FDMR_RESULTS", str(HERE / "evidence"))
sys.path[1:1] = [
    str(PARENT / x)
    for x in (
        "fourteenth",
        "thirteenth",
        "twelfth",
        "eleventh",
        "tenth",
        "ninth",
        "eighth",
        "seventh",
    )
]
from gates import OUT

from period15 import NEW, OLD


def execute(args):
    env = os.environ.copy()
    paths = (
        [HERE]
        + [
            PARENT / d
            for d in (
                "fourteenth",
                "thirteenth",
                "twelfth",
                "eleventh",
                "tenth",
                "ninth",
                "eighth",
                "seventh",
                "sixth",
                "fifth",
                "fourth",
                "third",
                "second",
            )
        ]
        + [PARENT, PARENT.parents[2] / "python"]
    )
    env["PYTHONPATH"] = os.pathsep.join([*map(str, paths), env.get("PYTHONPATH", "")])
    env["FDMR_RESULTS"] = str(OUT)
    env["OPENBLAS_NUM_THREADS"] = "1"
    subprocess.run([sys.executable, "-X", "utf8", *args], cwd=HERE, env=env, check=True)


def verify_inputs():
    data = Path(os.environ["FDMR_EVIDENCE_ROOT"])
    for fn, digest in json.loads((HERE / "inputs.json").read_bytes())[
        "additional"
    ].items():
        p = data / Path(fn).relative_to("checks-data")
        if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(fn)


def main(args):
    manifest = json.loads((HERE / "experiments.json").read_bytes())
    scripts = {"nl": "returning.py", "bay": "openings.py"}
    if args == ["test"]:
        subprocess.run(
            [
                "node",
                "--test",
                "../eleventh/test_waves.mjs",
                "../twelfth/test_waves.mjs",
                "../thirteenth/test_shore.mjs",
                "../fourteenth/test_nested.mjs",
                "test_gate.mjs",
            ],
            cwd=HERE,
            check=True,
        )
        execute(["-m", "unittest", "tests_fifteenth"])
        return
    if args and args[0] == "preferred":
        _, region, p = args
        group = {"rotterdam": "nl", "benicia": "bay"}[region]
        decisions = json.loads((HERE / "evidence/decisions.json").read_bytes())
        method = decisions["preferred"][region]
        if p not in OLD[group] + [
            w for w in NEW[group] if w in decisions[region]["rows"]
        ]:
            raise ValueError("Period outside the validated benchmark")
        execute([scripts[group], method, p, "trace"])
        return
    verify_inputs()
    if not args or "sandy" in args:
        execute(["../tenth/stations.py"])
    tasks = {
        "sandy": [
            ["../fourteenth/parent.py", event, str(scale)]
            for _, event, scale in manifest["sandy"]
        ]
    }
    for group, script in scripts.items():
        config = manifest[group]
        tasks[group] = [
            [script, method, p]
            + (["trace"] if p in config["traces"].get(method, []) else [])
            for method, windows in config["runs"].items()
            for p in windows
        ]
    tasks["bay"].extend(manifest["transects"])
    tasks["nl"].extend(manifest["paths"])
    with ThreadPoolExecutor(max_workers=int(os.environ.get("FDMR_JOBS", "1"))) as pool:
        list(pool.map(execute, [task for k in args or tasks for task in tasks[k]]))
        if not args or "sandy" in args:
            list(
                pool.map(
                    execute,
                    [
                        ["cross.py", event, str(scale)]
                        for _, event, scale in manifest["sandy"]
                    ],
                )
            )
            list(
                pool.map(
                    execute,
                    [
                        [
                            "../fourteenth/breaking.py"
                            if mode == "shore"
                            else "nest15.py",
                            event,
                            str(scale),
                            str(size),
                            mode,
                        ]
                        for event, scale, size, mode in manifest["shore"]
                    ],
                )
            )
            execute(["compare15.py"])
    if not args or "nl" in args:
        execute(["screen15.py"])
    if not args:
        execute(["verify15.py", "--save"])


if __name__ == "__main__":
    main(sys.argv[1:])
