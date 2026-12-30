"""Conservative direction-sensitive storage of newly deposited sediment."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import memory
import numpy as np
import replay

# fraction, activation on opposing (-1), matching (+1) or neither (0), slump
RULES = {
    "both": (0.0, 0, False),
    "zero": (0.0, 0, False),
    "isotropic": (0.5, 0, True),
    "low": (0.25, -1, False),
    "lee": (0.5, -1, False),
    "full": (1.0, -1, False),
    "relax": (0.5, -1, True),
    "direct": (0.5, 1, False),
}
MODES = tuple(RULES)
ORIGINAL = replay.release


class Reserves:
    def __init__(self, mode, n):
        self.f, self.sign, self.slump = RULES[mode]
        self.stores = np.zeros((2, n))
        self.trapped = np.zeros(2)
        self.exposed = np.zeros(2)
        self.slumped = np.zeros(2)
        self.used = 0.0
        self.neutral = 0.0

    def update(self, stock, direction, request, deposition, settled):
        """All inputs mass in kg except current sign and settled fraction."""
        a, b = self.stores
        if self.slump:
            lost = self.stores * settled
            self.slumped += lost.sum(axis=1)
            self.stores -= lost
        free = stock - a - b
        if np.any(free < (-2e-10) * np.maximum(stock, 1)):
            raise ValueError("Negative free stock")
        free = np.maximum(free, 0.0)
        selected = direction * self.sign
        active_positive = a * (selected > 0)
        active_negative = b * (selected < 0)
        accessible = free + active_positive + active_negative
        release = np.minimum(request, np.minimum(accessible, stock))
        ratio = np.divide(
            release, accessible, out=np.zeros_like(release), where=accessible > 0
        )
        take_positive = ratio * active_positive
        take_negative = ratio * active_negative
        a -= take_positive
        b -= take_negative
        self.exposed += (take_positive.sum(), take_negative.sum())
        self.used += release.sum()
        self.neutral += (free * ratio).sum()
        into_a = self.f * deposition * (direction > 0)
        into_b = self.f * deposition * (direction < 0)
        a += into_a
        b += into_b
        self.trapped += (into_a.sum(), into_b.sum())
        if (
            np.any(self.stores < 0)
            or not np.isfinite(self.stores).all()
            or np.any(
                a + b - stock + release - deposition
                > 2e-10 * np.maximum(stock + deposition, 1)
            )
        ):
            raise ValueError("Bad classified inventory")
        return release

    def budget(self):
        totals = self.stores.sum(axis=1)
        residue = self.trapped - self.slumped - self.exposed - totals
        if np.max(abs(residue)) > 1e-7 * max(float(self.trapped.sum()), 1.0):
            raise ValueError("Class accounting")
        np.testing.assert_allclose(
            self.used, self.neutral + self.exposed.sum(), rtol=1e-9, atol=1e-6
        )
        return {
            "by_deposition_sign": {
                k: v.tolist()
                for k, v in (
                    ("trapped_kg", self.trapped),
                    ("released_kg", self.exposed),
                    ("slump_kg", self.slumped),
                    ("terminal_kg", totals),
                    ("residual_kg", residue),
                )
            },
            "neutral_release_kg": self.neutral,
            "total_release_kg": self.used,
        }


class Wake(replay.Intervention):
    def __init__(self, mode, g, base, clock, issue):
        super().__init__(mode, g, base, clock, issue)
        self.local = g.net.channel_of == g.channel_ids.index(90)
        self.reserves = Reserves(mode, g.net.cells)

    def release(self, mode, stock, shear, limit, tau, depth, dt, local, patch=None):
        requested = limit * np.maximum(shear / tau - 1.0, 0.0)
        return self.reserves.update(
            stock, self.direction, requested, self.deposit, self.alpha
        ), None

    def step(self, record, tr, geo, flow, dt):
        if self.clock[record] > self.issue and self.mode != "both":
            g = tr.net
            top = geo.surface[record, g.channel_of] / g.n[g.channel_of]
            self.direction = np.sign(memory.signed_q(tr, flow))
            self.alpha = -np.expm1(
                np.divide(
                    -self.base.ws * dt * top,
                    tr.v,
                    out=np.zeros_like(top),
                    where=tr.v > 0,
                )
            )
            self.deposit = tr.c * tr.v / 1000.0 * self.alpha
        return super().step(record, tr, geo, flow, dt)


def run(water, out, d):
    if d not in replay.DATES:
        raise ValueError("Unregistered date")
    instances = {}

    def construct(*args):
        trial = Wake(*args)
        instances[trial.mode] = trial
        return trial

    def release(*args):
        mode = args[0]
        return ORIGINAL(*args) if mode == "both" else instances[mode].release(*args)

    with patch.multiple(replay, Intervention=construct, release=release, MODES=MODES):
        replay.replay(water, out, d, MODES)
    report = {}
    for mode in MODES[1:]:
        data = instances[mode].reserves.budget()
        report[mode] = data
    (out / f"{d}-directions.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
