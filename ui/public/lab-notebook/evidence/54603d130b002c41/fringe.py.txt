"""Hold the wetted top width inventory fixed while slowing the added fringe.

A bound in the existing active-width equations. Depth is left in the same
reference system as the virtual sections. No new stage series.
"""

import sys, json
from pathlib import Path
from unittest.mock import patch
import numpy as np
import axial
from circuit import adapted
import strip_trial


def movement(case, arm):
    width, half = {
        "deepstrip": ("min", False),
        "halfstrip": ("min", True),
        "midstrip": ("median", False),
        "slowstrip": ("median", True),
    }[arm]
    source = json.loads((Path(__file__).parent / "corridor.json").read_text())[
        "positive"
    ]
    axial.WIDEN[arm] = source[width + "_share"]
    ratios = {}
    original = axial.widen

    def widen(net, h, key):
        n = len(net.channel_ids)
        j = net.channel_ids.index(281)

        def measure():
            return float(
                np.mean([np.interp(0, z, w) for z, w, _ in axial.sections(net, j)])
            )

        old = measure()
        proof = original(net, h, key)
        new = measure()
        assert (
            n == len(net.channel_ids)
            and 0 < old < new
            and np.isfinite([old, new]).all()
        )
        ratio = old / new
        ratios[n] = (1 + ratio) * 0.5 if half else ratio
        proof.update(z0_width_m=old, total_m=new, ratio=ratio, active=ratios[n])
        return proof

    def setwidth(net, factors):
        if ratios:
            assert len(ratios) == 1 and net.channel_ids.count(281) == 1
            factors[net.channel_ids.index(281)] = next(iter(ratios.values()))
            print("fringe", ratios, len(factors), flush=True)
            assert np.isfinite(factors).all()
            used.append(True)

    used = []
    before = 'os.environ["SHERMAN_ACTIVE_WIDTH"] ='
    launch = adapted(
        strip_trial.launch, before, "apply_fringe(net,factors)\n        " + before
    )
    with (
        patch.object(axial, "widen", widen),
        patch.object(axial, "launch", launch),
        patch.object(strip_trial, "apply_fringe", setwidth, create=True),
    ):
        axial.launch_wide(case, arm)
    assert used and len(ratios) == 1


if __name__ == "__main__":
    movement(*sys.argv[1:])
