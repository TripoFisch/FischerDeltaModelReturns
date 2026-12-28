"""Offline audit. Prior benchmark generators write only into disposable copies."""

import contextlib
import csv
import io
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path

import feather
import mallard
import phase
import sutter

HERE = Path(__file__).resolve().parent
S = mallard.S
sys.path.insert(0, str(S))
import water_scores


def compare(expected, actual):
    if isinstance(expected, dict):
        assert expected.keys() == actual.keys()
        for k, v in expected.items():
            compare(v, actual[k])
    elif isinstance(expected, list):
        for a, b in zip(expected, actual, strict=True):
            compare(a, b)
    elif isinstance(expected, float):
        assert math.isclose(expected, actual, rel_tol=1e-9, abs_tol=1e-8), (
            expected,
            actual,
        )
    else:
        assert expected == actual, (expected, actual)


def replay_water():
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp) / S.name
        for src in [S, S.parent / "thirtieth"]:
            dest = folder.parent / src.name
            dest.mkdir()
            shutil.copyfile(src / "water-trials.zip", dest / "water-trials.zip")
        old = water_scores.ROOT
        try:
            water_scores.ROOT = folder
            with contextlib.redirect_stdout(io.StringIO()):
                water_scores.replay()
        finally:
            water_scores.ROOT = old
        for key in ["water-scores.csv", "sutter-hold.csv"]:
            a, b = [
                list(csv.reader((path / key).read_text().splitlines()))
                for path in [S, folder]
            ]
            for one, two in zip(a, b, strict=True):
                for i, j in zip(one, two, strict=True):
                    if i != j:
                        compare(float(i), float(j))
            print(key, len(a) - 1, "reference rows matched")


if __name__ == "__main__":
    replay_water()
    tests = {
        "feather": feather.evaluate(Path(sys.argv[1]) if len(sys.argv) > 1 else None),
        "mallard": mallard.evaluate(),
        "phase": phase.evaluate(),
        "sutter": sutter.evaluate(),
        "sacramento": sutter.evaluate(main=True),
    }
    for name, data in tests.items():
        compare(
            json.loads((HERE / (name + ".json")).read_bytes()),
            json.loads(json.dumps(data, allow_nan=False)),
        )
        print(name, "matched")
