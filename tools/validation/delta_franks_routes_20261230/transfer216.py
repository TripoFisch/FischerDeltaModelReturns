"""Bound plume steering with a volume-preserving exchange of simultaneous donors."""

import json
import sys
from contextlib import contextmanager
from functools import partial
from pathlib import Path
from unittest.mock import patch

import node
import numpy as np
from node216 import Mouth
from paths import run
from replay import DATES

CASES = ("partial", "through", "opposite", "clear", "muddy", "short", "long")
SECOND = ("short", "long")
LABELS = ("264", "265", "268", "pool")


def strength():
    """Contrast of the deep routes' directness, without using station scores."""
    ref = Path(__file__).resolve().parents[1] / "delta_franks_arms_20261230/access.json"
    terrain = json.loads(ref.read_text())

    def direct(path):
        return path["chord_m"] / path["length_m"]

    values = []
    for key in ("mapped", "terrain"):
        row = terrain[key][0]
        assert row["distance_m"] == 100
        values.append(1 - direct(row["264-265"]) / direct(row["265-268"]))
    assert 0 < values[0] < 1 and values[0] == values[1]
    return values[0]


PARTIAL = strength()


def swap(q, c, total, case):
    """Positive q enters node. Return a signed volume rate into the first receiver.

    Two donors i,k and two receivers j,l define a rectangle. Add z on i->j
    and k->l and subtract z on i->l and k->j. External parcels do not move.
    """
    src = [i for i, x in enumerate(q) if x > 0]
    dst = [i for i, x in enumerate(q) if x < 0]
    if len(src) != 2 or len(dst) != 2 or total <= 1.0e-9:
        return None
    i, k = src
    j, l = dst
    if case in ("clear", "muddy"):
        # 264 has index zero and must be the first receiver.
        steer = np.sign(c[i] - c[k]) * (1 if case == "muddy" else -1) if j == 0 else 0
    else:
        if case not in CASES:
            raise ValueError("Unregistered case")

        def same(a, b):
            if case in SECOND:
                return int(abs(a - b) == 2)
            return int(a + b == 3)

        steer = same(i, j) - same(i, l)
        if case in ("opposite", "long"):
            steer *= -1
        if case == "partial":
            steer *= PARTIAL
    # Range restricted by both cells from which the water is taken.
    plus = min(-q[i] * q[l], -q[k] * q[j]) / total
    minus = min(-q[i] * q[j], -q[k] * q[l]) / total
    z = steer * (plus if steer >= 0 else minus)
    assert -minus <= z <= plus
    return i, k, j, l, z


