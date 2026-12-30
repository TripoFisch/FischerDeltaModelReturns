"""Audit real floodplain masks and volumes, without reading gauge holdouts."""
import hashlib
import json
import pickle
import sys
from pathlib import Path

import numpy as np
from fdmr_plugins.flooded import ground
from stages import REGION, digest

EXPECTED = '3ec90441b88a3c3c630d19b26a88f441121de9840e16755d37d4583aee383bfd'


def inspect(cache):
    # Only the privately generated, receipt-pinned cache can be used.
    with cache.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != EXPECTED:
            raise ValueError("Use the archived replay's private water cache only")
        stream.seek(0)
        g, w, channels, levels = pickle.load(stream)
    out = dict(cache=EXPECTED, records=w.records, start=w.t0, end=w.t0+(w.records-1)*w.dt, step_s=w.dt,
               receipt="Reconstruction of 19 November 2026 12 UTC. No observed verification data.")
    for q, (name, b) in enumerate(ground.load(REGION)):
        volume = w.basin_volume[q]
        basin = g.net.basins[q]
        cells = np.flatnonzero(np.isfinite(b.bed))
        assert volume.shape == (w.records, len(cells))
        heights = {}
        for n, _, crest in b.breaches:
            j = g.node_ids.index(n)
            z = [level[:, 0 if chan[0] == j else -1] for chan, level in zip(channels, levels, strict=True)
                 if j in chan[:2]]
            peak = float(np.max(z))
            heights[str(n)] = dict(endpoints=len(z), crest_min_m=min(crest), maximum_stage_m=peak, clearance_m=min(crest)-peak)
        flux = w.basin_flow[q][:, len(basin.face_a):]
        held = volume.sum(axis=1)
        out[name] = dict(terrain_sha256=digest(REGION / "ground" / f"{name}.json"),
                         cells=len(cells), banks=flux.shape[1], stages=heights,
                         clearance_min_m=min(h["clearance_m"] for h in heights.values()),
                         volume_max_m3=float(held.max()), volume_min_m3=float(held.min()),
                         active_cells=int(np.count_nonzero(volume.max(axis=0) > .01*b.dx**2)),
                         maximum_absolute_bank_flow_m3s=float(np.max(np.abs(flux))),
                         potential_storage_below_sill_m3=float(np.maximum(0, min(min(cr) for _,_,cr in b.breaches)
                                                                         - np.array(b.bed)[cells]).sum()*b.dx**2))
    return out


if __name__ == "__main__":
    data = inspect(Path(sys.argv[1]))
    Path(__file__).with_name("archive.json").write_text(json.dumps(data, indent=2, allow_nan=False)+"\n")
