"""Diagnostic at fixed solved water, separate pool loads on every tracer substep."""

import json
import sys
from contextlib import contextmanager
from functools import partial
from pathlib import Path
from unittest.mock import patch

import node
import numpy as np
import transfer216
from paths import run
from profile216 import ARMS
from replay import DATES

CASES = ("identity", "long", "hydraulic", "angle", "nearest", "deep", "outer", "inner")
PRIOR = transfer216.swap
ROOT = Path(__file__).resolve().parent


def parameters(mode, profiles):
    chosen = profiles["deep" if mode == "deep" else "nearest"]
    directions = []
    areas = []
    for arm in ARMS:
        record = chosen[arm]
        use = mode in ("nearest", "deep", "outer", "inner") and record["usable_bearing"]
        directions.append(record["observed_vector"] if use else record["axis"])
        if mode in ("outer", "inner"):
            areas.append(record["sections"][int(mode == "outer")]["area_m2"])
        else:
            areas.append(record["mean_section_m2"])
    axis = np.array([*directions, [0.0, 0.0]])
    cosines = -(axis @ axis.T)
    return np.clip(cosines, -1.0, 1.0), np.array(areas)


def steering(q, total, alignment, areas, angle_only=False):
    """Compare projected momentum flux between alternative flow pairings."""
    src = [n for n, v in enumerate(q) if v > 0]
    dst = [n for n, v in enumerate(q) if v < 0]
    if len(src) != 2 or len(dst) != 2 or total <= 1e-9:
        return None
    i, k = src
    j, l = dst

    def support(n):
        if n == 3:
            return 0.0
        return 1.0 if angle_only else q[n] * q[n] / areas[n]

    a, b = support(i), support(k)
    if a + b <= 0:
        return None
    benefit = a * (alignment[i, j] - alignment[i, l]) - b * (
        alignment[k, j] - alignment[k, l]
    )
    steer = benefit / ((a + b) * (1 if l == 3 else 2))
    assert abs(steer) <= 1.0 + 1.0e-13
    steer = max(-1.0, min(1.0, steer))
    plus = min(-q[i] * q[l], -q[k] * q[j]) / total
    minus = min(-q[i] * q[j], -q[k] * q[l]) / total
    z = steer * (plus if steer >= 0 else minus)
    assert -minus <= z <= plus
    return i, k, j, l, float(z)


def apply_pool(volume, conc, extra):
    """Settle a signed mass [g] against the end-of-substep pool stock."""
    mass = volume * conc
    if not mass > 0 or not mass + extra >= 0:
        raise ValueError("Inadequate pool")
    result = conc + extra / volume if extra else conc
    if not np.isfinite(result) or result < 0:
        raise ValueError("Invalid concentration")
    return result, abs(extra) / mass, abs((result - conc) * volume - extra)


