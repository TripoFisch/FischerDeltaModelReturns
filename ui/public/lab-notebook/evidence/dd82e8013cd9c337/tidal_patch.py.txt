"""One bounded, deliberately coarse west parcel on the original hydraulic clock."""

import sys
import numpy as np
from pyproj import Transformer
from fdmr_plugins import flooded
from sherman import SCR
from addmarsh import trial


def creator(c, arm):
    assert arm in ("westland", "tidaltop")
    with np.load(SCR / "parcel-20q50.npz") as p:
        z = p["bed"]
        nx, ny = z.shape[1], z.shape[0]
        dx = float(p["dx"])
        origin = Transformer.from_crs(32610, 4326, always_xy=True).transform(
            float(p["x"]), float(p["y"])
        )
        k, side = int(p["port"]), int(p["side"])
    assert side == 3 and z.flat[k] < -0.35 and np.isfinite(z).sum() == 1809
    assert k + nx >= z.size or np.isnan(z.flat[k + nx])
    if arm == "tidaltop":
        # Sensitivity. Retain storage only above the low-water surface.
        z = np.maximum(z, 0.0)
    return "western_parcel", flooded.Block(
        nx,
        ny,
        dx,
        z.flatten().tolist(),
        [0.035] * z.size,
        [(223, [(k, side)], [float(z.flat[k])])],
        *origin,
        [
            "DWR 2025 surface bound. Low-water area is incomplete. No measured channel invert."
        ],
    )


if __name__ == "__main__":
    trial(*sys.argv[1:], creator=creator)
