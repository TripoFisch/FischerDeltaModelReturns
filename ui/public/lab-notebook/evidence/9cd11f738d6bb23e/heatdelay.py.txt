"""Trace a solar heating anomaly under column and through-flow loss rates."""

import numpy as np
from fdmr_plugins.river_routing.heat import RHO_CP
from sections import review
from tideflow import result, speed, trailing

MODES = ("exposed", "insulated", "flushed")


def lagged(sun, depth, leak):
    if not (np.min(depth) > 0 and np.min(leak) >= 0):
        raise ValueError("Nonphysical depth or turnover")
    flux = sun - trailing(sun)
    dose = 900 * flux / (RHO_CP * depth)
    factor = leak * 900
    retention = np.exp(-factor)
    share = np.divide(
        -np.expm1(-factor), factor, out=np.ones_like(factor), where=factor > 0
    )
    response = np.full(len(sun), np.nan)
    value = 0.0
    for i in range(95, len(sun)):
        value = retention[i] * value + share[i] * dose[i]
        response[i] = value
    return response


def effect(frame, name, *_):
    move = np.abs(speed(frame, name)) / frame.length
    slow = np.full_like(move, 1 / 86400)
    depth = frame.stage_volume / frame.area
    summary = {}
    values = {}
    for k, leak in zip(MODES, (move + slow, slow, move), strict=True):
        signal = lagged(frame.sun, depth, leak)
        values[k], summary[k] = result(frame, (signal,), solar=True)
    return values, summary


if __name__ == "__main__":
    review("heatdelay", MODES, effect)
