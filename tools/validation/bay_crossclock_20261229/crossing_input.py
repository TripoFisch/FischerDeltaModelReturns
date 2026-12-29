"""Replay the original six mapped trial openings on the moving survey grids."""

import json
import os
from contextlib import chdir
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import numpy as np

ST = Path(os.environ["ST"])
BASE = Path(os.environ["IMPEDANCE"])
IMPWORK = Path(os.environ["IMPWORK"])
assert ST.name == "crossclock" and Path.cwd().name == "bay_crossclock_20261229"


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def lock(name):
    f = Path(name + ".sha256")
    for line in f.read_text().splitlines():
        h, p = line.split("  ", 1)
        assert Path(p).name == p and digest(p) == h
    return digest(f)


def save(name, data):
    with Path(name + ".json").open("x") as f:
        f.write(
            json.dumps({"identity": lock(name), **data}, indent=1, allow_nan=False)
            + "\n"
        )


def read(name):
    q = json.loads(Path(name + ".json").read_bytes())
    assert q["identity"] == lock(name)
    return q


with chdir(BASE), patch.dict(os.environ, {"ST": str(IMPWORK)}):
    source = json.loads(Path("sources.json").read_bytes())["evidence"]
    assert all(digest(f) == h for f, h in source.items())
    import inner_control
    import launch
    import turn_control
    import velocities
    import wave_fields

    for mod in (wave_fields, turn_control, inner_control, velocities, launch):
        assert Path(mod.__file__).parent == BASE
    launch_record = wave_fields.read("launch")

SCENARIOS = ("trial", "original", "sleeve", "full")


def case(name):
    with chdir(BASE):
        if name == "trial":
            return wave_fields.load(wave_fields.read("wave")["trial"], "original")
        return wave_fields.load(wave_fields.read("reserve-" + name)["reference"], name)


def corrected(name):
    f = velocities.Field(*case(name))
    result, _, _ = turn_control.solve(f, ["joint"])
    f.correction = result["joint"]
    return f


def mask(q):
    return abs(q) > 1.0e-6


def residual(value, target):
    e = abs(value - target)
    return {
        "checks": int(e.size),
        "max_m3s": float(e.max(initial=0.0)),
        "strict": int((e > (0.0001 + 0.00001 * abs(target))).sum()),
        "release": int((e > (0.01 + 0.000002 * abs(target))).sum()),
        "sign": int(((value * target <= 0) & mask(target)).sum()),
        "rss": float(np.sum(e * e)),
    }


def mixture(x, s):
    return (1.0 - s) * x[:-1] + s * x[1:]
