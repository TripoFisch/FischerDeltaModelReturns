"""Probe unaligned releases through the shared native tracer in a uniform channel."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from experiment import mean, reach, state, transport, write

SPAN = 2220
OFFSETS = (0, 1, 15, 29, 30, 31, 45, 59)
METHODS = ("published", "held", "limited", "cut", "integral")
LENGTH = 20000.0
T0 = 0


def series(v, dt):
    n = len(v)
    return state.State(
        T0,
        dt,
        np.tile((v * 10)[:, None, None], (1, 1, 2)),
        np.full((n, 1), LENGTH * 10),
        *[np.empty((n, 0)) for _ in range(3)],
    )


def emit(net, flow, d):
    return reach.write(net, series(flow, 1), d, [], [])


def path(start, end, step, direction):
    # Split at all report boundaries, then let the engine take its minute-sized moves.
    edges = [start, *range((start // step + 1) * step, end, step), end]
    calls = edges[1:] if direction == 1 else edges[-2::-1]
    return calls


def move(e, start, end, direction, calls):
    t = start if direction == 1 else end
    e.set_time(t)
    e.add_release(0, 0.5, t, 1.0, 1)
    for at in calls:
        if direction == 1:
            e.step_to(at)
        else:
            e.step_back_to(at)
    ids, x = e.parcels()
    assert list(ids) == [0] and abs(e.mass_in_water() - 1.0) < 1.0e-12
    return (x[0] - 0.5) * LENGTH


def experiment():
    net = transport.Network(2, [0], [1], [LENGTH], [0.0], boundary_nodes=[0, 1])
    t = np.arange(61)
    curves = {
        "steady": np.ones(61),
        "pulse": ((t >= 7) & (t <= 8)).astype(float),
        "jump": ((t >= 21) & (t <= 45)).astype(float),
        "reversal": np.where(t > 27, -0.5, 1.0),
        "smooth": np.sin(t * np.pi / 30),
        "oscillating": np.sin(t * np.pi / 3),
    }
    rows = []
    for shape, base in curves.items():
        for sign in (1, -1):
            v = sign * base
            source = np.r_[0.0, np.cumsum(v[1:]) * 60]
            for k in (1, 15):
                velocity = mean(v, k)
                seconds = k * 60
                x = np.arange(len(velocity) + 1) * seconds

                def distance(t, x=x, source=source, k=k):
                    return np.interp(t, x, source[::k])

                for method in METHODS:
                    with TemporaryDirectory() as temp:
                        d = Path(temp)
                        if method in ("published", "held", "limited"):
                            lay = write(net, series(v, 60), k, method, d)
                        for anchor in (0, 6, 13):
                            for offset in OFFSETS:
                                start = 60 * anchor + offset
                                end = start + SPAN
                                truth = np.interp(end, t * 60, source) - np.interp(
                                    start, t * 60, source
                                )
                                coarse = distance(end) - distance(start)
                                if method == "integral":
                                    # All moves last 60 s. Their midpoints coincide in either order.
                                    sec = np.arange(3601)
                                    vel = (distance(sec + 30) - distance(sec - 30)) / 60
                                    if anchor == offset == 0:
                                        lay = emit(net, vel, d)
                                for direction in (1, -1):
                                    if method == "cut":
                                        calls = path(start, end, seconds, direction)
                                        now = start if direction == 1 else end
                                        # Encode only the flux lookups needed at each move's true
                                        # midpoint. This is an oracle for an event-aware reader.
                                        field = np.full(3601, np.nan)
                                        for z in calls:
                                            while now != z:
                                                target = now + direction * min(
                                                    abs(z - now), 60
                                                )
                                                a, b = sorted([now, target])
                                                val = velocity[a // seconds]
                                                lo, hi = (a + b) // 2, (a + b + 1) // 2
                                                assert b <= (a // seconds + 1) * seconds
                                                assert np.isnan(
                                                    field[lo : hi + 1]
                                                ).all()
                                                field[lo : hi + 1] = val
                                                now = target
                                        lay = emit(net, np.nan_to_num(field), d)
                                    else:
                                        calls = [end if direction == 1 else start]
                                    e = reach.tracer(lay, d, T0, 7, 0.0)
                                    got = move(e, start, end, direction, calls)
                                    rows.append(
                                        {
                                            "shape": shape,
                                            "sign": sign,
                                            "direction": direction,
                                            "anchor": anchor,
                                            "offset": offset,
                                            "minutes": k,
                                            "method": method,
                                            "m": got,
                                            "truth": float(truth * direction),
                                            "coarse": float(coarse * direction),
                                        }
                                    )
    return rows


if __name__ == "__main__":
    rows = experiment()
    Path(sys.argv[1]).write_text(
        json.dumps(rows, separators=(",", ":"), allow_nan=False) + "\n"
    )
    print(len(rows), "offset paths")
