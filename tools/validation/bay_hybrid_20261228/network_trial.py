"""Replay graph alternatives. The input callback never sees withheld readings."""

import sys
from unittest.mock import patch
import numpy as np
import issue_water
import research_start
from network_memory import ARMS, candidate


def initialize(cfg, g, water, tr, issue, t, h, obs, values, *, mode):
    assert t[-1] == g.t0 + issue * 300 and len(obs) == 35
    assert len(g.channel_ids) == len(tr.net.first)
    start = tr.c.copy()
    before, added = tr.mass(), tr.added
    prior = research_start.initialize(cfg, g, water, tr, issue, t, h, obs, values)
    cuts = np.asarray(tr.net.first, dtype=int)
    v = np.add.reduceat(tr.v, cuts)
    current = np.add.reduceat((tr.c - start) * tr.v, cuts)
    existing = np.divide(current, v, out=np.zeros_like(v), where=v > 0)
    recent = water.flow[issue - 299 : issue + 1].astype(float)
    requested, report = candidate(g, t, h, values, obs, recent, v, existing, mode)
    prior_mass = tr.mass()
    initial = tr.c.copy()
    target = np.repeat(requested, tr.net.n)
    change = np.where(tr.v > 0, np.clip(target, -2 * initial / 3, 2 * initial), 0.0)
    tr.c += change
    moved = tr.mass() - prior_mass
    tr.added += moved
    assert abs(change @ tr.v - moved) < 1.0e-10 * prior_mass
    residual = (tr.mass() - before - (tr.added - added)) / before
    assert abs(residual) < 1.0e-10 and np.all(tr.c >= 0)
    report.update(
        added=moved,
        absolute_volume_effect=abs(change) @ tr.v,
        maximum=np.max(abs(change)),
        ledger=residual,
        field=requested.tolist(),
        earlier=prior["fallback"],
    )
    return report


if __name__ == "__main__":
    with patch.object(issue_water, "initialize", initialize):
        for a in sys.argv[2:] or ARMS:
            assert a in ARMS
            issue_water.replay(sys.argv[1], a)
            if a == "spacenoid":
                with np.load(
                    issue_water.HERE / (sys.argv[1] + "-spacenoid.npz")
                ) as test:
                    with np.load(
                        issue_water.rt.HERE / (sys.argv[1] + "-margin.npz")
                    ) as reference:
                        np.testing.assert_array_equal(reference["y"], test["y"])
