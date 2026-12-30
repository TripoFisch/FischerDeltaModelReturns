"""Sensitivity of fine sediment settling to shear encounters."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import memory
import numpy as np
import replay

MODES = ("lower", "upper", "encounter", "breakup", "straining")
LOW = 0.00015
HIGH = 0.00038
VISCOSITY = 1.3e-6
SAND_DENSITY = 2650.0
_RELEASE = replay.release


def settling(mode, concentration, shear, depth, threshold, reference, speed=None):
    if mode in ("lower", "upper"):
        return np.full_like(depth, LOW if mode == "lower" else HIGH)
    if mode == "straining":
        work = shear * abs(speed) / 1000
    elif mode in ("encounter", "breakup"):
        work = (shear / 1000) ** 1.5 / 0.4
    else:
        raise ValueError(mode)
    # Exposure G * H / reference, written without division by depth.
    exposure = np.sqrt(work * depth / VISCOSITY) / reference
    count = (8 / np.pi) * exposure * (concentration / 1000.0) / SAND_DENSITY
    share = -np.expm1(-count)
    if mode == "breakup":
        share /= 1 + shear / threshold
    return (1 - share) * LOW + share * HIGH


class Collision(replay.Intervention):
    def __init__(self, mode, g, base, clock, issue):
        super().__init__(mode, g, base, clock, issue)
        self.reference = base.ws
        self.channels = g.net.channel_of
        self.volumes = np.zeros(len(g.channel_ids))
        self.weighted = np.zeros_like(self.volumes)
        self.low = np.inf
        self.high = -np.inf

    def release(self, mode, stock, shear, limit, tau, depth, dt, local, patch=None):
        ws = settling(mode, self.c, shear, depth, tau, self.reference, self.speed)
        if (
            not np.isfinite(ws).all()
            or ws.min() < LOW - 1e-16
            or ws.max() > HIGH + 1e-16
        ):
            raise ValueError("Unbounded settling speed")
        self.low = min(self.low, float(ws.min()))
        self.high = max(self.high, float(ws.max()))
        self.weighted += np.bincount(self.channels, self.volume * ws)
        self.volumes += np.bincount(self.channels, self.volume)
        self.base.ws = ws
        return _RELEASE("both", stock, shear, limit, tau, depth, dt, local)

    def step(self, record, tr, geo, flow, dt):
        if self.clock[record] <= self.issue:
            return super().step(record, tr, geo, flow, dt)
        self.c, self.volume = tr.c, tr.v
        self.speed = None
        if self.mode == "straining":
            q = memory.signed_q(tr, flow)
            self.speed = np.divide(
                q * tr.net.dx, tr.v, out=np.zeros_like(q), where=tr.v > 0
            )
        with patch.object(replay, "release", self.release):
            super().step(record, tr, geo, flow, dt)
        self.base.ws = self.reference


def run(water_dir, out, date):
    from fdmr_plugins.dsm2 import operated_quality as oq

    def capture(field, g, water, times, sections, inputs, *, first=0, checks=()):
        layer, budget = memory._CARRY(
            field, g, water, times, sections, inputs, first=first, checks=checks
        )
        trial = inputs[-1]
        slots = {s["site"]: g.channel_ids.index(s["channel"]) for s in checks}
        report = {
            "min_m_s": trial.low,
            "max_m_s": trial.high,
            "volume_time_mean_m_s": {
                k: trial.weighted[i] / trial.volumes[i] for k, i in slots.items()
            },
        }
        (out / f"{date}-{trial.mode}-speed.json").write_text(
            json.dumps(report, indent=2) + "\n"
        )
        return layer, budget

    with (
        patch.multiple(replay, Intervention=Collision, MODES=MODES),
        patch.object(oq, "carry", capture),
    ):
        replay.replay(water_dir, out, date, MODES)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
