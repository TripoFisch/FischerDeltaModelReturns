"""Rebuild Sturgeon hydraulics from the archived November 19 inputs, without reading verification observations."""
import sys
import hashlib
import pickle
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fdmr_plugins.dsm2 import qual_driver as qd, shadow_transport
from fdmr_plugins.transport import state

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "assimilation"))
import forecast_origin

ISSUE = 1795089600


class Captured(Exception):
    pass


def capture(tf, first, net, run, e, points, sizes, *args, rivers, gates):
    joins = {r["reach"]: r["node"] for r in rivers}
    grid = shadow_transport._solver_grid(qd.grid(tf), net, run, joins, gates)
    water = state.from_solver(net, run, e, points, sizes, qd.qext_pools(grid))
    print("Water", grid.t0, grid.dt, water.records, len(net.channels), grid.net.pools, grid.net.boundary_nodes)
    print("Arrays", [forecast_origin.array_digest(x) for x in (water.flow, water.volume, water.qext)])
    print("Profile", [np.asarray(x).shape for x in net.channels[0][4][0]], points.z[0].shape)
    # Scratch under the caller's own control only. Never deserialize external files.
    path = Path(sys.argv[2])
    with path.open("xb") as stream:
        pickle.dump((grid, water, net.channels, points.z), stream, protocol=5)
    with path.open("rb") as stream:
        print("Private cache", hashlib.file_digest(stream, "sha256").hexdigest())
    raise Captured


if __name__ == "__main__":
    base = Path(sys.argv[1]).resolve()
    run = base / "20261119T1200Z-asof"
    with patch.object(shadow_transport, "prepare", capture):
        try:
            forecast_origin.own_water(base / "region", run, run / "qual_ec.inp", 21, ISSUE,
                                      dsstool=base / "runtime/dsstool")
        except Captured:
            pass
        else:
            raise AssertionError("the hydraulic driver changed")
