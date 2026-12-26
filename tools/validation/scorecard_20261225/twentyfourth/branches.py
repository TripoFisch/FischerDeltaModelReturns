"""Fork only the EC inventory, on the exact same immutable Sturgeon water.

Inputs are a freshly constructed shadow_transport.Prepared and the matching
DWR output. The output directory is an isolated, trusted replay workspace.
"""
from contextlib import ExitStack
from pathlib import Path
import hashlib
import json
import pickle
import time

import numpy as np

from fdmr_plugins.dsm2 import qual_driver as qd
from fdmr_plugins.dsm2.fields import Constituents

ISSUES = {
    5: 1796436900, 6: 1796526900, 7: 1796620500, 8: 1796692500, 9: 1796789700,
    10: 1796865300, 11: 1796958900, 12: 1797041700, 13: 1797124500, 14: 1797210900,
    20: 1797729300, 21: 1797815700, 22: 1797902100, 23: 1797988500, 24: 1798074900,
    25: 1798218900,
}


def mean_ec(tr):
    grid = tr.net
    mass = np.bincount(grid.channel_of, tr.c * tr.v, len(grid.n))
    volume = np.bincount(grid.channel_of, tr.v, len(grid.n))
    return np.divide(mass, volume, out=np.zeros_like(mass), where=volume > 0)


def water_hash(a):
    digest = hashlib.sha256()
    for field in (a.flow, a.volume, a.qext, a.pool_volume, a.opening_flow, *a.basin_flow, *a.basin_volume):
        digest.update(np.ascontiguousarray(field))
    return digest.hexdigest()


def junction_flux(g, water, i, tr):
    """Signed numerical tracer flux at zero-storage junctions.

    Independently sum net water going *out* on all ports, times the actual
    mixed concentration integral. Stage boundaries balance with the ocean.
    The small nonzero remainder in the hydraulic solve has no junction
    inventory. Retain the raw budget as well as this predicted contribution.
    """
    net = g.net
    def totals(nodes, q):
        return np.bincount(nodes, q, minlength=net.nodes)
    flow = water.flow[i]
    out = totals(net.up, flow[:, 0]) - totals(net.down, flow[:, 1])
    outside = ~g.qext_pool
    out -= totals(g.qext_at[outside], water.qext[i, outside])
    if len(net.open_node):
        out += totals(net.open_node, water.opening_flow[i])
    for b, series in zip(net.basins, water.basin_flow):
        out += totals(b.bank_node, series[i, len(b.face_a):])
    out[net.is_boundary] = 0.0
    return float(out @ tr.node_concentration_time)


def reconcile(check, port):
    check["junction_flux"] = port
    check["unexplained"] = check["unaccounted"] - port
    assert abs(check["unexplained"]) < 1e-8 * check["mass_start"], check


def free(work, prepared, days):
    """Save one unmodified model trajectory and independent state checkpoints."""
    g = prepared.grid
    assert g.dt == 300
    at = {(ISSUES[d] - g.t0) // g.dt: d for d in days}
    assert all(g.t0 + i * g.dt == ISSUES[d] for i, d in at.items())
    last = min(prepared.water.records - 1, max(at) + 5 * 288)
    assert last >= max(at) + 288
    tr = prepared.initial
    digest = water_hash(prepared.water)
    times = g.t0 + np.arange(last+1, dtype=np.int64) * g.dt
    values = np.empty((len(times), len(g.channel_ids)))
    values[0] = mean_ec(tr)

    port = 0.0

    def tally(i, state, *_):
        nonlocal port
        port += junction_flux(g, prepared.water, i, state)
        values[i] = mean_ec(state)
        if i in at:
            with (work / f"state-{at[i]}.pkl").open("wb") as f:
                pickle.dump(state, f, protocol=5)

    _, _, _, check = qd.run(prepared.water, prepared.sources, g, 0, last, [], start=tr, every=last+1, tally=tally)
    assert digest == water_hash(prepared.water)
    with ExitStack() as stack:
        _, qual = Constituents.open(stack, work / "run/output/qual_ec.h5", "output/channel avg concentration")
        base = qd.grid(work / "run/output/hist_fc_mss.h5")
        assert g.channel_ids[:len(base.channel_ids)] == base.channel_ids
        assert (g.t0-qual.t0) % qual.rec_s == 0
        dsm = qual.get(qual.names.index("ec"), g.t0, (last // 3)+1, 900, len(base.channel_ids))
    reconcile(check, port)
    print('free accounting', check, flush=True)
    print("free", days, values.shape, dsm.shape, check["unaccounted"], flush=True)
    np.savez(work / "base.npz", times=times, ec=values, dsm=dsm, ids=[x if isinstance(x,int) else -1 for x in g.channel_ids],
             check=json.dumps(check), water_hash=digest)
