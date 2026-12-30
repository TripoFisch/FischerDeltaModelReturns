"""Attenuate donor changes and the local thermal anomaly separately."""

import numpy as np
from clockset import run
from phaseproof import solar_signals, solve
from scenes import transport

MODES = ("physical", "slow", "local", "both")


def component(frame, signal, clock, reference):
    n = len(frame.observed_clock)
    last = np.flatnonzero(frame.observed_clock == frame.last)[-1]
    solar, gain, _ = solve(frame, signal, clock.cutoff)
    anchor = frame.anchor + solar[n:] - solar[last] - frame.thermal
    corrected = max(gain, 1.0)

    def estimate(change, decay):
        trend = transport(frame.response**change, frame.steps)
        return frame.thermal + frame.damping**decay * (anchor + trend)

    np.testing.assert_allclose(estimate(1, 1), reference, atol=1e-10, rtol=0)
    return np.array(
        [
            reference,
            estimate(corrected, 1),
            estimate(1, corrected),
            estimate(corrected, corrected),
        ]
    ), gain


def effect(frame, name, clock, controls):
    z = solar_signals(frame, name)
    main, a = component(frame, z, clock, controls["joint"])
    near, b = component(frame, z[:, :2], clock, controls["volume"])
    return dict(zip(MODES, (main + near) * 0.5, strict=True)), {
        "motion": a,
        "volume": b,
    }


if __name__ == "__main__":
    run("splitlayer", MODES, effect)
