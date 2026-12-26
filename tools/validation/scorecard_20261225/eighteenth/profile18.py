"""Inspect the lower layer between the tidal shoals and the bridge."""

import sys
from unittest.mock import patch

import benicia
import numpy as np
from support import save

import exchange18


def audit(p, mode):
    raw = benicia.Trial.sample
    history = []

    def record(self, k, block):
        raw(self, k, block)
        fields = [
            np.array(fn())[9:30]
            for fn in (
                block.salinities,
                block.levels,
                block.areas,
                block.velocities,
                block.flows,
            )
        ]
        history.append(np.column_stack(fields))

    with patch.object(benicia.Trial, "sample", record):
        exchange18.run(p, mode)
    h = np.stack(history)
    assert len(h) == 1728
    series = h[-96:]
    info = {
        "index": list(range(9, 30)),
        "first": "00:00 UTC on final day",
        "step_s": 900,
        "fields": "S0 S1 S2 surface z1 z2 bed A0 A1 A2 U0 U1 U2 Q0 Q1 Q2",
        "daily": h.reshape(18, 96, 21, -1).mean(1).round(5).tolist(),
        "final": series.round(5).tolist(),
    }
    save(f"transect_{mode}_{p}", info)


if __name__ == "__main__":
    audit(sys.argv[1], sys.argv[2])
