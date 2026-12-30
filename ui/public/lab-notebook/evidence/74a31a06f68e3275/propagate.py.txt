"""Test the wake at the sea boundary, holding timing or total supply fixed."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import benicia as b
import numpy as np
import replay
from fdmr_plugins.dsm2 import operated_quality as oq

MODES = ("wake", "timing", "amount")
CARRY = oq.carry


def decompose(base, wake, q):
    if base.shape != wake.shape or base.shape != q.shape:
        raise ValueError("Mismatched boundary lengths")
    parts = {k: base.copy() for k in MODES}
    positive = np.maximum(0.0, q.astype(float))
    step = b.WINDOW // 300
    for i in range(0, len(q), step):
        window = slice(i, i + step)
        weights = positive[window]
        if weights.sum() == 0:
            continue
        new = float(wake[window] @ weights)
        old = float(base[window] @ weights)
        if new <= 0:
            raise ValueError("No candidate inflow")
        parts["wake"][window] = wake[window]
        parts["amount"][window] = new / weights.sum()
        parts["timing"][window] = wake[window] * (old / new)
        for k, vector in parts.items():
            goal = old if k == "timing" else new
            if not np.isclose(vector[window] @ weights, goal, rtol=1e-12, atol=1e-8):
                raise ValueError("Mass target missed")
    for v in parts.values():
        if not np.isfinite(v).all() or np.min(v) < 0:
            raise ValueError("Bad concentration")
    return parts


def forecast(water, archive, d, alternative=None):
    if replay.digest(archive) != b.prior.ARCHIVE:
        raise ValueError("Unknown observation input")
    inputs = b.load(water, d)
    issue, clock, flow, base = inputs
    t, y, _ = b.pairs(archive, issue - 7 * b.DAY, issue)
    raw, clips = b.forecast(inputs, t, y)
    if clips["wake"] > 0:
        raise ValueError("Clipped depth forecast")
    ix = clock > issue
    signals = (
        decompose(base[ix], raw["wake"].mean(axis=1), flow[ix])
        if alternative is None
        else alternative(base[ix], raw["wake"], flow[ix])
    )
    positive = np.maximum(flow[ix].astype(float), 0)
    requested = {"both": base[ix], **signals}
    loads = {k: float(positive @ v * 300 / 1000) for k, v in requested.items()}
    return ix, base, signals, loads


def run(water, archive, out, d, alternative=None):
    ix, base, signals, loads = forecast(water, archive, d, alternative)
    modes = tuple(signals)
    label = "incoming" if alternative is None else "depth"

    def replacement(field, g, w, times, sections, inputs, *, first=0, checks=()):
        src, _, trial = inputs
        (node,) = src.boundary
        actual = src.boundary[node]
        np.testing.assert_array_equal(actual, base)
        actual[ix] = signals[trial.mode]
        np.testing.assert_array_equal(actual[~ix], base[~ix])
        return CARRY(field, g, w, times, sections, inputs, first=first, checks=checks)

    with patch.object(replay, "MODES", modes), patch.object(oq, "carry", replacement):
        replay.replay(water, out, d, modes)
    (out / f"{d}-{label}.json").write_text(json.dumps(loads, indent=2) + "\n")


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), sys.argv[4])
