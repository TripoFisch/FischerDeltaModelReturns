"""Locate large corrections and screen only by hydraulic regime and topology."""
import json
from pathlib import Path
import sys

import numpy as np
from reach_storage import solve
from shear import G
from storage_replay import hydraulic, evaluate


def screen(net, q, filling):
    depth = net["area"] / net["width"]
    speed = (abs(q) + abs(filling) / 2).max(axis=0) / net["area"]
    peak = speed / np.sqrt(G * depth)
    valid = (net["codes"] >= 0) & (peak < 1)
    touched = np.zeros(len(net["boundary"]), dtype=bool)
    u, v = net["start"], net["end"]
    touched[u[~valid]] = True
    touched[v[~valid]] = True
    return peak, valid, valid & ~touched[u] & ~touched[v]


class Trace:
    def __init__(self):
        self.peak = -1.
        self.steps = 0

    def __call__(self, i, h):
        node = abs(h).argmax()
        value = abs(h[node])
        self.steps += int(value > .1)
        if value > self.peak:
            self.peak = float(value)
            self.index = int(node)
            self.when = i

    def detail(self, net, fr, mask, n):
        ids = np.flatnonzero((net["start"] == self.index) | (net["end"] == self.index))
        channels = [dict(id=int(net["codes"][j]), length_m=float(net["length"][j]),
                         area_m2=float(net["area"][j]), width_m=float(net["width"][j]),
                         fr=float(fr[j]), active=bool(mask[j])) for j in ids]
        return {"peak_m": self.peak, "step": self.when, "node_index": self.index,
                "over_10cm": self.steps, "steps": n, "neighbors": channels}


def replay(day):
    inputs = hydraulic(day)
    net, q, picks, filling, _ = inputs
    fr, direct, adjacent = screen(net, q, filling)
    out, checks = {}, {}
    out["identity"], checks["identity"] = solve(*inputs, "lumped", False)
    for kind in ("distributed", "dynamic"):
        for scope, mask in [("all", np.ones_like(direct)), ("direct", direct), ("adjacent", adjacent)]:
            for memory in (False, True):
                name = kind + "_" + scope + ("_memory" if memory else "")
                trace = Trace()
                out[name], checks[name] = solve(*inputs, kind, memory, allowed=mask, track=trace)
                checks[name]["counts"] = trace.detail(net, fr, mask, len(q) - 1)
                checks[name]["excluded"] = int((~mask).sum())
    return evaluate(day, net, out, checks)


if __name__ == "__main__":
    for d in sys.argv[2:]:
        item = replay(d)
        (Path(sys.argv[1]) / (d + ".json")).write_text(json.dumps(item, indent=1, allow_nan=False) + "\n")
        print(d, [(n, round(c["peak_m"], 4), c["excluded"], c["counts"]["over_10cm"])
                  for n, c in item["checks"].items() if n != "identity" and "memory" not in n], flush=True)
