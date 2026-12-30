"""Translate at most the calculated mixing work to additional bed stress."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import memory
import numpy as np
import power
import replay
from river_events import SPECS

CASES = {
    "both": (250, 1, 0.0, 1),
    "zero": (250, 1, 0.0, 1),
    "aligned": (250, 0, 1.0, 1),
    "directed": (250, 1, 1.0, 1),
    "maximum": (250, 2, 1.0, 1),
    "short": (50, 1, 1.0, 1),
    "long": (500, 1, 1.0, 1),
    "partial": (250, 1, 0.25, 1),
    "spread": (250, 1, 1.0, 2),
}
MODES = tuple(CASES)
RELEASE = replay.release


def footprint(values, first, last, ends, size, n):
    if n not in (1, 2):
        raise ValueError("Footprint")
    a = np.where(ends == 0, first, last)
    direct = np.bincount(a, values, minlength=size)
    if n == 1:
        return direct
    b = np.where(ends == 0, np.minimum(first + 1, last), np.maximum(last - 1, first))
    return 0.5 * (direct + np.bincount(b, values, minlength=size))


def additional_stress(normal, area_speed, watts):
    if np.min(normal) < 0 or np.min(area_speed) < 0 or np.min(watts) < 0:
        raise ValueError("Bad work input")
    capacity = normal * area_speed
    factor = -np.expm1(
        -np.divide(
            watts,
            capacity,
            out=np.zeros_like(capacity, dtype=float),
            where=capacity > 0,
        )
    )
    extra = normal * factor
    if (
        np.any(extra > normal)
        or np.any(extra < 0)
        or not np.isfinite(extra).all()
        or np.any(extra * area_speed > watts * (1 + 1.0e-10) + 1.0e-12)
    ):
        raise ValueError("Excess power")
    return extra


class Endpoints:
    def __init__(self, g, props, settings):
        self.span, self.which, self.share, self.count = settings
        p = props
        self.arm = p["arm"]
        self.ends = p["end"]
        self.node = p["node"]
        self.heading = p["direction"][self.span]
        self.allowed = p["gap"] <= 250
        self.first = g.net.first[self.arm]
        self.last = self.first + g.net.n[self.arm] - 1
        self.cells = np.where(self.ends == 0, self.first, self.last)
        self.monitors = {
            s: g.net.channel_of == g.channel_ids.index(sp["channel"])
            for s, sp in SPECS.items()
        }

    def work(self, tr, flow):
        q = flow[self.arm, self.ends].astype(float) * (2 * self.ends - 1)
        section = tr.v[self.cells] / tr.net.dx[self.cells]
        p, weights, _ = power.allocate(
            self.node, self.heading, q, section, self.allowed
        )
        watts = p[self.which, self.node] * weights * self.share
        total = p[self.which].sum() * self.share
        allocated = footprint(
            watts, self.first, self.last, self.ends, tr.net.cells, self.count
        )
        if abs(allocated.sum() - total) > 1.0e-11 * max(1.0, total):
            raise ValueError("Allocation")
        return allocated


class Work(replay.Intervention):
    def __init__(self, props, mode, g, base, clock, issue):
        super().__init__(mode, g, base, clock, issue)
        self.ports = Endpoints(g, props, CASES[mode])
        self.stats = np.zeros((1 + len(SPECS), 5))
        self.state = None

    def mechanical(self, record, tr, geo, flow):
        # This quantity is mechanical power, without any temperature feedback.
        q = memory.signed_q(tr, flow)
        speed = np.divide(
            abs(q) * tr.net.dx, tr.v, out=np.zeros_like(tr.v), where=tr.v > 0
        )
        ch = tr.net.channel_of
        area = geo.surface[record, ch] / tr.net.n[ch]
        self.state = (self.ports.work(tr, flow), area * speed)

    def release(self, mode, stock, shear, limit, tau, depth, dt, local, patch=None):
        original, _ = RELEASE("both", stock, shear, limit, tau, depth, dt, local)
        watts, motion = self.state
        extra = additional_stress(shear, motion, watts)
        changed, _ = RELEASE("both", stock, shear + extra, limit, tau, depth, dt, local)
        self.track(watts, extra * motion, changed, original, dt)
        return changed, None

    def track(self, watts, spent, changed, original, dt):
        if (changed < 0).any() or not np.isfinite(changed).all():
            raise ValueError("Release")
        each = np.array(
            [
                watts * (dt / 1.0e9),
                spent * (dt / 1.0e9),
                changed,
                changed - original,
                (spent > 0).astype(float),
            ]
        )
        self.stats[0] += each.sum(axis=1)
        for i, selected in enumerate(self.ports.monitors.values(), 1):
            self.stats[i] += each[:, selected].sum(axis=1)

    def step(self, record, tr, geo, flow, dt):
        if self.clock[record] <= self.issue or self.mode == "both":
            super().step(record, tr, geo, flow, dt)
        else:
            self.mechanical(record, tr, geo, flow)
            with patcher(self):
                super().step(record, tr, geo, flow, dt)
        if (
            np.any(tr.c < 0)
            or np.any(self.base.bed < 0)
            or not np.isfinite(self.base.bed + tr.c).all()
        ):
            raise ValueError("Nonphysical state")

    def ledger(self):
        if not np.isfinite(self.stats).all() or np.any(
            self.stats[:, 1] > self.stats[:, 0] + 1.0e-8
        ):
            raise ValueError("Unbalanced work")
        names = (
            "supply_GJ",
            "work_GJ",
            "eroded_kg",
            "increment_at_same_stock_kg",
            "work_cell_steps",
        )
        return (
            {
                site: {k: float(x) for k, x in zip(names, row, strict=True)}
                for site, row in zip(("network", *SPECS), self.stats, strict=True)
            }
            if self.mode != "both"
            else {}
        )


def patcher(trial):
    return patch.object(replay, "release", trial.release)


def execute(water, inputs, out, d, modes=MODES, model=Work):
    states = []
    geometry = None
    report = None

    def make(*args):
        nonlocal geometry, report
        if geometry is None:
            report, geometry = power.read_geometry(args[1], inputs)
        trial = model(geometry, *args)
        states.append(trial)
        return trial

    with patch.multiple(replay, Intervention=make, MODES=modes):
        replay.replay(water, out, d, modes)
    if len(states) != len(modes) or [m.mode for m in states] != list(modes):
        raise ValueError("Missing trial")
    if any(x.initial != states[0].initial for x in states):
        raise ValueError("Issue state changed")
    expected = json.loads(replay.REFERENCE.read_bytes())["inputs"][d]["sediment"][
        "channel_sha256"
    ]
    for ctrl in ("both", "zero"):
        if (
            json.loads((out / f"{d}-{ctrl}.json").read_bytes())["channel_hash"]
            != expected
        ):
            raise ValueError("Neutral state changed")
    summary = {"cases": {t.mode: t.ledger() for t in states}, "geometry": report}
    with (out / f"{d}-power.json").open("x") as f:
        f.write(
            json.dumps(summary, allow_nan=False, indent=2, default=lambda x: x.item())
            + "\n"
        )


if __name__ == "__main__":
    execute(*map(Path, sys.argv[1:4]), sys.argv[4])
