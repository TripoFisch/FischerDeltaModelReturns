import copy
import json
import os
from pathlib import Path

from fdmr_plugins.dsm2 import network

import cache_hypothesis as cache
import resistance_hypothesis as bed


def survey(pkg):
    net, h = network.read(pkg / "run/output/hist_fc_mss.h5", 100, 4)
    receipt = {}
    for arm in ("path", "bend", "constriction", "direct", "connected", "travel"):
        trial = copy.deepcopy(net)
        try:
            if arm in ("path", "bend", "constriction"):
                d = bed.apply(trial, h, arm)
                print(arm, str(d)[:240])
            else:
                d = cache.apply(
                    trial, h, arm, Path(os.environ["RESEARCH"]), screen=True
                )
                print(
                    arm,
                    {
                        k: v
                        for k, v in d.items()
                        if k
                        in (
                            "stage_m",
                            "depth_scale",
                            "openings",
                            "natural_m3",
                            "target_m3",
                            "connected_cells",
                            "prism_m3",
                            "initial_prism_m3",
                            "valid_cells",
                        )
                    },
                )
            receipt[arm] = d
        except (ValueError, AssertionError, OSError):
            import traceback

            traceback.print_exc()
    assert len(receipt) == 6
    Path(__file__).with_name("survey.json").write_text(
        json.dumps(receipt, indent=1, allow_nan=False, default=lambda x: x.item())
        + "\n"
    )


if __name__ == "__main__":
    import sys

    survey(Path(sys.argv[1]))
