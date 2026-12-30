"""Combine one predefined water response and the prior independently tested bearing."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import wet216
from fdmr_plugins.dsm2 import operated_quality as oq
from jointwater import inputs, transfer

CASE = "deep_end_100"


def run(w, previous, folder, day):
    data = inputs(previous, day)
    original = oq.carry
    route = json.loads((folder / (day + "-geometry.json")).read_bytes())["wave100"]

    def carry(field, g, h, *args, **kwargs):
        assert field == "ssc"
        new, info = transfer(g, h, data, "wave100")
        assert info == route
        return original(field, g, new, *args, **kwargs)

    out = folder / "together"
    out.mkdir(exist_ok=True)
    with patch.object(wet216, "CASES", (CASE,)), patch.object(oq, "carry", carry):
        wet216.simulate(w, out, day)
    log = json.loads((out / CASE / (day + "-routes.json")).read_bytes())
    assert log["case"] == CASE
    assert log["pool_updates"] == log["substeps"]
    assert abs(sum(log["delta_kg_by_port"])) < 1.0e-7
    print(day, log["substeps"])


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), sys.argv[4])
