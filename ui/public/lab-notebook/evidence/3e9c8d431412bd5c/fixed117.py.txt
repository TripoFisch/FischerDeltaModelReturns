"""Keep the seed of the 149-hour control and update inlet concentrations only."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import remap117
from predecessor import PREFIX, history
from refresh117 import rebuild
from sources117 import ROOT, digest


def run(w, previous, folder, archive, day):
    if day not in PREFIX:
        raise ValueError("Unverified date")
    pin = ROOT / "tools/validation/delta_heat_mud_20261230/results.json"
    if digest(archive) != json.loads(pin.read_bytes())["inputs"]["gauges_sha256"]:
        raise ValueError("Unverified observation archive")

    def update(src, t, cfg):
        return rebuild(src, t, cfg, archive)

    state, bed, details = history(w, day, "matched", refresh=update, freeze=True)
    original = json.loads((folder / "matched" / (day + ".json")).read_bytes())[
        "conditioning"
    ]
    assert details["first_mg_l"] == original["first_mg_l"]
    with patch.object(remap117, "MODES", ("fixed",)):
        remap117.replay(w, previous, folder, day, "fixed", state, bed, details)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:5]), sys.argv[5])
