"""Controlled split histories. Reversing flow and time gives the same known arrivals."""

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from fdmr_plugins import transport
from fdmr_plugins.transport import reach, state


def schedule(d, net, method, sign, before, p0, p1):
    lo, hi = (p0, p1) if sign == 1 else (p1, p0)
    if method == "published":
        share = np.array([lo, lo, hi])
        dt = 60
    elif method == "mean":
        share = np.full(3, (before * p0 + (60 - before) * p1) / 60)
        dt = 60
    else:
        # Time of the switch is second 60. All movement midpoints are integer
        # seconds strictly inside one of the two constant intervals.
        dt = 1
        share = np.where(np.arange(121) <= 60, lo, hi)
    q = sign * 10 * np.column_stack((np.ones(len(share)), share, 1 - share))
    assert np.allclose(q[:, 0], q[:, 1] + q[:, 2])
    w = state.State(
        0,
        dt,
        np.repeat(q[:, :, None], 2, axis=2),
        np.full(q.shape, 10000.0),
        *[np.empty((len(q), 0)) for _ in range(3)],
    )
    return reach.write(net, w, d, [], [])


def experiment():
    net = transport.Network(
        4, [0, 1, 1], [1, 2, 3], [1000.0] * 3, [0.0] * 3, boundary_nodes=[0, 2, 3]
    )
    rows = []
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        for shape, p0, p1 in [
            ("full", 1.0, 0.0),
            ("partial", 0.8, 0.2),
            ("steady", 0.5, 0.5),
        ]:
            for sign in (1, -1):
                for delay in [10, 30, 50]:
                    for method in ("published", "mean", "cut"):
                        lay = schedule(d, net, method, sign, delay, p0, p1)
                        start = 60 - sign * delay
                        for travel in (5, 20, 40, 55):
                            counts = []
                            for seed in (7, 23, 43):
                                e = reach.tracer(lay, d, 0, seed, 0.0)
                                e.set_time(start)
                                e.add_release(0, 1.0 - travel / 1000, start, 1.0, 1000)
                                move = e.step_to if sign == 1 else e.step_back_to
                                if method == "cut":
                                    move(60)
                                move(start + sign * 60)
                                ids, _ = e.parcels()
                                assert len(ids) == 1000 and set(ids) <= {1, 2}
                                assert abs(e.mass_in_water() - 1.0) < 1.0e-10
                                counts.append(list(ids).count(1))
                            rows.append(
                                {
                                    "shape": shape,
                                    "direction": sign,
                                    "switch": delay,
                                    "arrival": travel,
                                    "method": method,
                                    "expected": p0 if travel < delay else p1,
                                    "counts": counts,
                                }
                            )
    return rows


if __name__ == "__main__":
    Path(sys.argv[1]).write_text(
        json.dumps(experiment(), indent=1, allow_nan=False) + "\n"
    )
