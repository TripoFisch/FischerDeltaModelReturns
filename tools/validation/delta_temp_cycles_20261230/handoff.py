"""Three ways to bridge a measured thermometer and an anchored temperature change."""

import sys
import numpy as np
from clock_scores import DT, HOUR, main


def apply(origin, lead, past, held, model, anchor, shifted, *, replay=None):
    assert origin - 25 * HOUR < min(past) <= max(past) <= origin
    assert lead[0] == DT and np.all(np.diff(lead) == DT)
    prior = np.array(
        [(past[s - DT] - anchor, past[s] - anchor) for s in past if s - DT in past]
    )
    age = (origin - max(past)) // DT
    weight = np.clip(1 - lead / (25 * HOUR), 0.0, 1.0)
    linear = shifted + weight * (held - shifted)
    rho = None
    if len(prior) >= 60 and (denom := prior[:, 0] @ prior[:, 0]) > 0:
        rho = float(np.clip((prior[:, 0] @ prior[:, 1]) / denom, 0.0, 1.0))
        branching = shifted + rho ** (lead // DT + age) * (held - shifted)
    else:
        branching = linear.copy()
    smooth = shifted + weight * (held - shifted[0])
    return dict(linear=linear, correlation=branching, increments=smooth), dict(
        pairs=len(prior), coefficient=rho
    )


if __name__ == "__main__":
    main(sys.argv, apply, 25)
