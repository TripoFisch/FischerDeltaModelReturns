"""Explicit station observation operators; existing three-tuples stay legacy.

A channel station is (name, channel, distance_m[, operator]). A pool station
is (name, "pool", pool_index[, "pool_mean"]). Configuration must choose an
operator explicitly to change sampling. These definitions do not establish
which model representation an actual instrument measures.
"""
from __future__ import annotations

import math
import operator as indexing

CHANNEL_OPERATORS = ("legacy", "channel_cell", "junction")


def channel_location(net, channel, distance, operator):
    if operator not in CHANNEL_OPERATORS:
        raise ValueError(f"unknown channel observation operator {operator!r}")
    try:
        c = indexing.index(channel)
    except TypeError as error:
        raise ValueError("channel observation requires an integer channel index") from error
    if not 0 <= c < len(net.n):
        raise ValueError("channel observation index is outside the network")
    x, length = float(distance), float(net.length[c])
    if not math.isfinite(x) or not 0 <= x <= length:
        raise ValueError("explicit observation distance must lie within its channel")
    if operator == "junction" and x not in (0., length):
        raise ValueError("junction observation requires an exact channel endpoint")
    return c, x


def station(point, net):
    """Validate one specification, preserving a legacy three-tuple unchanged."""
    if len(point) not in (3, 4):
        raise ValueError("station needs name, channel/pool, distance/index and optional operator")
    if len(point) == 3:
        return tuple(point)
    name, channel, distance, mode = point
    if channel == "pool":
        if mode != "pool_mean":
            raise ValueError("explicit pool station requires pool_mean operator")
        try:
            pool = indexing.index(distance)
        except TypeError as error:
            raise ValueError("pool observation requires an integer pool index") from error
        if not 0 <= pool < net.pools:
            raise ValueError("pool observation index is outside the network")
        return name, channel, pool, mode
    channel, distance = channel_location(net, channel, distance, mode)
    return name, channel, distance, mode


def sample(tr, point):
    """Read a previously validated station, with the same operator for all uses."""
    if point[1] == "pool":
        if len(point) == 4:
            station(point, tr.net)
        return float(tr.cp[point[2]])
    return tr.at(point[1], point[2], operator=point[3] if len(point) == 4 else "legacy")
