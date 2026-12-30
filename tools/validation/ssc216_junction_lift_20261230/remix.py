"""Remix up to a work-limited portion of the would-be settling flux."""

import sys
from pathlib import Path
from unittest.mock import patch

import mixing_work as work
import numpy as np
import replay

SPECS = {
    "both": (250, 1, 0.0, 1),
    "zero": (250, 1, 0.0, 1),
    "steady": (250, 1, 0.0, 1),
    "aligned": (250, 0, 0.10, 1),
    "lift": (250, 1, 0.10, 1),
    "hard": (250, 1, 0.10, 1),
    "weak": (250, 1, 0.01, 1),
    "strong": (250, 1, 1.0, 1),
    "spread": (250, 1, 0.10, 2),
}
MODES = tuple(SPECS)
BASE_STEP = replay.Intervention.step


def raised(ws, mass, area, volume, power, dt, hard=False):
    """Return local effective settling speed and audited energetic quantities."""
    if ws <= 0 or dt <= 0 or any(np.any(x < 0) for x in (mass, area, volume, power)):
        raise ValueError("Out of range")
    inv = np.divide(
        area, volume, out=np.zeros_like(volume, dtype=float), where=volume > 0
    )
    depth = np.divide(
        volume, area, out=np.zeros_like(volume, dtype=float), where=area > 0
    )
    cost = 9.81 * 0.5 * (1.0 - 1000.0 / 2650.0) * depth
    prob = -np.expm1(-ws * dt * inv)
    deposit = mass * prob
    budget = power * dt
    required = cost * deposit
    work_ratio = np.divide(
        budget, required, out=np.zeros_like(depth), where=required > 0
    )
    supported = np.minimum(work_ratio, 1.0) if hard else -np.expm1(-work_ratio)
    active = (supported > 0) & (prob > 0)
    after = prob[active] * (1 - supported[active])
    out = np.full_like(depth, ws)
    out[active] = -np.log1p(-after) / (dt * inv[active])
    # Floating-point saturation can mimic a tiny speed increase.
    out = np.minimum(ws, out)
    kept = mass * (prob + np.expm1(-out * dt * inv))
    spent = cost * kept
    if (
        not np.isfinite(out + kept + spent).all()
        or out.min() < 0
        or np.any(kept < 0)
        or np.any(kept > deposit + 1.0e-12)
        or np.any(spent > budget * (1.0 + 1.0e-10) + 1.0e-9)
    ):
        raise ValueError("Lift exceeds budget")
    return out, spent, kept, deposit


class Lift(work.Work):
    def quantities(self, record, tr, geo, flow, dt):
        power = self.ports.work(tr, flow)
        ch = tr.net.channel_of
        area = geo.surface[record, ch] / tr.net.n[ch]
        mass = tr.c * tr.v / 1000.0
        return area, mass, power

    def step(self, record, tr, geo, flow, dt):
        if self.clock[record] <= self.issue or self.mode == "both":
            return super().step(record, tr, geo, flow, dt)
        if self.mode == "steady":
            speed = 0.00015
        else:
            area, mass, power = self.quantities(record, tr, geo, flow, dt)
            speed, spent, kept, nominal = raised(
                self.base.ws, mass, area, tr.v, power, dt, self.mode == "hard"
            )
            self.track(power, spent / dt, nominal, nominal - kept, dt)
        with patch.object(self.base, "ws", speed):
            BASE_STEP(self, record, tr, geo, flow, dt)
        if (
            tr.c.min() < 0
            or self.base.bed.min() < 0
            or not np.isfinite(tr.c + self.base.bed).all()
        ):
            raise ValueError("Inventory")

    def ledger(self):
        if self.mode == "steady":
            return {}
        raw = super().ledger()
        rename = {
            "eroded_kg": "nominal_settling_kg",
            "increment_at_same_stock_kg": "stayed_suspended_kg",
        }
        return {
            s: {rename.get(k, k): v for k, v in row.items()} for s, row in raw.items()
        }


def run(water, inputs, out, d):
    with patch.dict(work.CASES, SPECS):
        work.execute(water, inputs, out, d, MODES, Lift)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), sys.argv[4])
