"""Apply geometry-derived routing to a single four-port junction."""

import os, sys, json
from pathlib import Path
import numpy as np
from unittest.mock import patch
import branch_front as replay
from sherman import HERE, SCR, save
from wake import PORTS

ANGLES = ("nearby", "bend", "reach", "project")
LAG = ("memory", "slack", "travel")
MAP = ("mapped", "uniform", "coarse")
DIRECTION = dict(nearby=100, bend=400, reach=1000)
POLICIES = ("mixed", *ANGLES, *LAG, *MAP)


def feasible(values, t, src, dst):
    i, j = src
    a, b = dst
    qa, qb = -values[a], -values[b]
    f = values[i] / (values[i] + values[j])
    return min(qa * (1 - f), qb * f), -min(qa * f, qb * (1 - f))


def centered(values, area, dt, step, link=400):
    """Backward launch velocity and the recent signed flow, using no later water."""
    u = values / area
    speed2 = (u * u).cumsum(axis=0)
    # Trailing three hours. A zero-speed limit admits no new information.
    speed = np.sqrt(
        np.maximum(
            0, (speed2[step] - speed2[max(0, step - 36)]) / max(1, min(36, step))
        )
    )
    tau = link / np.maximum(speed, 1e-6)
    return np.minimum(36, np.maximum(1, np.ceil(tau / dt))).astype(int)


def weights(c, arm):
    with np.load(SCR / (c + "-fork.npz")) as f:
        q, area, dt, record = f["q"], f["area"], int(f["dt"]), f["record"]
    assert np.isfinite(area).all() and np.min(area) > 0
    numbers = json.loads((HERE / "tangents.json").read_text())
    d = DIRECTION.get(arm, 400)
    v = np.array([numbers[str(k)][str(d)] for k in PORTS])
    if arm in MAP:
        with np.load(SCR / (c + "-" + arm + "-weights.npz")) as f:
            np.testing.assert_array_equal(f["record"], record)
            raw = f["rows"][:, 0]
    carry = np.zeros(len(q))
    for ix, t in enumerate(record):
        x = q[t]
        entering = np.flatnonzero(x > 1e-8)
        leaving = np.flatnonzero(x < -1e-8)
        i, j = entering
        a, b = leaving
        hi, lo = feasible(x, t, entering, leaving)
        if arm in MAP:
            size = raw[ix] * (-x[a])
            assert lo - 1e-5 <= size <= hi + 1e-5
        elif arm == "mixed":
            size = 0.0
        else:
            # Compare summed direction cosines for direct and crossed
            # assignments. Values near zero keep the mixed solution.
            u = x / area[t]
            w = abs(x * u) if arm == "project" else np.ones(len(x))
            cost = ((w[j] * v[j] - w[i] * v[i]) @ (v[a] - v[b])) / (2 * (w[j] + w[i]))
            if arm in LAG:
                count = centered(q, area, dt, t)
                if (t < count).any():
                    continue
                ratio = []
                for k, m in enumerate(count):
                    history = q[t - m : t, k]
                    if arm == "slack":
                        r = min(1.0, abs(x[k]) / (1e-9 + np.mean(abs(history))))
                    elif arm == "memory":
                        r = float(
                            np.clip(
                                x[k] * history.mean() / (1e-9 + np.mean(history**2)),
                                0.0,
                                1.0,
                            )
                        )
                    else:
                        r = float(x[k] * history[0] > 0)
                    ratio.append(r)
                cost *= min(ratio)
            assert abs(cost) <= 1.0 + 1e-9
            size = cost * hi if cost > 0 else -cost * lo
        carry[t] = min(hi, max(lo, size))
    return q, carry


class Mapped(replay.Shoreline):
    def __init__(self, tr, g, _):
        super().__init__(tr, g, 0.0)
        self.idx = [
            list(self.ends).index(
                int(
                    np.flatnonzero(
                        (g.net.end_node == self.node)
                        & (
                            (np.arange(len(g.net.end_node)) % len(g.channel_ids))
                            == g.channel_ids.index(n)
                        )
                    ).item()
                )
            )
            for n in PORTS
        ]
        self.ports = self.ends[self.idx]
        self.q, self.carry = weights(self.case, self.arm)
        self.t = -1
        self.error = 0.0
        original = tr.step

        def track(w):
            self.t += 1
            return original(w)

        tr.step = track

    def route(self, rate, inflow, total, face, mixed, dt):
        if self.other is not None:
            self.other.route(rate, inflow, total, face, mixed, dt)
        self.count += 1
        values = inflow[self.ports]
        assert 0 <= self.t < len(self.carry)
        assert np.max(abs(values - self.q[self.t])) < 1e-8
        size = self.carry[self.t]
        if size == 0:
            return
        i, j = np.flatnonzero(values > 0)
        a, b = np.flatnonzero(values < 0)
        ci, cj = face[self.ports[[i, j]]]
        delta = size * (ci - cj)
        # Mass leaving the node is unchanged to the last rounding bit
        # of the two opposite increments. Both concentrations must be feasible.
        f = mixed[self.node]
        after = f + np.array([delta, -delta]) / (-values[[a, b]])
        self.error = max(
            self.error,
            float(after.max() - max(ci, cj)),
            float(min(ci, cj) - after.min()),
        )
        assert self.error < 1e-7
        rate[self.cells[self.idx[a]]] += delta
        rate[self.cells[self.idx[b]]] -= delta
        self.signed += delta * dt
        self.active += dt
        self.amount += abs(delta) * dt
        self.peak = max(self.peak, abs(size))


def run(c, arm):
    assert arm in POLICIES
    Mapped.case, Mapped.arm = c, arm
    objects = []

    def create(*a):
        obj = Mapped(*a)
        objects.append(obj)
        return obj

    with patch.dict(replay.ARMS, {arm: 0}), patch.object(replay, "Shoreline", create):
        replay.run(c, arm)
    obj = objects[0]
    rec = json.loads((HERE / f"{c}-{arm}-checks.json").read_bytes())
    assert obj.t + 1 == len(obj.q)
    if arm == "mixed":
        assert rec["peak_change"] == 0
    rec.update(overshoot=obj.error, peak_water=float(abs(obj.carry).max()))
    save(f"{c}-{arm}-checks.json", rec)


if __name__ == "__main__":
    case = sys.argv[1]
    os.chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / case)
    for name in sys.argv[2:]:
        run(case, name)