class Route(node.Audit):
    """Retain the ordinary ledger at 102 while steering at 216 only."""

    def __init__(self, g, clock, issue, mode):
        super().__init__(g, clock, issue)
        self.local = Mouth(g, clock, issue)
        self.cells = g.net.end_cell[self.local.ix]
        assert len(set(self.cells)) == 3
        self.mode = mode
        self.log = {
            "seconds": 0.0,
            "two_pairs_s": 0.0,
            "pool_export_blocked_s": 0.0,
            "swapped_s": 0.0,
            "swapped_m3": 0.0,
            "absolute_kg": 0.0,
            "delta_kg_by_port": [0.0] * 4,
            "mixed_kg_to264": 0.0,
            "water_m3_to264": 0.0,
            "eligible_to264_m3": 0.0,
            "maximum_residual_g_s": 0.0,
            "minimum_mg_l": float("inf"),
            "maximum_mg_l": 0.0,
            "directions": {},
        }

    def run(self, tr, w, original):
        """Separate pool mass settlement after the hydraulic step, preserving exports."""
        self.correction = 0.0
        n = super().run(tr, w, original)
        if self.mode in SECOND:
            p = self.local.p
            stock = tr.vp[p] * tr.cp[p]
            if not stock > 0 or not stock + self.correction >= 0:
                raise ValueError("Invalid pool stock")
            if self.correction:
                tr.cp[p] += self.correction / tr.vp[p]
                self.stock[self.rec, 1] = tr.vp[p] * tr.cp[p] / 1000.0
            self.log["max_pool_fraction"] = max(
                self.log.get("max_pool_fraction", 0.0), abs(self.correction) / stock
            )
        return n

    def route(self, rate, flow, total, face, mixed, dt):
        super().route(rate, flow, total, face, mixed, dt)
        a = self.local
        q = [*flow[a.ix], -self.w.opening_flow[a.openings[a.which]]]
        c = [*face[a.ix], self.tr.cp[a.p]]
        base = float(mixed[a.j])
        row = self.log
        row["seconds"] += dt
        water = max(0.0, -q[0]) * dt
        row["water_m3_to264"] += water
        row["mixed_kg_to264"] += water * base / 1000
        pair = swap(q, c, total[a.j], self.mode)
        if pair is None:
            return
        i, k, j, l, z = pair
        row["two_pairs_s"] += dt
        # Pool delivery reads the node value after channel gains were applied.
        # Skip this route if a simultaneous export would also use that value.
        if (
            self.mode not in SECOND
            and l == 3
            and node.outside(self.w, a.j, "node_")[1] > 0.0
        ):
            row["pool_export_blocked_s"] += dt
            return
        row["eligible_to264_m3"] += water
        direction = f"{LABELS[i]} and {LABELS[k]} to {LABELS[j]} and {LABELS[l]}"
        part = row["directions"].setdefault(
            direction,
            {"seconds": 0.0, "swapped_m3": 0.0, "delta_kg_first_receiver": 0.0},
        )
        part["seconds"] += dt
        if z == 0:
            return
        d = z * (c[i] - c[k])
        part["swapped_m3"] += abs(z) * dt
        part["delta_kg_first_receiver"] += d * dt / 1000
        row["swapped_s"] += dt
        row["swapped_m3"] += abs(z) * dt
        row["absolute_kg"] += abs(d) * dt / 1000
        residual = 0.0
        for receiver, change in ((j, d), (l, -d)):
            value = base + change / (-q[receiver])
            if not np.isfinite(value) or value < -1.0e-10:
                raise ValueError("Invalid parcel")
            row["minimum_mg_l"] = min(row["minimum_mg_l"], value)
            row["maximum_mg_l"] = max(row["maximum_mg_l"], value)
            row["delta_kg_by_port"][receiver] += change * dt / 1000
            if receiver == 3 and self.mode in SECOND:
                before = self.correction
                self.correction += change * dt
                residual += (self.correction - before) / dt
            elif receiver == 3:
                mixed[a.j] = value
                residual += (-q[receiver]) * (value - base)
            else:
                cell = self.cells[receiver]
                before = rate[cell]
                rate[cell] += change
                residual += rate[cell] - before
        row["maximum_residual_g_s"] = max(row["maximum_residual_g_s"], abs(residual))

    def report(self):
        row = self.log
        if row["swapped_s"] == 0:
            row["minimum_mg_l"] = row["maximum_mg_l"] = None
        assert abs(sum(row["delta_kg_by_port"])) < 1.0e-7
        assert row["maximum_residual_g_s"] < 1.0e-8
        return dict(row, case=self.mode, ports=LABELS, partial_strength=PARTIAL)


@contextmanager
def observe(g, clock, issue, out, date, mode):
    from fdmr_plugins.dsm2 import qual_driver as qd

    trial = Route(g, clock, issue, mode)
    old = qd.Transport.step
    with patch.object(qd.Transport, "step", lambda tr, w: trial.run(tr, w, old)):
        yield
    trial.save(out / (date + "-node.npz"))
    (out / (date + "-routes.json")).write_text(
        json.dumps(trial.report(), indent=2, allow_nan=False) + "\n"
    )


def replay(w, root, day, modes):
    if day not in DATES or not set(modes) <= set(CASES):
        raise ValueError("Unregistered replay")
    for name in modes:
        dest = root / name
        dest.mkdir(exist_ok=True)
        print(name, flush=True)
        with patch.object(node, "observe", partial(observe, mode=name)):
            run(w, dest, day, [7], unaltered=False)


if __name__ == "__main__":
    replay(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4:] or CASES)
