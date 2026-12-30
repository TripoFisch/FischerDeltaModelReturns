"""Route a remote temperature increment through two exchange volumes before applying it."""

import numpy as np
from changecross import replace_trend
from terms import trailing
from thermal_point import DAY, PAST, STEP
from trial import Experiment, Forecast

MODES = ["dual", "delayed", "local_rate"]


def cascade(changes, rates):
    # Each quarter's increment enters the first store before that quarter's release.
    # Rates are step / mean total travel time. Each store's turnover is twice as fast.
    one = two = 0.0
    out = np.zeros_like(changes, dtype=float)
    density = 2 * np.asarray(rates, float)
    for i, (x, t, r) in enumerate(zip(changes, density, np.exp(-density), strict=True)):
        first = one + x
        start = first + two
        one = r * first
        two = r * (two + t * first)
        out[i] = start - one - two
    assert abs(changes.sum() - out.sum() - one - two) < 1e-8
    return out


def corrected(f):
    d = np.median(f.increments, axis=0)
    local = f.state.reach
    rate = (
        STEP
        * trailing(np.abs(local.end_flow_m3_s).mean(axis=1))[PAST + 1 :]
        / (DAY * local.volume_m3[PAST + 1 :])
    )
    tide = cascade(d, np.full(len(d), STEP / (12.4206 * 3600)))
    through = cascade(d, rate)
    return np.array(
        [replace_trend(f, v) for v in (0.5 * (d + tide), tide, 0.5 * (d + through))]
    )


def predictions(s):
    mean = 0.5 * (corrected(s.regional) + corrected(s.difference))
    return {k: Forecast(v, s.matched) for k, v in zip(MODES, mean, strict=True)}


STUDY = Experiment("changetanks", MODES, predictions)
if __name__ == "__main__":
    from history_lock import run

    run([STUDY])
