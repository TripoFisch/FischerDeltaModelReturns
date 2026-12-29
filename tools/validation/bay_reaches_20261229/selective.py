"""Release limiter off the named reaches. Test the endpoint alternative separately."""

import sys, os
from pathlib import Path
from unittest.mock import patch
import branch_front as core
from sherman import HERE, save
import json

SETS = {
    "selectzero": ("baseline", core.BRANCHES),
    "outlets": ("flat", (283, 299)),
    "lee": ("flat", (284, 300)),
    "thorough": ("flat", (51,)),
    "outorder": ("ordered", (283, 299)),
    "leeorder": ("ordered", (284, 300)),
    "endonly": ("edge", core.BRANCHES),
}


def evaluate(c, key):
    kind, ids = SETS[key]
    policy = core.Policy

    def make(tr, channels, _):
        return policy(tr, channels, kind)

    # The core label is written once through alternate names to avoid
    # overwriting an earlier full-region alternative.
    class Output:
        def __truediv__(self, name):
            assert name == c + "-flat.npz"
            return core_path / (c + "-" + key + ".npz")

    def note(name, d):
        assert name == c + "-flat-checks.json"
        if kind == "baseline":
            assert d["peak_change"] == 0
        save(c + "-" + key + "-checks.json", dict(**d, selected=list(ids), method=kind))

    core_path = core.SCR
    with (
        patch.object(core, "Policy", make),
        patch.object(core, "BRANCHES", ids),
        patch.object(core, "SCR", Output()),
        patch.object(core, "save", note),
    ):
        core.run(c, "flat")


if __name__ == "__main__":
    case = sys.argv[1]
    os.chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / case)
    for arm in sys.argv[2:]:
        evaluate(case, arm)
        print(case, arm, "complete", flush=True)
