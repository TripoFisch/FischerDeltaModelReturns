"""Apply the existing western branch starts with data through issue only."""

import numpy as np
from replay import CFG, salt_restart


def apply(state):
    _, _, g, issue, _, tr, clock, given, held, prior, past = state
    current = clock[issue - 300 : issue + 1]
    branches = [r for r in CFG["salt_start"] if r["site"] in ("DSJ", "FAL")]
    assert len(branches) == 2 and len(current) == len(past) == 301
    used = {i for r in CFG["salt_start"][:2] for i in r["channels"]}
    new = {i for r in branches for i in r["channels"]}
    assert used.isdisjoint(new)
    split = tr.split
    readings = {}
    for entry in branches:
        (col,) = [
            j
            for j, row in enumerate(given)
            if g.channel_ids[row[1]] == entry["channel"]
        ]
        assert given[col] not in held
        readings[entry["site"]] = [
            (int(t), float(v))
            for t, v in zip(current, past[:, col], strict=True)
            if np.isfinite(v) and t <= clock[issue]
        ]
    before = tr.mass()
    result = salt_restart.initialize(g, tr, current, prior, branches, readings)
    assert tr.split is split and tr.c.min() >= 0
    assert abs(tr.mass() - before - result["added"]) < before * 1e-10
    return result
