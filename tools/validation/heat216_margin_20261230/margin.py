"""A finite-volume shoreline store used only at a hypothetical measurement point."""

import numpy as np
from fdmr_plugins.river_routing import heat

DT = 900
TIDE = 745 * 60
CLOCKS = np.array([0.5, 2.0, 8.0]) * TIDE
NAMES = ("margin", "passive", "spectrum")


def bank(channel, held, depth, weather, clocks=CLOCKS):
    """Depth includes issue. All later times are the end of consecutive steps.

    Heat is accounted in equivalent degree-metres. Multiply by volumetric
    heat capacity to obtain J per square metre for the notional columns.
    """
    if len(channel) + 1 != len(depth) or len(channel) != len(weather):
        raise ValueError("Mismatched water and weather clocks")
    if min(depth) <= 0 or not np.isfinite(depth).all() or min(clocks) <= 0:
        raise ValueError("Missing or dry comparison section")
    rate = -np.expm1(-DT / clocks)
    state = np.full(len(clocks), held, dtype=float)
    result = np.empty((len(channel), len(clocks)))
    passive = np.empty_like(channel, dtype=float)
    previous = held
    budget = np.zeros((5, len(clocks)))
    gross = np.zeros(len(clocks))
    step_error = np.zeros(len(clocks))
    rise = loss = 0.0
    for i, bulk in enumerate(channel):
        old, new = depth[i : i + 2] / 2
        fill = max(0.0, new - old)
        drain = max(0.0, old - new)
        rise += fill
        loss += drain
        old_heat = old * state
        heat_in = bulk * fill
        heat_out = state * drain
        mixed = (old_heat + heat_in - heat_out) / new
        flux = heat.net_flux(mixed, *weather[i])
        absorbed = flux * DT / heat.RHO_CP
        after = mixed + absorbed / new
        exchange = (bulk - after) * rate
        state = after + exchange
        result[i] = state
        budget[0] += heat_in
        budget[1] -= heat_out
        budget[2] += absorbed
        budget[3] += exchange * new
        balance = heat_in - heat_out + absorbed + exchange * new
        gross += abs(heat_in) + abs(heat_out) + abs(absorbed) + abs(exchange * new)
        step_error = np.maximum(step_error, abs(new * state - old_heat - balance))
        previous = previous + (bulk - previous) * rate[0]
        passive[i] = previous

    budget[4] = state * depth[-1] / 2 - held * depth[0] / 2
    energy_error = abs(budget[:4].sum(axis=0) - budget[4]) / np.maximum(1.0, gross)
    water_error = abs(rise - loss - (depth[-1] - depth[0]) / 2) / max(1.0, rise + loss)
    residual = max(
        float(water_error), float(np.max(energy_error)), float(np.max(step_error))
    )
    if not np.isfinite(result).all() or residual > 1e-7:
        raise ValueError("Unbalanced marginal column")
    return (
        passive,
        result,
        {
            "fill_m": float(rise),
            "drain_m": float(loss),
            "budget_C_m": budget.tolist(),
            "water_error": float(water_error),
            "heat_error": float(np.max(energy_error)),
            "worst_step_C_m": float(np.max(step_error)),
        },
    )


def predict(features):
    low, high = np.percentile(features["past_volume"], [5, 95])
    share = float(1 - low / high)
    assert 0 <= share < 1
    y = features["pair"]
    passive, edge, info = bank(
        y, features["held"], features["depth"], features["weather"]
    )
    raw = {"margin": edge[:, 0], "passive": passive, "spectrum": edge.mean(axis=1)}
    return {k: y + share * (values - y) for k, values in raw.items()}, {
        **info,
        "share": share,
    }
