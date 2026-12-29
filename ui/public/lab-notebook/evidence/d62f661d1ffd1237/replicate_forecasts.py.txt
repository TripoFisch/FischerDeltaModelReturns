"""Offline verification of the forecast and flume handoff in two new folders.

Run prepare first, then launch flow and flume as separate processes. Check
uses only outputs created within the new working directories. Keep the
original directory unchanged until all required checks have passed.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

BAY = Path(__file__).resolve().parent
SCR = Path(os.environ["SCR"])
WORK = Path(os.environ["RESEARCH"]) / "build" / "fresh-forecast"
CASES = "aug19 sep03 oct03 oct18 nov02 nov19".split()


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def prepare():
    WORK.mkdir()
    for key in ("flow", "flume"):
        root = WORK / key
        root.mkdir()
        cache = root / "cache"
        cache.mkdir()
        for p in BAY.glob("*.py"):
            shutil.copyfile(p, root / p.name)
        if key == "flume":
            shutil.copyfile(BAY / "momentum.cpp", root / "momentum.cpp")
            shutil.copyfile(SCR / "tidalflume.pdf", cache / "tidalflume.pdf")
            for grid in (500, 250, 125):
                ref = f"momentum-{grid}-8-6-1.csv"
                shutil.copyfile(BAY / ref, root / ref)
                for i in range(1, 36):
                    k = f"rigter-{i}-sw{grid}.npz"
                    shutil.copyfile(SCR / k, cache / k)
        else:
            for c in CASES:
                name = f"{c}-original-water.npz"
                shutil.copyfile(SCR / name, cache / name)
            for p in list(BAY.glob("discharge-archive-*.json")) + [
                BAY / "flow-earlier-2019.json",
                BAY / "flow-earlier-2021.json",
            ]:
                shutil.copyfile(p, root / p.name)
            out = cache / "discharge"
            out.mkdir()
            for p in (SCR / "discharge").glob("*.json"):
                assert "2025" not in p.name
                shutil.copyfile(p, out / p.name)
        (WORK / (key + "-before.json")).write_text(
            json.dumps(sorted(p.name for p in root.iterdir()))
        )
        print(key, len(list(cache.rglob("*"))), flush=True)


def run(key):
    assert key in ("flow", "flume")
    root = WORK / key
    env = dict(os.environ, SCR=str(root / "cache"), BAY=str(root))
    env["PYTHONPATH"] = str(root) + os.pathsep + env["PYTHONPATH"]

    def call(*a):
        print(*a, flush=True)
        subprocess.run(a, cwd=root, env=env, check=True)

    def py(script, *a):
        call(sys.executable, "-B", script + ".py", *a)

    if key == "flow":
        py("clock_inputs", "checks")
        for y in ["2019", "2021"]:
            py("clock_inputs", "lock", y)
            py("river_mode", y)
        for y in ["2019", "2021"]:
            py("clock_score", y)
            py("river_score", y)
        py("flow_compare")
        years = "2022 2023 2024 2026 2016 2020".split()
        py("mouth_seal", *years)
        py("mouth_score", *years)
        py("mouth_rollup")
        py("current", *CASES)
        for task in (
            "stress_flow",
            "rotation",
            "rotation_score",
            "response_fit",
            "response_score",
            "other_gauges",
            "other_stats",
            "pulse_fit",
            "pulse_measure",
        ):
            py(task)
    else:
        call(
            "g++",
            "-O3",
            "-std=c++17",
            "-Wall",
            "-Wextra",
            "-pedantic",
            "-shared",
            "-fPIC",
            "momentum.cpp",
            "-o",
            "cache/momentum.so",
        )
        py("departure_build")
        py("departure", "check")
        py("surface_build")
        for grid, half, methods in [
            ("500", "0", "6 10 11 12 13"),
            ("250", "0", "6 10 11 12"),
            ("250", "1", "6 10"),
            ("125", "0", "6 10"),
        ]:
            py("departure", grid, half, "5", *methods.split())
        for grid in ["500", "250"]:
            py("surface_trials", grid, "5")
        py("departure_stats")
    check(key)


def check(key):
    assert key in ("flow", "flume")
    root = WORK / key
    before = set(json.loads((WORK / (key + "-before.json")).read_text()))
    present = {p.name for p in root.iterdir() if p.is_file()} - before
    patterns = (
        ("departure-*.json", "departure-*.csv", "surface-*.json", "surface-*.csv")
        if key == "flume"
        else (
            "rotation-*.csv",
            "rotation-lock.json",
            "response-*.csv",
            "response-lock.json",
            "others-*.json",
            "others-*.csv",
            "pulse-seal.json",
            "pulse-error-*.csv",
            "pulse-*.csv",
            "mouth-*.json",
            "mouth-*.csv",
            "river-mode-*.csv",
            "river-mode-*.json",
            "flow-score-*.csv",
            "flow-range-*.csv",
            "flow-starts-*.json",
            "flow-bounds-*.csv",
            "flow-earlier-synthetic.json",
            "current-stress-*.csv",
            "*-current-check.json",
        )
    )
    expected = {p.name for pattern in patterns for p in BAY.glob(pattern)}
    items = {}
    for name in sorted(present | expected):
        a = sha(BAY / name) if (BAY / name).is_file() else None
        b = sha(root / name) if name in present else None
        items[name] = dict(original=a, replay=b)
    mismatch = [k for k, v in items.items() if v["original"] != v["replay"]]
    print(key, len(items), mismatch, flush=True)
    (BAY / ("replicated-" + key + ".json")).write_text(
        json.dumps(dict(items=items, mismatch=mismatch), indent=2) + "\n"
    )
    assert not mismatch and expected <= present


if __name__ == "__main__":
    if sys.argv[1] == "prepare":
        prepare()
    elif sys.argv[1] == "check":
        check(sys.argv[2])
    else:
        run(sys.argv[1])
