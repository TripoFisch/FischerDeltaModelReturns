"""Drive real 553-channel sediment through copied water, with the original bed and warm start."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

from fdmr_plugins.dsm2 import operated_quality as oq
from jointwater import MODES, inputs, transfer
from paths import run


def replay(w, previous, work, day, mode):
    if mode not in MODES:
        raise ValueError("Unknown case")
    archive = inputs(previous, day)
    route = json.loads((work / (day + "-geometry.json")).read_bytes())[mode]
    out = work / mode
    out.mkdir(exist_ok=True)
    original = oq.carry
    seen = []

    def coupled(field, g, water, *args, **kwargs):
        if field != "ssc" or seen:
            raise ValueError("Unexpected field")
        new, log = transfer(g, water, archive, mode)
        assert route == log
        result = original(field, g, new, *args, **kwargs)
        seen.append(log)
        return result

    with patch.object(oq, "carry", coupled):
        print(day, mode, flush=True)
        run(w, out, day, [7], unaltered=False)
    assert len(seen) == 1
    (out / (day + "-routes.json")).write_text(
        json.dumps(seen[0], indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    for name in sys.argv[5:] or MODES:
        replay(*map(Path, sys.argv[1:4]), sys.argv[4], name)
