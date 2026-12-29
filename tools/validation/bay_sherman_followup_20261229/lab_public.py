"""Recheck the two laboratory calculations with public inputs alone.

Run in a fresh copy of the study. The directory immediately above it
must contain the sibling Fischer study. No compiled solver is needed.
"""

import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OBS = HERE.parent / "bay_fischer_lab_20261229"


def main():
    assert Path.cwd() == HERE
    names = json.loads((HERE / "inputs.json").read_text())["public_inputs"]
    count = 0
    for name, digest in names.items():
        if "bay_fischer_lab_" in name:
            assert (
                hashlib.sha256(
                    (OBS / Path(name).name).read_bytes().replace(b"\r\n", b"\n")
                ).hexdigest()
                == digest
            )
            count += 1
    assert count == 5
    sys.path.insert(0, str(OBS))
    # This path is a name guard in source.py. No directory is created.
    os.environ["ST"] = str(HERE / "sherman")
    import source
    from moving import test
    from pulse import RAW, experiment

    source.DATA = OBS  # only geometry.json is also read inside moving.test
    probes = json.loads((OBS / "probes.json").read_text())["data"]
    geo = json.loads((OBS / "geometry.json").read_text())
    for name in ("pulse", "moving"):
        data = json.loads((HERE / (name + ".json")).read_text())
        dist = "cumulative_distance_s" if name == "pulse" else "distance_s"
        n = 0
        for k in RAW:
            for dt in (0.25, 0.125):
                if name == "pulse":
                    out = experiment(k, geo[str(k)], probes, dt)
                else:
                    out = test(k, 0, -1, dt, probes)
                for arm, row in out.items():
                    ref = data["series"][str(k)][arm]
                    change = ref[
                        "distance_change_s" if name == "pulse" else "grid_difference_s"
                    ]
                    expected = ref[dist] - (change if dt == 0.25 else 0)
                    assert np.isclose(row[dist], expected, atol=1e-8, rtol=1e-8)
                    assert (
                        row["passes"]
                        == ref[
                            "coarse_passes"
                            if name == "pulse" and dt == 0.25
                            else "coarse_pass"
                            if dt == 0.25
                            else "passes"
                        ]
                    )
                    n += 1
        print(name, n, "laboratory curve scores and control decisions reproduced")
    for label, (a, b) in (("first_middle", (0, 1)), ("middle_last", (1, -1))):
        out = test(3400, a, b, 0.125, probes)
        for arm, row in out.items():
            assert np.isclose(
                row["distance_s"],
                data["segments3400"][label][arm]["distance_s"],
                atol=1e-8,
                rtol=1e-8,
            )
    print("Series 3400 adjacent pairs reproduced")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions.")
    main()
