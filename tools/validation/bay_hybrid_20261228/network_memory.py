"""Infer a starting concentration discrepancy on connected channel volumes.

The graph is only an estimator for the issue state. Future fluxes, sources,
salt propagation and time steps still belong entirely to the transport model.
"""

from collections import defaultdict
import numpy as np
from scipy.sparse import csc_matrix
from scipy.sparse.linalg import splu

from fdmr_plugins.transport.salt_restart import innovation
from research_start import common, beyond

ARMS = (
    "spacenoid",
    "spacehere",
    "spacesupply",
    "spaceboth",
    "spacetwo",
    "spacehalf",
    "spaceout",
)


def supported(g, t, h, data, observations, existing):
    rows = []
    anchors = defaultdict(list)
    halves = defaultdict(list)
    for j, (name, k, _) in enumerate(observations):
        measured = data[:, j]
        ok = np.isfinite(measured) & (measured > 0)
        info = innovation(t, h[:, k], list(zip(t[ok], measured[ok], strict=True)))
        row = dict(gauge=name, channel=g.channel_ids[k], correction=existing[k], **info)
        rows.append(row)
        if "difference" not in info:
            continue
        diff = info["difference"] - existing[k]
        signal = beyond(info["observed"], diff)
        anchors[k].append(signal)
        pieces = []
        for sl in (slice(1, 151), slice(151, 301)):
            u = measured[sl][ok[sl]]
            if not len(u):
                pieces.append(0.0)
                continue
            r = u - h[sl, k][ok[sl]] - existing[k]
            pieces.append(beyond(np.mean(u), np.mean(r)))
        stable = common([signal, *pieces])
        halves[k].append(stable)
        row.update(half=pieces, persistent=stable, signal=signal)
    # Even collocated sensors can contradict each other. Require a common sign.
    keys = sorted(anchors)
    return (
        keys,
        np.array([common(anchors[k]) for k in keys]),
        np.array([common(halves[k]) for k in keys]),
        rows,
    )


def matrix(up, down, flow):
    """Average actual mixing over a tide. Downstream rows receive upstream columns."""
    nodes = defaultdict(list)
    n = len(up)
    for j, (a, b) in enumerate(zip(up, down, strict=True)):
        nodes[a].append((j, -flow[:, j, 0]))
        nodes[b].append((j, flow[:, j, 1]))
    link = np.zeros((n, n))
    for ports in nodes.values():
        if len(ports) < 2:
            continue
        indices, q = zip(*ports, strict=True)
        incoming = np.maximum(0.0, q)
        outgoing = np.maximum(0.0, -np.asarray(q))
        largest = np.maximum(incoming.sum(0), outgoing.sum(0))
        # Unmodeled pools and external connections receive no weight.
        part = outgoing / np.maximum(1.0e-15, largest)
        link[np.ix_(indices, indices)] += (part @ incoming.T) / len(flow)
    assert np.min(link) >= 0 and not np.any(np.diag(link))
    return link


def kernel(link, volume, anchors):
    """The penalty is a complete replacement per tidal day in m³/s."""
    scale = volume / (25 * 3600)
    source = np.eye(len(scale))[:, anchors] * scale[:, None]
    diagonal = link.sum(1) + scale + source.sum(1)
    matrix = np.diag(diagonal) - link
    dry = volume <= 0
    matrix[dry] = np.eye(len(scale))[dry]
    solution = splu(csc_matrix(matrix)).solve(source)
    assert solution.min() >= -1.0e-10 and solution.sum(1).max() <= 1 + 1.0e-10
    assert np.max(abs(matrix @ solution - source)) < 1.0e-8
    return np.maximum(solution, 0.0)


def corroborate(K, signals):
    both = np.zeros(len(K))
    for j, row in enumerate(K):
        idx = np.argsort(-row)[:2]
        if len(idx) == 2 and np.all(row[idx] > 1.0e-10):
            both[j] = common(signals[idx].tolist()) * row[idx].sum()
    return both


def candidate(g, t, h, data, observations, flow, v, inc, arm):
    assert len(t) == 301 and np.all(np.diff(t) == 300)
    idx, delta, stable, rows = supported(g, t, h, data, observations, inc)
    assert flow.shape == (300, len(v), 2)
    link = matrix(g.net.up, g.net.down, flow)
    W = kernel(0.5 * (link + link.T), v, idx)
    correction = W @ delta
    if arm == "spacenoid":
        correction.fill(0)
    elif arm == "spacehere":
        correction.fill(0)
        correction[idx] = delta
    elif arm == "spacesupply":
        correction = kernel(link, v, idx) @ delta
    elif arm == "spacetwo":
        correction = corroborate(W, delta)
    elif arm == "spacehalf":
        correction = corroborate(W, stable)
    elif arm == "spaceout":
        # Remove a gauge as both a force and a constraint, by a rank-one inverse update.
        other = correction.copy()
        self_weight = W[idx, np.arange(len(idx))]
        other[idx] = (other[idx] - self_weight * delta) / (1 - self_weight)
        dual = corroborate(W, delta)
        correction = np.array(
            [common(list(xs)) for xs in zip(correction, other, dual, strict=True)]
        )
    else:
        assert arm == "spaceboth"
    assert np.isfinite(correction).all()
    return correction, dict(
        sites=rows,
        unique=len(idx),
        nonzero=np.count_nonzero(delta),
        stable=np.count_nonzero(stable),
        paths=np.count_nonzero(link),
        single=np.count_nonzero((W > 1.0e-10).sum(1) == 1),
        disconnected=np.count_nonzero((W > 1.0e-10).sum(1) == 0),
    )
