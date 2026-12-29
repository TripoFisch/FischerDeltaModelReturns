"""Separate modelled surface exchange from same-day convective adjustment."""

import numpy as np
from hz_budget import CASES, start, step


def mix(x, z, fraction, rate):
    # Fresh water in this limited range cools toward its temperature
    # of maximum density. No salinity law or layers below 4 C assumed.
    eligible = (z < x - 1e-9) & (z > 4.0) & (x > 4.0)
    delta = np.where(eligible, rate * (x - z), 0.0)
    a = x - fraction * delta
    b = z + (1 - fraction) * delta
    changes = (a - x) * (1 - fraction) + (b - z) * fraction
    return a, b, eligible, float(abs(changes).max())


def solve(inlet, return_t, flow, forcing, name, rate=0.0, boost=False, n=4):
    # Three equal intervals per projected day. Each may have a distinct
    # imposed air temperature. Resolved and daily drives use identical dt.
    params = CASES[name]
    deep, upper, eq = start(inlet, return_t, flow, params)
    initial = np.column_stack([deep, upper])
    valid = (initial.min(1) >= 0.5) & (initial.max(1) <= 35) & (eq >= 0) & (eq <= 45)
    x = deep
    z = upper
    day = []
    samples = []
    count = []
    active = []
    max_budget = max_shift = 0.0
    dt = 1.0 / (3 * n)
    for j in range(14):
        leaving = np.zeros(len(inlet))
        calls = np.zeros_like(x, dtype=int)
        affected = np.zeros_like(x, dtype=int)
        for k in range(3):
            sky = eq + forcing[:, j, k]
            for _ in range(n):
                previous = np.column_stack([x, z, sky, inlet])
                if boost:
                    stronger = sky[:, None] < z
                    # Choosing one of two whole-system steps preserves a
                    # single volume flux between pools in every scenario.
                    fast = stronger.any(-1)
                    x0, z0, r0 = step(x, z, flow, inlet, sky, params, dt)
                    x1, z1, r1 = step(x, z, flow, inlet, sky, CASES["strong"], dt)
                    x = np.where(fast[:, None], x1, x0)
                    z = np.where(fast[:, None], z1, z0)
                    r = np.where(fast, r1, r0)
                    affected += fast[:, None]
                else:
                    x, z, r = step(x, z, flow, inlet, sky, params, dt)
                # The exported water preceded the adjustment of stored water.
                leaving += x[:, -1] * dt
                x, z, inverse, energy = mix(x, z, params[1], rate)
                calls += inverse
                now = np.column_stack([x, z])
                outside = max(
                    (previous.min(1) - now.min(1)).max(),
                    (now.max(1) - previous.max(1)).max(),
                )
                max_budget = max(max_budget, energy, float(abs(r).max()))
                max_shift = max(max_shift, float(outside))
        day.append(leaving)
        count.append(calls)
        samples.append(affected)
        active.append((leaving >= 0.5) & (leaving <= 35))
    mask = valid[:, None] & np.logical_and.accumulate(np.stack(active, axis=1), axis=1)
    assert max_budget <= 1e-9 and max_shift <= 1e-9
    return (
        np.stack(day, axis=1),
        mask,
        {
            "inversions": np.stack(count, axis=1),
            "strong": np.stack(samples, axis=1),
            "max_budget": max_budget,
            "max_over": max_shift,
            "dt_days": dt,
        },
    )


def drivers(met):
    d = met.mean(2)
    delta = d[:, 1:] - d[:, :1]
    baseline = np.repeat(delta[..., None], 3, axis=2)
    resolved = met[:, 1:] - d[:, 0, None, None]
    np.testing.assert_allclose(resolved.mean(2), delta, atol=1e-11, rtol=0)
    return {
        "daily": baseline,
        "cycle": resolved,
        "reverse": resolved[..., ::-1],
        "falling": np.minimum(baseline, 0),
        "neutral": baseline * 0.0,
        "recovery": np.minimum.accumulate(baseline.clip(max=0), axis=1),
    }
