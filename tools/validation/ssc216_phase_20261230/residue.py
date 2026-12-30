"""Positive finite-time closure for unrepresented vertical relaxation modes."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import oscillatory as osc
import replay

MODES = ("fixed8", "viscous8", "fixed16", "viscous16")


def remainder(n):
    sq = osc.roots(n + 1) ** 2
    a = 0.1 - (1.0 / sq[:-1]).sum()
    b = 1.0 / 350 - (1.0 / sq[:-1] ** 2).sum()
    if min(a, b) <= 0 or a / b <= sq[-1]:
        raise ValueError("Nonphysical unresolved vertical response")
    return np.r_[sq[:-1], a / b], a * a / b


def harmonic(x, n):
    rates, multiplicity = remainder(n)
    response = 2 * x / (x + rates)
    return 3.0 + response[:-1].sum() + multiplicity * response[-1]


class Bounded(osc.Column):
    def __init__(self, mode, u, stress):
        if mode not in MODES:
            raise ValueError(mode)
        base = mode.replace("fixed", "slab").replace("viscous", "eddy")
        super().__init__(base, u, stress)
        self.r2, self.weight = remainder(self.n)
        self.state = np.zeros((self.n + 1, len(u)))

    def stress(self, u, instant, h, dt):
        dry = h <= 0
        du = u - self.previous
        self.previous = u.copy()
        self.previous[dry] = 0
        now = osc.diffusivity(self.mode, instant, u)
        speed = (self.k + now) / 2
        self.k = now
        self.k[dry] = 0.0
        z = np.divide(speed * dt, h, out=np.zeros_like(h), where=h > 0)
        a = self.r2[:, None] * z
        w = -np.expm1(-a)
        self.state *= 1 - w
        self.state += np.divide(w, a, out=np.ones_like(w), where=a > 0) * du
        self.state[:, dry] = 0
        added = 2 * speed * (self.state[:-1].sum(axis=0) + self.weight * self.state[-1])
        result = 1000 * abs(np.sign(u) * (instant / 1000) + added)
        result[dry] = 0.0
        if not np.isfinite(result).all():
            raise ValueError("Stress failure")
        return result


def run(water, model, date):
    osc.Phase.records = {}
    with (
        patch.object(osc, "Column", Bounded),
        patch.multiple(replay, MODES=MODES, Intervention=osc.Phase),
    ):
        replay.replay(water, model, date, MODES)
    if set(osc.Phase.records) != set(MODES):
        raise ValueError("Unfinished runs")
    (model / f"{date}-residue.json").write_text(
        json.dumps(osc.Phase.records, allow_nan=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
