"""New-draw and combined statistics. Distinct seed groups share only the prescribed water."""

import json
import sys
from pathlib import Path

import analyse as report
import long
import numpy as np
from analyse import DAYS, analyse


def batch(root, out):
    arms = ("reference", "sample", "limited", "curve", "five")
    report.MODES = arms
    report.ROLLOVER = ()
    for day in DAYS:
        for arm in arms:
            name = day + "-" + arm
            paths = [root / "both", root / "more"]
            a, b = [json.loads((p / (name + ".json")).read_bytes()) for p in paths]
            assert a["start"] == b["start"] and a["quarter"] == b["quarter"]
            (root / "joint" / (name + ".json")).write_text(json.dumps(b))
            v = [np.load(p / (name + ".npy")) for p in paths]
            assert v[0].shape[1] == 6 and v[1].shape[1] == 12
            np.save(root / "joint" / (name + ".npy"), np.concatenate(v, axis=1))
        r = {}
        for folder in ("more", "joint"):
            report.SEEDS = (long.SEEDS if folder == "joint" else ()) + tuple(
                range(401, 413)
            )
            r[folder] = analyse(root / folder, day)
        (out / ("seeds-" + day + ".json")).write_text(
            json.dumps(r, indent=1, allow_nan=False) + "\n"
        )


if __name__ == "__main__":
    top = Path(sys.argv[1])
    (top / "joint").mkdir(exist_ok=True)
    batch(top, Path(sys.argv[2]))
