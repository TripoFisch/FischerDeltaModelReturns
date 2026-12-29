"""Test lag, bypass and temporary storage responses across two river reaches."""

import numpy as np

METHODS = ["fixed", "fitted", "speed", "soft", "bypass", "store1", "store3"]


def lag(incoming, params, method):
    """Delay the water itself so a change of travel time creates no volume."""
    weights = np.array(params["fitted_weights"])
    if method in ("fixed", "speed"):
        transit = np.full_like(incoming, params["length_m"] / 1.2 / 86400)
        if method == "speed":
            relative = np.maximum(incoming / params["ordinary"], 0.1)
            transit = np.clip(params["days"] * relative ** (-0.4), 0, 4)
        bins = np.arange(len(incoming)) + transit
        index = np.floor(bins).astype(int)
        fraction = bins - index
        delivered = np.zeros(len(incoming) + 5)
        np.add.at(delivered, index, (1 - fraction) * incoming)
        np.add.at(delivered, index + 1, fraction * incoming)
    else:
        delivered = np.convolve(incoming, weights)
    assert np.isclose(delivered.sum(), incoming.sum())
    return delivered


def channel(pred, prior, last, coeff, method):
    # The intervening 20 h are approximated with the latest upstream flow.
    # Use earlier observed means for the water already travelling to the next site.
    water = np.r_[prior[-7:], last, pred]
    translated = lag(water, coeff, method)
    q = np.maximum(0, translated[: len(water)] + coeff["offset"])
    side = np.zeros_like(q)
    if method == "soft":
        # Smooth excess above the historical high-flow scale.
        cap = coeff["cap"]
        bounded = q / (1 + (q / cap) ** 6) ** (1 / 6)
        side = q - bounded
    if method in ("bypass", "store1", "store3"):
        side = coeff["overflow_fraction"] * np.maximum(q - coeff["pivot"], 0)
    held = 0
    initial = 0
    returned = np.zeros_like(q)
    for i, diverted in enumerate(side):
        if i == 8:
            initial = held
        if method not in ("store1", "store3"):
            continue
        tau = int(method[-1])
        # Alternative limiting case: temporary bank storage instead of permanent
        # export. Never return water while the channel still exceeds the pivot.
        release = min(held * (-np.expm1(-1 / tau)), max(coeff["pivot"] - q[i], 0))
        held += diverted - release
        returned[i] = release
    outgoing = q - side + returned
    through = np.s_[8:]
    removed = side[through].sum() if method not in ("store1", "store3") else 0.0
    assert np.isclose(
        initial + q[through].sum(), outgoing[through].sum() + removed + held
    )
    assert np.all(outgoing >= 0)
    volume = {
        "in_after_offset": q[through].sum(),
        "passed": outgoing[through].sum(),
        "diverted": side[through].sum(),
        "returned": returned[through].sum(),
        "left_reach": removed,
        "initial": initial,
        "final": held,
    }
    return outgoing[through], {k: float(v * 0.0864) for k, v in volume.items()}


def chain(bend, h, x, fit, method):
    q = [bend]
    ledger = {}
    for i, name in enumerate(["COL", "WLK"]):
        discharge, ledger[name] = channel(
            q[-1], h[:, 5 + i], x[5 + i], fit["routes"][name], method
        )
        q.append(discharge)
    return np.stack(q, axis=1), ledger
