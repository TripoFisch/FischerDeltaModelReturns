"""Hydraulic anomaly transfer on the previous 25 h. No target readings or names."""

import numpy as np
from network import HISTORY
from routing import exchange
from scipy.sparse import diags
from scipy.sparse.csgraph import breadth_first_order
from scipy.sparse.linalg import spsolve

MODES = ("F", "M", "U")


def influence(flow, external_in, external_out, fixed, mode):
    """Rows receive anomalies from columns. Outside and prescribed water stay neutral."""
    assert mode in MODES
    incoming = flow.T.tocsr()
    rate = flow if mode == "U" else incoming
    links = flow.minimum(incoming) if mode == "M" else rate
    denominator = np.asarray(rate.sum(axis=1)).ravel() + (external_out if mode == "U" else external_in)
    assert np.all(np.isfinite(denominator)) and np.min(denominator) >= 0
    w = np.divide(1.0, denominator, out=np.zeros_like(denominator), where=denominator > 0)
    w[np.asarray(fixed, int)] = 0.0
    coeff = (diags(w) @ links).tocsr()
    coeff.eliminate_zeros()
    assert np.min(coeff.data, initial=0.0) >= 0 and np.max(coeff.sum(axis=1)) <= 1.0 + 1e-10
    return coeff


def transfer(coeff, indices, values):
    """Solve only water reachable from a supported donor. Unanchored cycles stay neutral."""
    assert len(indices) == len(values) == len(set(indices)) >= 2
    arcs = coeff.T.tocsr()
    live = np.zeros(coeff.shape[0], bool)
    out = np.zeros_like(live, dtype=float)
    for j in indices:
        linked = breadth_first_order(arcs, j, directed=True, return_predecessors=False)
        live[linked] = True
    live[indices] = False
    out[indices] = values
    if np.any(live):
        laplace = diags(np.ones(len(out))) - coeff
        out[live] = spsolve(laplace.tocsr()[live][:, live], (coeff @ out)[live])
    err = float(np.max(abs((coeff @ out - out)[live]), initial=0.0))
    assert err < 1.0e-8 and np.all(np.isfinite(out))
    assert out.min() >= min(0.0, min(values)) - 1e-7 and out.max() <= max(0.0, max(values)) + 1e-7
    return out, err


def history(grid, water, at):
    net = grid.net
    n = len(net.up)
    m = n + net.pools
    _, flow = exchange(net, water, at)
    assert at * water.dt == HISTORY
    port = np.where(grid.qext_pool, n, m) + grid.qext_at
    samples = np.asarray(water.qext[1 : at + 1], float)
    assert samples.shape == (at, len(port)) and np.isfinite(samples).all()

    def gross(x):
        return np.bincount(port, weights=np.maximum(0.0, x).mean(axis=0), minlength=flow.shape[0])

    into, away = gross(samples), gross(-samples)
    stage = m + np.asarray(grid.net.boundary_nodes, dtype=int)
    ops = {k: influence(flow, into, away, stage, k) for k in MODES}
    arrivals = np.asarray(flow.sum(axis=0)).ravel()
    departures = np.asarray(flow.sum(axis=1)).ravel()
    reversible = np.asarray(flow.minimum(flow.T).sum(axis=0)).ravel()
    return ops, arrivals, departures, reversible, float(into.sum()), float(away.sum())
