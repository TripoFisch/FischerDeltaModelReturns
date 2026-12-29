"""West parcel at ten metre resolution on the original hydraulic clock."""

import numpy as np
from pyproj import Transformer
from fdmr_plugins import flooded
from sherman import SCR


def inlet(c, arm):
    assert arm == "portten"
    with np.load(SCR / "parcel-10q50.npz") as p:
        z = p["bed"]
        nx, ny = z.shape[1], z.shape[0]
        dx = float(p["dx"])
        origin = Transformer.from_crs(32610, 4326, always_xy=True).transform(
            float(p["x"]), float(p["y"])
        )
        k, side = int(p["port"]), int(p["side"])
    assert side == 3 and z.flat[k] < -0.35 and np.isfinite(z).sum() == 7301 and dx == 10
    assert k + nx >= z.size or np.isnan(z.flat[k + nx])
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
