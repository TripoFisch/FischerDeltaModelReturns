"""Separate the effects of bed profile, mixing and initial inventory on Benicia."""

import sys
from unittest.mock import patch

from bay import Trial, run
from benicia import inputs
from support import save


def compare(period, case):
    b = inputs()
    original = b.fdmr_py.Layered

    def make(*args, **kwargs):
        if case == "advective":
            # Limit with no additional uniform longitudinal Fickian term.
            kwargs["dispersion"] = 0.0
        layer = original(*args, **kwargs)
        if case == "level":
            return layer
        if case == "slot":
            layer.set_slot_shear_entrainment(0.15, 16.0)
        return layer

    # Use rectangular bathymetry but keep the actual areas at the initial
    # water surface. C100's rectangle option imposes 84% of estimated area.
    def sections(self, cells, faces, beds, widths):
        raw = b.build_corridor_with_carquinez_trench(False)[0]
        cells[:] = raw

    with (
        patch.object(Trial, "sections", sections),
        patch.object(b.fdmr_py, "Layered", make),
    ):
        scores = run(period, "level", True)
    print(
        period,
        case,
        [round(scores[s]["area"]["all"]["rmse"]) for s in ("lo", "up")],
        flush=True,
    )
    save("salt_" + period + "_" + case, scores)


if __name__ == "__main__":
    for period in sys.argv[1:]:
        for case in ("level", "slot", "advective"):
            compare(period, case)
