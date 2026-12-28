"""Use existing historical spins, stations, gauge units and fitted restarts."""

import json
import sys
from pathlib import Path

import numpy as np
from fdmr_plugins.salinity import from_conductance
from holland import Holland
from rebuild import BASE, qd, receipt, water_check
from replay import setup, stations
from warm import load

HERE = Path(__file__).resolve().parent
RIVER = ["control", "neutral", "divided", "connect", "divided_low", "connect_low"]
MARSH = ["control", "neutral", "fill", "higher", "lower", "two_m"]


class Passage:
    """Loads crossing the south ends of 117 and 115 toward nodes 99 and 97."""

    def __init__(self, tr, g):
        self.idx = [g.channel_ids.index(j) for j in [117, 115]]
        self.nodes = [g.node_ids.index(t) for t in [99, 97]]
        self.flow = np.zeros((2, 4))
        self.orig = tr.step
        self.tr = tr
        tr.step = self.step
        self.series = []

    def step(self, water):
        tr = self.tr
        special = tr.split
        if special is not None:
            self.ports = special.ports
            self.cells = special.cells
        self.split = special
        tr.split = self
        n = self.orig(water)
        if special is not None:
            special.ports = self.ports
        tr.split = special
        mean = tr.node_concentration_time[self.nodes] / water.dt
        self.series.append(np.c_[self.flow, mean].ravel())
        self.flow.fill(0.0)
        return n

    def route(self, rate, flow, total, face, mixed, dt):
        for j, (k, node) in enumerate(zip(self.idx, self.nodes)):
            ends = [k]
            new = getattr(self.tr.net, "parent_ports", None)
            if new is not None and j == 0:
                ends.append(len(self.tr.net.n) - 1)
            for e in ends:
                assert self.tr.net.end_node[e] == node
                amount = flow[e] * dt
                if amount > 0:
                    self.flow[j, 0] += amount
                    self.flow[j, 1] += amount * face[e]
                else:
                    self.flow[j, 2] -= amount
                    self.flow[j, 3] -= amount * mixed[node]
        if self.split is not None:
            self.split.ports = self.ports
            self.split.route(rate, flow, total, face, mixed, dt)


def run(case, area, arm):
    state = load(case)
    water, src, g, issue, last, tr, clock, given, held, *_ = state
    water_check(water, receipt(case))
    setup(case, area, state, False)
    obs = stations(area, case, g, given, held)
    if area == "river":
        if arm != "control":
            level = 1.0 if arm.endswith("_low") else 1.7
            Holland(tr, g, arm.split("_")[0], level)
        watch = Passage(tr, g)
    else:
        from marsh import Marsh

        watch = Marsh(tr, g, arm, case, issue, water)
    minimum = float("inf")

    def guard(i, tr, *args):
        nonlocal minimum
        assert np.isfinite(tr.c).all()
        minimum = min(minimum, float(np.min(tr.c)))

    rr, y, _, check = qd.run(
        water, src, g, issue, last, obs, every=3, start=tr, tally=guard
    )
    if area == "marsh":
        for j in range(2):
            y[:, j] = from_conductance(y[:, j])
    goal = np.load(BASE / (case + "-adaptive.npz"))[area]
    assert np.array_equal(clock[rr], np.load(BASE / (case + "-" + area + ".npz"))["t"])
    if arm == "control":
        np.testing.assert_array_equal(y, goal)
    deviation = float(np.max(abs(y - goal)))
    if arm == "neutral":
        assert deviation < 1e-5, deviation
    residual = abs(check["unaccounted"]) / check["mass_start"]
    assert residual < 1.0e-6 and minimum >= 0 and np.isfinite(y).all()
    water_check(water, receipt(case))
    rec = {
        "minimum": minimum,
        "relative_budget": residual,
        "max_change": deviation,
        "substeps": int(check["substeps_most"]),
    }
    if area == "marsh":
        rec.update(watch.results())
    tag = case + "-" + area + "-" + arm
    Path(tag + ".json").write_text(json.dumps(rec, allow_nan=False))
    np.savez(tag + ".npz", y=y, series=np.array(watch.series))
    print(tag, residual, deviation)


if __name__ == "__main__":
    for name in sys.argv[3:]:
        run(sys.argv[1], sys.argv[2], name)
