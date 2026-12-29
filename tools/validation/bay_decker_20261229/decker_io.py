"""Shared paths for the frozen Decker replays. Write only to this study and its scratch."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np

HOME = Path(__file__).resolve().parent
ROOT = Path(os.environ["RESEARCH"])
SCRATCH = ROOT / "build/decker"
NATIVE = ROOT / "build/grouped/fdmr_plugins"
HY = Path(os.environ["HY"])
OLD = Path(os.environ["OLD"])
TR = Path(os.environ["TR"])
FR = Path(os.environ["FR"])
DATES = ("aug19", "sep03", "oct03", "oct18", "nov02", "nov19")
EMM = "Sacramento R at Emmaton"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def save(name, values):
    path = HOME / name
    path.write_text(
        json.dumps(values, indent=1, allow_nan=False, default=lambda a: a.item()) + "\n"
    )
    assert path.stat().st_size < 7000000


def read(path):
    return json.loads(path.read_bytes())


def solve_start(c):
    from local_trials import start

    assert c in DATES
    os.chdir(ROOT / "hypothesis" / c)
    return start(c)


def record(c, tag, t, y, **other):
    assert c in DATES and np.isfinite(y).all()
    np.savez_compressed(SCRATCH / f"{c}-{tag}.npz", t=t, y=y, **other)
