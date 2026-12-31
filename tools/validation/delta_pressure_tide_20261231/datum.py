"""Test changes of vertical origin under the two extension conventions."""
from pathlib import Path

import numpy as np

from marine import save
from hindcast_data import HERE, sf
from fdmr_runner import delta


def shifted_trace(offset, floor):
    # A simple signed level with two tidal cycles in a test day. Elevations
    # are in metres. Referring both input series to a higher numeric level
    # and recovering the original reference must leave the motion unchanged.
    y = np.cos(np.arange(97)*2*np.pi/48) + offset
    option = {} if floor else {"floor": None}
    x, end = delta.extend([float(y[0])], y.tolist(), 0, len(y), delta.BLEND, **option)
    sf.require(end == len(y)-1, "test extent")
    return np.array(x) - offset


def test_datum():
    clipped = float(abs(shifted_trace(0, True) - shifted_trace(2, True)).max())
    signed = float(abs(shifted_trace(0, False) - shifted_trace(2, False)).max())
    sf.require(signed < 1e-12 and abs(clipped-1) < 1e-12, "extension changed")
    return dict(signed_m=signed, clipped_m=clipped)


def report():
    summary = test_datum()
    count = {}
    for run in sf.read(HERE / "predictions.json")["cases"].values():
        if "forecast" not in run:
            continue
        rows = count.setdefault(run["site"], dict(issues=0, steps=0, clipped=0))
        rows["issues"] += 1
        rows["steps"] += (run["end"]-run["issue"]) // 900
        rows["clipped"] += run["forecast"]["clipped"]
    return dict(synthetic=summary, source_counts=count)


if __name__ == "__main__":
    import sys
    save(Path(sys.argv[1]), report())
