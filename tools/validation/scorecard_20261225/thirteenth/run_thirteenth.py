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
    for x in ("twelfth", "eleventh", "tenth", "ninth", "eighth", "seventh")
]
from gates import OUT

from period13 import NEW, OLD


def execute(args):
    env = os.environ.copy()
    paths = (
        [HERE]
        + [
            PARENT / d
            for d in (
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
    scripts = {"nl": "reopen.py", "bay": "reversal.py"}
    if args == ["test"]:
        subprocess.run(
            [
                "node",
                "--test",
                "../eleventh/test_waves.mjs",
                "../twelfth/test_waves.mjs",
                "test_shore.mjs",
            ],
            cwd=HERE,
            check=True,
        )
        execute(["-m", "unittest", "tests_thirteenth"])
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
            ["outer.py", event, str(scale)] for _, event, scale in manifest["sandy"]
        ]
    }
    for group, script in scripts.items():
        config = manifest[group]
        tasks[group] = [
            [script, method, p]
            + (["trace"] if p in config["traces"].get(method, []) else [])
            + (
                ["cut"]
                if group == "nl" and p in manifest["cuts"].get(method, [])
                else []
            )
            for method, windows in config["runs"].items()
            for p in windows
        ]
    tasks["bay"].extend(manifest["transects"])
    with ThreadPoolExecutor(max_workers=int(os.environ.get("FDMR_JOBS", "1"))) as pool:
        list(pool.map(execute, [task for k in args or tasks for task in tasks[k]]))
        if not args or "sandy" in args:
            list(
                pool.map(
                    execute,
                    [
                        ["shore.py", event, str(scale), str(size)]
                        for event, scale, size in manifest["shore"]
                    ],
                )
            )
            execute(["shore_scores.py"])
    if not args or "nl" in args:
        execute(["head_check.py"])
        execute(["regime.py"])
        for mode in ("current", "loop-mid-lower-gates", manifest["nl"]["selection"]):
            execute(["winter.py", mode, "trace"])
    if not args:
        execute(["verify13.py", "--save"])


if __name__ == "__main__":
    main(sys.argv[1:])
