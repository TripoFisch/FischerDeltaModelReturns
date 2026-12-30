"""Collate per-width controls without editing solver output."""

import json
import sys
from pathlib import Path


def collect(work, out):
    for key in ("survey", "joint"):
        d = {
            str(k): json.loads((work / f"{key}-{k}.json").read_bytes())
            for k in (40, 100, 200)
        }
        (out / (key + ".json")).write_text(
            json.dumps(d, indent=2, allow_nan=False) + "\n"
        )


if __name__ == "__main__":
    collect(*map(Path, sys.argv[1:3]))
