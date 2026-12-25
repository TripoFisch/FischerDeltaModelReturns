"""Sensitivity of the accepted gate repairs to interior levels and outlet geometry."""

import sys
from bisect import bisect_right
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mississippi as m
import zeeland as z
from support import save


def measured_head(rule, points):
    # Section 6.2 of RWS SR101. Use the last synchronous measured pair
    # available before the hydraulic step, at most ten minutes old.
    outside, inside = [
        dict(points(s, "water_level")) for s in (z.EXTERIOR, z.INTERIOR[0])
    ]
    shared = sorted(outside.keys() & inside.keys())
    original = rule.settings

    def update(t, node_z, levels, gate):
        if rule.shut:
            j = bisect_right(shared, t - 1) - 1
            h = list(node_z)
            if j >= 0 and t - shared[j] <= 600:
                h[gate.from_node] = inside[shared[j]]
                h[gate.to_node] = outside[shared[j]]
            else:
                # A missing sensor pair cannot establish a favourable head.
                h[gate.from_node] = h[gate.to_node]
            return original(t, h, levels, gate)
        return original(t, node_z, levels, gate)

    rule.settings = update
    return rule


def dutch():
    out = {}
    for kind in ("stage", "warning"):
        d = z.run("pia", kind, feedback=measured_head)
        out[kind] = d
        assert z.INTERIOR[0] not in d
        print(
            kind,
            d["last_closed"],
            d["closures"],
            [round(d[k]["rmse"] * 100, 2) for k in z.INTERIOR[1:]],
            flush=True,
        )
    save("reopening", out)


def louisiana():
    # Vary only how quickly a measured profile tapers back to the regional
    # section. Uniform extrapolation is an end-member stress test.
    out = {}
    for key, weight in [
        ("local", lambda x: x**2),
        ("broad", np.sqrt),
        ("uniform", lambda x: 1.0),
    ]:
        d = m.network(8, True, shape_weight=weight)
        out[key] = d
        print(key, [round(d[k]["rmse"]) for k in m.RIVERS[-2:]], flush=True)
    save("outlets", out)


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        {"dutch": dutch, "louisiana": louisiana}[arg]()
