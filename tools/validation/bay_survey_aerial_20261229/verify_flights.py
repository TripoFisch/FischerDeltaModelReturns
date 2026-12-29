"""Check the separate image and acquisition-date archive against locked digests.

verify_aerial.py verifies the public inventory, original survey archive and
software. This extra check also hashes all 90 files of NAIP inputs.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

from verify_aerial import HERE, digest
from verify_aerial import main as verify


def imagery():
    extra = json.loads((HERE / "chosen.json").read_bytes())["imagery"]
    dates = json.loads((HERE / "flight.json").read_bytes())["files"]
    assert all(re.fullmatch(r"naip-[a-z0-9-]+-1\.(?:bin|receipt)", n) for n in extra)
    assert all(re.fullmatch(r"flight-[a-z]+\.(?:bin|receipt)", n) for n in dates)
    assert len(extra) == 72 and len(dates) == 18
    values = extra | dates
    for name, h in json.loads((HERE / "flight-plan.json").read_bytes())[
        "initial"
    ].items():
        assert h == values[name]
    return values


def check(mode):
    verify(mode)
    expected = imagery()
    if mode in ("all", "input"):
        folder = Path(os.environ["SCR"])
        for n, h in expected.items():
            path = folder / n
            assert path.is_file() and not path.is_symlink() and digest(path) == h, n
        print("verified", len(expected), "separately held imagery files")


if __name__ == "__main__":
    check(sys.argv[1])
