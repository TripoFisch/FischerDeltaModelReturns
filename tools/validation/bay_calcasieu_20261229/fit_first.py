"""Lock gate scales on 2005 California before viewing the physical-model data."""

import os
from contextlib import chdir
from pathlib import Path
from unittest.mock import patch

import numpy as np

from lab_source import freeze, sha

CAL = Path(os.environ["BERMS"])
PRIVATE = Path(os.environ["SOUTH"])
assert Path.cwd().name == "bay_calcasieu_20261229"
assert CAL.name == "bay_berms_20261229" and PRIVATE.name == "berms"
with chdir(CAL), patch.dict(os.environ, {"ST": str(PRIVATE)}):
    import serial_gate as series
    from read_gate_plot import lock, read, write

flap = series.flap


def fit():
    identity = freeze()
    with chdir(CAL):
        prior = read("losses")
        assert prior["lock"] == lock("loss")
        assert prior["advance"]["series"]["over_combined"]
        assert read("pipe")["lock"] == lock("discharge")
        x, y, _, _ = flap.data()
        files = {
            k: sha(Path(k))
            for k in (
                "markers.json",
                "pipe.json",
                "losses.json",
                "flap.py",
                "read_gate_plot.py",
                "serial_gate.py",
            )
        }
    assert len(x) == 27
    unit = flap.compiled(x, 0, 1.0)
    _, scale, params = flap.choose(unit[:, None], y, "calibrated")
    result = {"fixed": {"coefficient": flap.C}, "calibrated": params}
    for key, c in series.shapes(x, 0).items():
        loss = c - y[:, None, None]
        cost = np.einsum("ijk,ijk->jk", loss, loss)
        ij = np.unravel_index(cost.argmin(), cost.shape)
        assert all(0 < i < len(series.SCALES) - 1 for i in ij)
        result[key] = {
            "scales_ft": [float(series.SCALES[i]) for i in ij],
            "near_ties": int(np.isclose(cost, cost.min(), rtol=1.0e-10).sum()),
        }
    assert 0.0 < scale < 1.0
    out = {
        "source_diameter_ft": 4.0,
        "area_ft2": flap.AREA,
        "n": len(y),
        "curves": result,
        "identity": identity,
        "files": files,
        "g_ft_s2": flap.G,
    }
    print(out["curves"])
    write("learned", out)


if __name__ == "__main__":
    fit()
