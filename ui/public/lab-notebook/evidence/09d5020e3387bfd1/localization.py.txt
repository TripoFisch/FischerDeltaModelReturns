"""Spatial covariance alternatives. Never carry a label back after it exits."""

from unittest.mock import patch
import sys
import numpy as np

from network_trial import issue_water, research_start
from tidal_gain import proposal, extent

ARMS = (
    "spread",
    "spreadtwice",
    "thirds",
    "typical",
    "expectation",
    "smooth",
    "coincident",
)


def decay(x, q, volume, n, mode):
    triangle = extent(x, q, volume, "triangle", n)
    if mode in ("spread", "spreadtwice", "thirds"):
        return triangle
    if mode == "coincident":
        return triangle * extent(x, q, volume, "occupation", n)
    if mode == "smooth":
        return triangle**4 * (5 - 4 * triangle)
    # From each starting time, compute the upstream cumulative volume in
    # the channel on every later step. Require every intermediate point wet.
    cumulative = np.r_[0.0, np.cumsum(300.0 * q[:, 0])]
    offset = x * volume[:-1] - cumulative[:-1]
    low = np.minimum.accumulate(cumulative[:0:-1])[::-1]
    high = np.maximum.accumulate((cumulative - volume)[:0:-1])[::-1]
    supported = (offset + low >= 0.0) & (offset + high <= 0.0)
    arrivals = (offset[supported] + cumulative[-1]) / volume[-1] - x
    cells = (np.arange(n) + 0.5) / n - x
    weight = np.zeros(n)
    for sign in (-1, 1):
        use = sign * cells >= 0
        spans = sign * arrivals[sign * arrivals > 0]
        if not spans.size:
            continue
        if mode == "typical":
            spans = np.array([np.median(spans)])
        else:
            assert mode == "expectation"
        weight[use] = np.maximum(0.0, 1.0 - sign * cells[use, None] / spans).mean(1)
    return weight


def state(
    cfg,
    g,
    water,
    tr,
    issue,
    t,
    h,
    obs,
    values,
    *,
    mode,
    scale=1.0,
    shift=0.0,
    skip=None,
):
    assert mode in ARMS and len(obs) == 35 and t[-1] == g.t0 + issue * 300
    ref = tr.c.copy()
    prior = research_start.initialize(cfg, g, water, tr, issue, t, h, obs, values)
    cuts = tr.net.first
    volume = np.add.reduceat(tr.v, cuts)
    current = np.add.reduceat((tr.c - ref) * tr.v, cuts)
    existing = np.divide(current, volume, out=np.zeros_like(volume), where=volume > 0)
    past = water.flow[issue - 299 : issue + 1].astype(float)
    split = "quarterly" if mode == "thirds" else mode
    y, rows, noise, xx = proposal(
        g, t, h, values * scale, obs, past, volume, existing, split
    )
    before = tr.mass()
    change = np.zeros_like(tr.c)
    per_site = {}
    for k in np.flatnonzero(y):
        if volume[k] <= 0 or g.channel_ids[k] == skip:
            continue
        base, n = tr.net.first[k], tr.net.n[k]
        pos = np.clip(xx[k] + shift / n, 0.0, 1.0)
        cells = slice(base, base + n)
        vol = water.volume[issue - 300 : issue + 1, k].astype(float)
        support = decay(pos, past[:, k], vol, n, mode)
        assert (
            np.isfinite(support).all()
            and min(support) >= 0
            and max(support) <= 1 + 1.0e-12
        )
        if mode in ("spread", "spreadtwice"):
            support *= y[k] ** 2 / (y[k] ** 2 + noise[k])
        initial = tr.c[cells]
        delta = np.clip(y[k] * support, -2 * initial / 3, 2 * initial)
        change[cells] = np.where(tr.v[cells] > 0, delta, 0.0)
        per_site[str(g.channel_ids[k])] = dict(
            n=int((support > 0).sum()),
            amount=change[cells] @ tr.v[cells],
            peak=max(abs(change[cells])),
            distance=pos,
        )
    tr.c += change
    added = tr.mass() - before
    tr.added += added
    residual = abs(change @ tr.v - added) / before
    assert residual < 1.0e-10 and min(tr.c) >= 0
    return dict(
        sites=rows,
        added=added,
        maximum=float(abs(change).max()),
        channels=per_site,
        active=np.count_nonzero(change),
        ledger=residual,
        fallback=prior["fallback"],
    )


if __name__ == "__main__":
    with patch.object(issue_water, "initialize", state):
        for name in sys.argv[2:] or ARMS:
            issue_water.replay(sys.argv[1], name)
