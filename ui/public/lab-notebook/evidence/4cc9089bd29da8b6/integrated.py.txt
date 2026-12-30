"""Replay through the real EC solver, verify invariants and write one day for the browser."""
from dataclasses import asdict
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
from fdmr_plugins.dsm2 import operated_quality as oq, shadow_transport
from fdmr_plugins.transport import reach
from fdmr_runner import delta

from water import Captured, ISSUE, forecast_origin

prepare = shadow_transport.prepare


def verify(tf, first, net, run, e, points, sizes, *args, rivers, gates):
    folder = Path(sys.argv[2])
    with patch.object(shadow_transport, "prepare", prepare):
        result = shadow_transport.solve(tf, first, net, run, e, points, sizes, *args, rivers=rivers, gates=gates)
    w, g = result.water, result.grid
    original = [w.flow, w.volume, w.qext, result.channel_ec, result.pool_ec, *result.basin_ec]
    before = [forecast_origin.array_digest(a) for a in original]
    cfg = delta.load(Path("regions/sf-bay-delta"))
    layers = oq.calculate(cfg, folder / oq.INPUT, ISSUE, result, net.channels, points.z)
    assert set(layers) == {"temperature", "ssc"}, result.checks["operated_quality"]
    assert [forecast_origin.array_digest(a) for a in original] == before
    for name, layer in layers.items():
        with np.load(folder / (name + ".npz")) as other:
            np.testing.assert_array_equal(other["times"], result.times)
            np.testing.assert_array_equal(other["channels"], layer.channels)
            np.testing.assert_array_equal(other["pools"], layer.pools)
    sample = np.flatnonzero(result.times // 86400 == (ISSUE // 86400) + 1)
    records = np.searchsorted(oq.clock_of(g, w), result.times[sample])
    assert len(records) == 96
    out = folder / "web"
    layout = reach.write(g.net, w, out, g.qext_at, g.qext_pool, records=records, step=900,
                         quality=(sample, result.channel_ec, result.pool_ec, result.basin_ec),
                         level=result.channel_level[sample], tracers=layers, write_geometry=False)
    targets = {key: np.concatenate((layer.channels[sample[0]], layer.pools[sample[0]])).tolist()
               for key, layer in layers.items()}
    (out / "fixture.json").write_text(json.dumps(dict(layout=asdict(layout), targets=targets,
                                                    t=int(result.times[sample[0]])), default=int, allow_nan=False))
    print("Unchanged flows, volumes, external flows, channel, pool and basin EC", before, flush=True)
    print("Both layers reproduced. Browser fixture written.", flush=True)
    raise Captured


if __name__ == "__main__":
    base = Path(sys.argv[1]).resolve()
    run_dir = base / "20261119T1200Z-asof"
    with patch.object(shadow_transport, "prepare", verify):
        try:
            forecast_origin.own_water(base / "region", run_dir, run_dir / "qual_ec.inp", 21, ISSUE,
                                      dsstool=base / "runtime/dsstool")
        except Captured:
            pass
        else:
            raise AssertionError("the hydraulic driver changed")
