"""Measure heat retention in the archived moving water with paired pulses."""

import json
import multiprocessing as mp
import os
from pathlib import Path
from unittest.mock import patch

import numpy as np
import run_weather as direct
from fdmr_plugins.river_routing.heat import RHO_CP

SIGNS = {"hot": 1.0, "cold": -1.0}


def add(tr, amount):
    before = tr.mass()
    volume = tr.v.sum() + tr.vp.sum() + sum(v.sum() for v in tr.vb)
    for field in [tr.c, tr.cp, *tr.cb]:
        field[:] += amount
    change = float(tr.mass() - before)
    np.testing.assert_allclose(change, amount * volume, rtol=1e-11, atol=0)
    return change


def job(pair):
    day, mode = pair
    original = direct.cross.inputs
    evidence = {}

    def inputs(case, packet, branch):
        src, start, air = original(case, packet, branch)
        origin = packet["issue"]
        clock = case[-1]
        step = air.step

        def fork(i, tr, geometry, flow, dt):
            step(i, tr, geometry, flow, dt)
            if clock[i] == origin + 300:
                assert not evidence and dt == 300
                change = add(tr, SIGNS[mode])
                air.transferred += change
                evidence.update(t=int(clock[i]), input_J=change * RHO_CP)

        air.step = fork
        return src, start, air

    def forcing(data, sky, tag):
        assert tag == mode
        proposal, _ = direct.partial(data, sky, "all")
        # A zero unchanged forecast prefix for direct.replay. All historical
        # (pre-launch) measurements and every weather input remain unchanged.
        return proposal, 0

    with (
        patch.object(direct.cross, "inputs", inputs),
        patch.object(direct, "screened", forcing),
    ):
        direct.replay(pair)
    directory = Path(os.environ["U"]) / "forcing" / mode
    row = direct.read(directory / (day + "-C.json"))
    assert evidence["t"] == row["issue"] + 300
    evidence.update(
        total_J=row["budget"]["exchange_J"],
        surface_J=row["budget"]["exchange_J"] - evidence["input_J"],
    )
    (directory / (day + "-pulse.json")).write_text(
        json.dumps(evidence, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    with mp.get_context("spawn").Pool(3) as pool:
        list(
            pool.imap_unordered(
                job, [(d, m) for d in direct.KEYS for m in SIGNS], chunksize=1
            )
        )