class Momentum(transfer216.Route):
    def __init__(self, g, clock, issue, mode):
        # Use the existing separate-pool ledger. Clear its pending mass at
        # every substep before the parent can settle it on the full step.
        super().__init__(g, clock, issue, "long")
        self.variant = mode
        profiles = json.loads((ROOT / "sections.json").read_text())["mapped"]
        self.cos, self.areas = parameters(mode, profiles)
        self.dx = g.net.dx[self.cells]
        self.log.update(
            {
                "substeps": 0,
                "pool_updates": 0,
                "changed_pool_steps": 0,
                "max_stock_share": 0.0,
                "max_balance_g": 0.0,
                "max_speed_m_s": [0.0] * 3,
                "hydraulic_area_time": [0.0] * 3,
                "min_dt_s": 300.0,
                "max_dt_s": 0.0,
                "favor265_s": 0.0,
                "favor268_s": 0.0,
                "joint_supply_s": 0.0,
            }
        )

    def run(self, tr, w, original):
        self.count = 0
        self.pending = False
        self.area = tr.v[self.cells] / self.dx
        if self.variant == "hydraulic":
            self.areas = self.area
        self.origin = float(tr.vp[self.p])
        self.finish = float(w.pool_volume[self.p])
        steps = super().run(tr, w, original)
        assert not self.pending and self.correction == 0.0
        if self.clock[self.rec] > self.issue:
            assert self.count == steps
        return steps

    def route(self, rate, flow, total, face, mixed, dt):
        assert not self.pending and self.correction == 0.0
        self.count += 1
        self.steps = round(self.w.dt / dt)
        self.dt = dt
        self.pending = True
        row = self.log
        row["substeps"] += 1
        row["min_dt_s"] = min(row["min_dt_s"], dt)
        row["max_dt_s"] = max(row["max_dt_s"], dt)
        super().route(rate, flow, total, face, mixed, dt)

    def choose(self, q, c, total, mode):
        if self.variant == "long":
            pair = PRIOR(q, c, total, "long")
        else:
            pair = steering(q, total, self.cos, self.areas, self.variant == "angle")
            if pair is not None and self.variant == "identity":
                pair = (*pair[:4], 0.0)
        row = self.log
        for n in range(3):
            row["hydraulic_area_time"][n] += self.area[n] * self.dt
            v = abs(q[n]) / (
                self.areas[n]
                if self.variant in ("nearest", "deep", "outer", "inner")
                else self.area[n]
            )
            row["max_speed_m_s"][n] = max(v, row["max_speed_m_s"][n])
        if pair is not None and pair[:4] == (1, 2, 0, 3):
            row["joint_supply_s"] += self.dt
            if pair[4] != 0:
                row["favor265_s" if pair[4] > 0 else "favor268_s"] += self.dt
        return pair

    def update(self, tr, values):
        if self.pending:
            assert tr is self.tr and self.count <= self.steps
            volume = self.origin + (self.finish - self.origin) * (
                self.count / self.steps
            )
            assert volume > 1.0
            values[self.p], fraction, balance = apply_pool(
                volume, values[self.p], self.correction
            )
            row = self.log
            row["max_stock_share"] = max(row["max_stock_share"], fraction)
            row["max_balance_g"] = max(row["max_balance_g"], balance)
            row["pool_updates"] += 1
            row["changed_pool_steps"] += int(self.correction != 0)
            self.correction = 0.0
            self.pending = False
        tr.__dict__["cp"] = values

    def report(self):
        row = super().report()
        row.pop("partial_strength")
        row.pop("max_pool_fraction")
        row["case"] = self.variant
        row["alignment"] = self.cos.tolist()
        row["hydraulic_mean_m2"] = (
            np.array(row.pop("hydraulic_area_time")) / row["seconds"]
        ).tolist()
        assert row["substeps"] == row["pool_updates"] > 0
        return row


@contextmanager
def observe(g, clock, issue, out, date, mode):
    from fdmr_plugins.dsm2 import qual_driver as qd

    trial = Momentum(g, clock, issue, mode)
    trial.pending = False
    old = qd.Transport.step
    assert not hasattr(qd.Transport, "cp")
    # Intercept the solver's single assignment after its pool mass balance.
    # Preserve array access, and restore the original class on context exit.
    prop = property(lambda tr: tr.__dict__["cp"], trial.update)
    with (
        patch.object(qd.Transport, "cp", prop, create=True),
        patch.object(transfer216, "swap", trial.choose),
        patch.object(qd.Transport, "step", lambda tr, w: trial.run(tr, w, old)),
    ):
        yield
    trial.save(out / (date + "-node.npz"))
    (out / (date + "-routes.json")).write_text(
        json.dumps(trial.report(), indent=2, allow_nan=False) + "\n"
    )


def replay(w, root, day, modes):
    if day not in DATES or not set(modes) <= set(CASES):
        raise ValueError("Unsupported case")
    for name in modes:
        dest = root / name
        dest.mkdir(exist_ok=True)
        print(name, flush=True)
        with patch.object(node, "observe", partial(observe, mode=name)):
            run(w, dest, day, [7], unaltered=name == "identity")


if __name__ == "__main__":
    replay(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4:] or CASES)
