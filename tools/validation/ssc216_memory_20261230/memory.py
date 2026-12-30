"""Three lagged bed closures on pinned water. Research only."""

import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import replay
from fdmr_plugins.dsm2 import operated_quality as oq

MODES = ("both", "stress", "signed", "cascade")
_RELEASE = replay.release
_CARRY = oq.carry


def advance(mode, old, target, depth, dt):
    """Signed velocity for 'signed', squared velocity otherwise, all in SI."""
    if mode == "signed":
        speed = np.sqrt(0.5 * (old**2 + target**2))
    elif mode == "stress":
        speed = np.sqrt(0.5 * (old + target))
    elif mode == "cascade":
        a, b = np.sqrt(old), np.sqrt(target)
        speed = np.divide(
            old + a * b + target, a + b, out=np.zeros_like(a), where=a + b > 0
        )
    else:
        raise ValueError(mode)
    # Exact relaxation for a frozen rate over one step. Never extrapolate.
    f = -np.expm1(
        np.divide(-0.4 * dt * speed, depth, out=np.zeros_like(depth), where=depth > 0)
    )
    return np.where(depth > 0, (1.0 - f) * old + f * target, 0.0)


def signed_q(tr, flow):
    net = tr.net
    ch = net.channel_of
    frac = (np.arange(net.cells) - net.first[ch] + 0.5) / net.n[ch]
    return flow[ch, 0] * (1 - frac) + flow[ch, 1] * frac


def initial(tr, geo, record, q):
    ch = tr.net.channel_of
    inv = np.divide(1.0, tr.v / tr.net.dx, out=np.zeros_like(tr.v), where=tr.v > 0)
    return (
        9810.0
        * (geo.manning[ch] * q * inv) ** 2
        * np.cbrt(geo.perimeter[record, ch] * inv)
    )


class Memory(replay.Intervention):
    def target(self, stress):
        if self.mode == "signed":
            return self.direction * np.sqrt(stress / 1000)
        return stress / 1000

    def release(self, mode, stock, shear, limit, tau, depth, dt, local, patch=None):
        self.old = advance(mode, self.old, self.target(shear), depth, dt)
        stress = 1000 * (self.old**2 if mode == "signed" else self.old)
        if np.any(stress < 0) or not np.isfinite(stress).all():
            raise ValueError("Invalid effective stress")
        return _RELEASE("both", stock, stress, limit, tau, depth, dt, local)

    def step(self, record, tr, geo, flow, dt):
        if self.mode == "both" or self.clock[record] < self.issue:
            return super().step(record, tr, geo, flow, dt)
        if self.clock[record] == self.issue or self.mode == "signed":
            q = signed_q(tr, flow)
            self.direction = np.sign(q)
        if self.clock[record] == self.issue:
            self.old = self.target(initial(tr, geo, record, q))
            return super().step(record, tr, geo, flow, dt)
        # Reuse all prior stepping and finite bed accounting without changing
        # the plugin. Each worker runs just one case in its own Python process.
        with patch.object(replay, "release", self.release):
            return super().step(record, tr, geo, flow, dt)


def run(water_dir, out, date):
    def capture(field, g, water, times, sections, inputs, *, first=0, checks=()):
        layer, budget = _CARRY(
            field, g, water, times, sections, inputs, first=first, checks=checks
        )
        trial = inputs[-1]
        if trial.mode == "both":
            slots = [g.channel_ids.index(s["channel"]) for s in checks]
            ix = np.flatnonzero(times <= trial.issue)[-100:]
            np.testing.assert_array_equal(
                times[ix], np.arange(trial.issue - 99 * 900, trial.issue + 1, 900)
            )
            np.savez(
                out / f"{date}-warm.npz",
                times=times[ix],
                sites=[s["site"] for s in checks],
                ssc=layer.channels[ix][:, slots],
            )
        return layer, budget

    with (
        patch.multiple(replay, Intervention=Memory, MODES=MODES),
        patch.object(oq, "carry", capture),
    ):
        replay.replay(water_dir, out, date, MODES)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
