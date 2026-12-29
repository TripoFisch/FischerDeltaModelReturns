"""A pressure response calculation on the unaltered pre-launch network.

Split each channel into two equal hydraulic impedances surrounding a single
mobile water column. Linearized small signals only. No change to the prior.
"""

import numpy as np, json, sys
from scipy.sparse import csr_matrix as csr_matrix, diags as diags
from scipy.sparse.linalg import splu as splu
from scipy.sparse.csgraph import connected_components as connected_components
from coupled import history, package
from closed_current import readnet, loop, CHANNEL
from loop_pressure import area_at
from sherman import SCR, HERE, save
from meter_ec import digest

G = 9.80665


def obtain(c):
    folder = package(c) / ("20261119T1200Z-asof" if c == "nov19" else "run")
    net, _ = readnet(folder / "output/hist_fc_mss.h5", 100, 4)
    st, _ = history(c)
    w, src, g, i, last, _, clock = st[:7]
    m = len(net.channels)
    assert net.channel_ids == g.channel_ids[:m]
    uid = np.array(net.channel_ids)
    prior = w.volume[i - 299 : i + 1, :m].astype(float)
    print(c, prior.min(), m, flush=True)
    ix = np.flatnonzero((prior > 0).all(0))
    L, n, A, R = loop.factors(net, ix, prior[:, ix])
    a = A.mean(0)
    radius = R.mean(0)
    width = []
    for j, v in zip(ix, a):
        ss = net.channels[j][-1]
        width.append(
            np.mean(
                [np.interp(v, area_at(sec, np.asarray(sec[0])), sec[1]) for sec in ss]
            )
        )
    width = np.array(width)
    assert np.isfinite(width).all() and width.min() > 0
    up, down = g.net.up[ix], g.net.down[ix]
    refs = np.flatnonzero(g.net.is_boundary)
    print("boundaries", refs, [g.node_ids[j] for j in refs], len(ix), flush=True)
    pt = np.array([int(np.flatnonzero(uid[ix] == ch)[0]) for ch in CHANNEL])
    obs = np.array(
        [
            json.loads(
                (
                    HERE.with_name("bay_tidal_reach_20261228") / "public-flow.json"
                ).read_text()
            )[str(k)]["fraction"]
            for k in CHANNEL
        ]
    )
    qprev = w.flow[i - 299 : i + 1, ix].astype(float).mean(2)
    q = w.flow[:, ix[pt]].astype(float)
    z = q[:, :, 0] * (1 - obs) + q[:, :, 1] * obs
    qold = q[i - 299 : i + 1].mean(2)
    amp = np.median(abs(qprev), 0)
    print(
        "width",
        width.min(),
        width.max(),
        "area",
        a.min(),
        a.max(),
        "q",
        amp[pt],
        flush=True,
    )
    out = dict(
        L=L,
        n=n,
        A=a,
        R=radius,
        W=width,
        amp=amp,
        up=up,
        down=down,
        refs=refs,
        pt=pt,
        frac=obs,
        t=clock,
        raw=z,
        rows=uid[ix],
        i=i,
        priorq=qold,
    )
    np.savez_compressed(SCR / (c + "-admittance.npz"), **out)
    save(
        c + "-admittance-net.json",
        dict(
            count=m,
            kept=len(ix),
            outside=np.delete(uid, ix).tolist(),
            boundary=[int(g.node_ids[k]) for k in refs],
            digest={k: digest(np.asarray(v)) for k, v in out.items()},
        ),
    )


if __name__ == "__main__":
    for c in sys.argv[1:]:
        obtain(c)
