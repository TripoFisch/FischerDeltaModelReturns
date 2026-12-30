"""Retrospective flood-area diagnostics independent of the project solver."""

import heapq

import numpy as np


def release(flows, days):
    """High-water memory index. Current throughput is never reduced."""
    q = np.asarray(flows, dtype=float)
    assert np.all(np.isfinite(q)) and np.min(q) >= 0 and days >= 0
    if not days:
        return q.copy()
    retained = q.copy()
    for i in range(1, len(q)):
        retained[i] = max(q[i], retained[i - 1] * np.exp(-1.0 / days))
    return retained


def estimate(x, y, target):
    """Isotonic least squares. Collapse ties, pool descending neighbors, clip endpoints."""
    x = np.asarray(x)
    y = np.asarray(y)
    assert x.shape == y.shape and len(x) > 0 and np.all(np.isfinite(x + y))
    u, indices = np.unique(x, return_inverse=True)
    blocks = []
    for idx in range(len(u)):
        t = y[indices == idx]
        blocks.append((t.sum(), len(t), 1))
        while len(blocks) > 1:
            a, b = blocks[-2:]
            if a[0] / a[1] <= b[0] / b[1]:
                break
            blocks[-2:] = [tuple(a[j] + b[j] for j in range(3))]
    z = np.concatenate([np.full(r, total / m) for total, m, r in blocks])
    return float(np.interp(target, u, z))


def spill(z):
    """Least activation head from the north edge via face-adjacent cells."""
    rows, cols = z.shape
    levels = np.full(z.shape, np.inf)
    q = [(h, 0, c) for c, h in enumerate(z[0])]
    heapq.heapify(q)
    levels[0] = z[0]
    while q:
        h, r, c = heapq.heappop(q)
        if h > levels[r, c]:
            continue
        for i, j in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if i < 0 or i >= rows or j < 0 or j >= cols:
                continue
            crest = max(h, z[i, j])
            if crest < levels[i, j]:
                levels[i, j] = crest
                heapq.heappush(q, (crest, i, j))
    assert np.all(np.isfinite(levels)) and np.all(levels >= z)
    return levels


def order(first, second):
    """Area-matched placement. The secondary key orders ties, then row order."""
    idx = np.lexsort((second.ravel(), first.ravel()))
    rank = np.empty_like(idx)
    rank[idx] = np.arange(len(idx))
    return rank.reshape(first.shape)


def painting(rank, fraction):
    return rank < round(fraction * rank.size)
