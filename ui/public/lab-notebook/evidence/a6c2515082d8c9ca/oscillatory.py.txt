"""Research-only acceleration and oscillatory stress in a finite vertical column."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import memory
import numpy as np
import replay

MODES = ("phaseref", "lead", "mode", "slab8", "eddy8", "slab16", "eddy16")
GRADE = ("both", *MODES)
LABELS = ("reversing", "accelerating", "decelerating", "steady")
BASE = replay.release


def roots(n):
    # Fixed-point form avoids evaluating tan across poles.
    a = np.arange(1, n + 1) * np.pi
    r = a.copy()
    for _ in range(15):
        r = a + np.arctan(r)
    return r


def velocity(tr, flow):
    q = memory.signed_q(tr, flow)
    return np.divide(q * tr.net.dx, tr.v, out=np.zeros_like(q), where=tr.v > 0), q


def diffusivity(mode, stress, u):
    """K / H, SI. The original stress magnitude is in Pa."""
    if mode.startswith("eddy"):
        return 0.4 * np.sqrt(stress / 1000.0) / 6
    return np.divide(stress, 3000.0 * abs(u), out=np.zeros_like(stress), where=u != 0)


def harmonic(x, n):
    """Partial fractions plus quasi-steady high-mode remainder."""
    a = roots(n) ** 2
    return 3.0 + np.sum(2 * x / (x + a)) + 2 * x * (0.1 - (1 / a).sum())


class Column:
    def __init__(self, mode, u, stress):
        if mode not in MODES:
            raise ValueError(mode)
        self.mode = mode
        self.previous = u.copy()
        self.k = diffusivity(mode, stress, u)
        self.n = 1 if mode == "mode" else 16 if mode.endswith("16") else 8
        self.r2 = roots(self.n + 1) ** 2
        self.tail = 0.1 - (1 / self.r2[:-1]).sum()
        self.state = np.zeros((self.n, len(u)))

    def stress(self, u, instant, h, dt):
        mode = self.mode
        dry = h <= 0
        du = u - self.previous
        self.previous = u.copy()
        self.previous[dry] = 0
        if mode == "phaseref":
            return instant
        steady = np.sign(u) * (instant / 1000)
        if mode == "lead":
            added = 0.2 * h * du / dt
        else:
            now = diffusivity(mode, instant, u)
            speed = (self.k + now) / 2
            self.k = now
            self.k[dry] = 0.0
            z = np.divide(speed * dt, h, out=np.zeros_like(h), where=h > 0)
            a = self.r2[:-1, None] * z
            w = -np.expm1(-a)
            self.state *= 1 - w
            self.state += np.divide(w, a, out=np.ones_like(w), where=a > 0) * du
            self.state[:, dry] = 0
            if mode == "mode":
                added = speed * (0.2 * self.r2[0]) * self.state[0]
            else:
                cutoff = z * self.r2[-1]
                tail = np.where(cutoff > 8.0, 1.0, -np.expm1(-cutoff))
                added = 2 * (
                    speed * self.state.sum(axis=0) + self.tail * h * du / dt * tail
                )
        result = 1000 * abs(steady + added)
        result[dry] = 0.0
        if not np.isfinite(result).all():
            raise ValueError("Nonfinite stress")
        return result


class Phase(replay.Intervention):
    def release(self, mode, stock, shear, limit, tau, depth, dt, local, patch=None):
        previous = self.column.previous
        u = self.u
        effective = self.column.stress(u, shear, depth, dt)
        x, _ = BASE("both", stock, effective, limit, tau, depth, dt, local)
        tag = np.where(
            u * previous < 0,
            0,
            np.where(abs(u) > abs(previous), 1, np.where(abs(u) < abs(previous), 2, 3)),
        )
        self.erosion += np.bincount(tag, weights=x, minlength=4)
        self.exposure += np.bincount(
            tag, weights=(depth > 0).astype(float), minlength=4
        )
        self.cross += np.bincount(
            tag, weights=((effective > tau) & (depth > 0)).astype(float), minlength=4
        )
        self.last += np.bincount(tag[local], weights=x[local], minlength=4)
        return x, None

    def step(self, record, tr, geo, flow, dt):
        if self.clock[record] < self.issue:
            return super().step(record, tr, geo, flow, dt)
        self.u, q = velocity(tr, flow)
        if self.clock[record] == self.issue:
            self.column = Column(self.mode, self.u, memory.initial(tr, geo, record, q))
            self.exposure = np.zeros(4)
            self.erosion = np.zeros(4)
            self.cross = np.zeros(4)
            self.last = np.zeros(4)
            return super().step(record, tr, geo, flow, dt)
        with patch.object(replay, "release", self.release):
            super().step(record, tr, geo, flow, dt)
        if record == len(self.clock) - 1:
            self.records[self.mode] = {
                k: {
                    "eroded_kg": self.erosion[i],
                    "wet_cell_steps": int(self.exposure[i]),
                    "above_threshold_steps": int(self.cross[i]),
                    "holland_kg": self.last[i],
                }
                for i, k in enumerate(LABELS)
            }


def run(water, model, date):
    Phase.records = {}
    with patch.multiple(replay, MODES=MODES, Intervention=Phase):
        replay.replay(water, model, date, MODES)
    if set(Phase.records) != set(MODES):
        raise ValueError("Unfinished runs")
    (model / f"{date}-phase.json").write_text(
        json.dumps(Phase.records, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
