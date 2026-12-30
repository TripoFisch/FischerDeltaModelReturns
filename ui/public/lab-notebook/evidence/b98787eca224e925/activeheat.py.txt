"""Change only the response time using measured pre-issue solar sensitivity."""

import numpy as np
from clockset import run
from phaseproof import solar_signals, solve
from scenes import transport

MODES = ("sensitive", "shallow", "dim")


def exposure(frame, fast, gain):
    if not np.isfinite(gain) or gain < 0:
        raise ValueError("Invalid solar response gain")
    change = transport(frame.response**gain, frame.steps)
    return frame.thermal + frame.damping**gain * (
        frame.anchor + fast + change - frame.thermal
    )


def effect(frame, name, clock, controls):
    response = solve(frame, solar_signals(frame, name), clock.cutoff)
    if response is None:
        return dict.fromkeys(MODES, controls["joint"]), {"fallback": True}
    z, g, n = response
    last = np.flatnonzero(frame.observed_clock == frame.last)[-1]
    fast = z[672:] - z[last]
    np.testing.assert_allclose(
        exposure(frame, fast, 1), controls["joint"], atol=1e-10, rtol=0
    )
    proposed = {}
    for m, r in zip(MODES, (g, max(g, 1), min(g, 1)), strict=True):
        proposed[m] = exposure(frame, fast, r)
    return proposed, {"gain": g, "bins": n}


if __name__ == "__main__":
    run("activeheat", MODES, effect)
