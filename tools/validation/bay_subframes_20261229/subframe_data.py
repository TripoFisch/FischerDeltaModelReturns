"""Strictly local readers for the earlier survey and forcing endpoints."""

import json
import os
from contextlib import chdir
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import numpy as np

ST = Path(os.environ["ST"])
CROSS = Path(os.environ["CROSS"])
CWORK = Path(os.environ["CWORK"])
assert ST.name == "subframes" and Path.cwd().name == "bay_subframes_20261229"


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def lock(name):
    f = Path(name + ".sha256")
    for line in f.read_text().splitlines():
        h, p = line.split("  ", 1)
        assert Path(p).name == p and digest(p) == h
    return digest(f)


def save(name, report):
    with Path(name + ".json").open("x") as f:
        f.write(
            json.dumps({"identity": lock(name), **report}, indent=1, allow_nan=False)
            + "\n"
        )


def read(name):
    report = json.loads(Path(name + ".json").read_bytes())
    assert report["identity"] == lock(name)
    return report


with chdir(CROSS), patch.dict(os.environ, {"ST": str(CWORK)}):
    source = json.loads(Path("sources.json").read_bytes())["evidence"]
    assert all(digest(p) == h for p, h in source.items())
    import crossing_input as old

    assert Path(old.__file__).parent == CROSS
    old.read("volume")
SCENARIOS = ("original", "sleeve", "full")
N = 31
STEPS = (2, 4, 8, 16)
WINDOW = np.arange(97, 594)
SECONDS = 900
TIME = SECONDS * np.arange(len(WINDOW), dtype=float)
waves = old.wave_fields


def case(name):
    assert name in SCENARIOS
    with chdir(CROSS):
        z, origin, c = old.case(name)
    assert z.q.shape == (603, N) and np.array_equal(z.t[WINDOW] - z.t[WINDOW[0]], TIME)
    return z, origin, c


def write_private(name, samples):
    p = ST / "lab" / (name + ".npz")
    with p.open("xb") as f:
        np.savez_compressed(f, **samples)
    return {"name": p.name, "bytes": p.stat().st_size, "sha256": digest(p)}


def weights(step):
    all_rows = np.arange(len(WINDOW))
    base = all_rows[::step]
    targets = all_rows[all_rows % step != 0]
    assert base[-1] == all_rows[-1]
    fraction = (targets % step) / step
    return base, targets, fraction


def mix(data, step):
    _, target, w = weights(step)
    w = w.reshape(-1, *([1] * (data.ndim - 1)))
    a = target // step
    return (1.0 - w) * data[a] + w * data[a + 1]
