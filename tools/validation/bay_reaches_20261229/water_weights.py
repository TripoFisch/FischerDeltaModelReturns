"""Passive linear transport of observation increments, with explicit water exits.

These are analysis weights only. A tag reaching a reservoir, shallow lateral
water or an unrepresented port is lost. Incoming water there bears tag zero.
The forecast still uses the original nonlinear solver and its full budgets.
"""

import sys as sys
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import LinearOperator as LinearOperator, cg as cg
from scipy.sparse.csgraph import dijkstra as dijkstra
from sherman import SCR, HERE as HERE, save as save
from coupled import history as history
from region_review import csv_rows
from meter_ec import digest as digest

NT = 300
DT = 300
NC = 35


def links(net):
    """All pairs of channel ends that can communicate through a shared junction."""
    junc = net.end_node
    by = {}
    for j, i in enumerate(junc):
        if not net.is_boundary[i]:
            by.setdefault(i, []).append(j)
    return np.array(
        [(s, r) for ids in by.values() for s in ids for r in ids if s != r]
    ).T


def transition(w, g, k, pairs, summary):
    """One 5 min substochastic map, with more steps where cells are small."""
    net = g.net
    left, right, ch = net.face_left, net.face_right, net.face_channel
    # Native directed flow, with linear interpolation along each channel.
    qu, qd = w.flow[k].astype(float).T
    q = qu[ch] + (qd[ch] - qu[ch]) * net.face_fraction
    send = np.where(q > 0, left, right)
    receive = np.where(q > 0, right, left)
    # At a junction untracked water can enter and leave. We resolve only
    # net unmeasured inflow or outflow, never add a reflected tagged flux.
    rates = np.r_[-qu, qd]
    ns = net.end_node
    ec = net.end_cell
    inn = np.maximum(0.0, rates)
    out = np.maximum(0.0, -rates)
    arrivals = np.bincount(ns, inn, minlength=net.nodes)
    departures = np.bincount(ns, out, minlength=net.nodes)
    src, dst = pairs
    eligible = (inn[src] > 0) & (out[dst] > 0)
    a, b = src[eligible], dst[eligible]
    through = inn[a] * out[b] / np.maximum(arrivals, departures)[ns[a]]
    source = np.r_[send, ec[a]]
    destination = np.r_[receive, ec[b]]
    transfer = np.r_[np.abs(q), through]
    n = len(net.channel_of)
    removed = np.bincount(send, np.abs(q), minlength=n) + np.bincount(
        ec, inn, minlength=n
    )
    v0 = (w.volume[k - 1].astype(float) / net.n)[net.channel_of]
    v1 = (w.volume[k].astype(float) / net.n)[net.channel_of]
    assert min(v0.min(), v1.min()) > 0
    sub = max(1, int(np.ceil(DT * np.max(removed / np.minimum(v0, v1)) / 0.9)))
    assert sub <= 32
    summary["substeps"] = max(summary["substeps"], sub)
    m = np.arange(n)
    for i in range(sub):
        v = v0 + (v1 - v0) * i / sub
        z = v0 + (v1 - v0) * (i + 1) / sub
        selfkeep = v - removed * DT / sub
        assert selfkeep.min() >= 0
        masses = np.r_[selfkeep, transfer * DT / sub]
        incoming = np.r_[m, destination]
        donor = np.r_[m, source]
        row = np.bincount(incoming, masses)
        # Roundoff in stored volumes, or inflow from outside. In the latter
        # case the arriving water has zero incremental concentration.
        summary["rounding"] = max(summary["rounding"], float(max((row - z) / z)))
        assert summary["rounding"] < 1e-3
        # Account for loss or dilution at either edge of the active graph.
        cols = np.bincount(donor, masses)
        assert np.max((cols - v) / v) < 1e-9
        arr = csr_matrix(
            (masses / np.maximum(row, z)[incoming], (incoming, donor)), shape=(n, n)
        )
        ones = arr @ np.ones(n)
        assert 0 <= ones.min() and ones.max() < 1 + 1e-10
        assert np.allclose(ones + (np.maximum(z - row, 0) / z), 1, rtol=0, atol=1.0e-10)
        yield arr


def operators(st):
    w, _, g, i = st[:4]
    pair = links(g.net)
    assert w.dt == DT == g.dt
    m = dict(substeps=0, rounding=0.0)
    P = [list(transition(w, g, k, pair, m)) for k in range(i - NT + 1, i + 1)]
    return P, m


def design(st, c):
    w, _, g, i, _, tr, clock, given, _, hist, data = st
    with np.load(SCR / (c + "-prelocation.npz")) as src:
        point, cell = src["points"], src["cells"]
        np.testing.assert_array_equal(src["t"], clock[i - NT : i + 1])
    assert (NT + 1, NC) == point.shape == cell.shape == data.shape
    j = np.array([k for _, k, x in given])
    cells = np.array(
        [
            g.net.first[k] + min(g.net.n[k] - 1, int(x / g.net.length[k] * g.net.n[k]))
            for _, k, x in given
        ]
    )
    assert len(set(cells)) == NC
    use = np.isfinite(data)
    r = dict()
    for name, baseline in [("mean", hist[:, j]), ("point", point), ("cell", cell)]:
        r[name] = data - baseline
    valid = use[1:].reshape(25, 12, NC).any(axis=1).sum(0)
    gap = np.array([np.diff(np.r_[0, np.flatnonzero(v), NT]).max() for v in use.T])
    allowed = (valid >= 20) & (gap <= 36)
    print(c, allowed.sum(), "of", len(allowed), "meters")
    mask = use & allowed
    assert np.sum(mask) > 0
    log = []
    for k, site in enumerate(given):
        cmask = mask[:, k]
        row = dict(
            case=c,
            station=site[0],
            channel=g.channel_ids[site[1]],
            m=site[2],
            cell=int(cells[k]),
            hours=int(valid[k]),
            n=int(use[:, k].sum()),
            max_gap_min=int(gap[k]) * 5,
            eligible=bool(allowed[k]),
        )
        for key, v in r.items():
            row[key + "_bias"] = float(v[cmask, k].mean()) if allowed[k] else None
            row[key + "_rmse"] = (
                float(np.mean(v[cmask, k] ** 2) ** 0.5) if allowed[k] else None
            )
        log.append(row)
    csv_rows(c + "-meter-innovation", log)
    # Bound an increment to a local scale before propagating it.
    # Beyond that bound absolute sensor error can overwhelm fresh branches.
    limit = (
        np.sum(np.where(mask, point + data, 0.0), 0) * 0.5 / np.maximum(1, mask.sum(0))
    )
    for key, x in r.items():
        r[key] = np.clip(np.where(mask, x, 0.0), -limit, limit)
    return cells, j, mask, r, limit
