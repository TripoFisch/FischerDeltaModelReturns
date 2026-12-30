"""Turbulent energy moves with water within a channel, never across unknown junctions."""

import sys
from pathlib import Path
from unittest.mock import patch

import memory
import mixing_work as work
import numpy as np
import remix

MODES = (
    "both",
    "zero",
    "restBed",
    "restLift",
    "driftBed",
    "driftLift",
    "frictionBed",
    "frictionLift",
    "fineBed",
    "fineLift",
)
SETTINGS = {k: (250, 1, 0.0 if k in ("both", "zero") else 1.0, 1) for k in MODES}


def survival(energy, volume, area, step, friction=None):
    inverse = np.divide(area, volume, out=np.zeros_like(energy), where=volume > 0)
    if friction is not None:
        fraction = np.exp(-0.4 * step * friction * inverse)
    else:
        # Solve dE/dt = -0.4 E sqrt(2 E / water mass) / H.
        speed = np.sqrt(
            np.divide(
                0.002 * energy, volume, out=np.zeros_like(energy), where=volume > 0
            )
        )
        fraction = np.square(1.0 / (1.0 + 0.2 * step * speed * inverse))
    return np.where(volume > 0, fraction, 0.0)


def propagate(
    energy,
    old,
    new,
    area,
    watts,
    port_left,
    port_right,
    first,
    last,
    dt,
    reverse_clock=None,
    factor=1,
):
    """Volumes in cubic metres and outward-only port fluxes in cubic metres per second."""
    outgoing = port_left + port_right
    small = np.minimum(old, new)
    if (
        np.any(small < 0)
        or np.any((small == 0) & (outgoing > 0))
        or np.any(energy < 0)
        or np.any(port_left < 0)
        or np.any(port_right < 0)
        or np.any(watts < 0)
    ):
        raise ValueError("Nonphysical energy input")
    demand = np.divide(dt * outgoing, small, out=np.zeros_like(energy), where=small > 0)
    n = factor * max(1, int(np.ceil(demand.max() / 0.8)))
    if n > 1000:
        raise ValueError("Unresolved energy flux")
    sub = dt / n
    boundary = 0.0
    total = np.zeros_like(energy)
    initial = energy.sum() + dt * watts.sum()
    for k in range(n):
        volume = old + (new - old) * (k / n)
        concentration = np.divide(
            energy, volume, out=np.zeros_like(energy), where=volume > 0
        )
        back = port_left * sub * concentration
        onward = port_right * sub * concentration
        carried = energy - back - onward
        boundary += back[first].sum() + onward[last].sum()
        back[first] = 0.0
        onward[last] = 0.0
        carried[1:] += onward[:-1]
        carried[:-1] += back[1:]
        before = carried + watts * sub
        after = old + (new - old) * ((k + 1) / n)
        energy = before * survival(before, after, area, sub, reverse_clock)
        total += before - energy
    error = abs(initial - boundary - energy.sum() - total.sum()) / max(initial, 1.0)
    if (
        error > 1e-9
        or np.any(energy < 0)
        or np.any(total < 0)
        or not np.isfinite(energy + total).all()
    ):
        raise ValueError("Energy imbalance")
    return energy, total, boundary, error, n


class Current:
    def __init__(self, net):
        idx = np.arange(net.cells)
        self.first = net.first
        self.last = net.first + net.n - 1
        self.ch = net.channel_of
        self.index = (idx - self.first[self.ch]) / net.n[self.ch]
        self.energy = np.zeros(net.cells)
        self.volume = None
        self.nmax = 0
        self.total = np.zeros(3)
        self.peak = 0.0
        self.worst = 0.0

    def outflow(self, flow):
        flow = np.asarray(flow, dtype=float)
        q = flow[self.ch, 0] + self.index * (flow[self.ch, 1] - flow[self.ch, 0])
        out = np.roll(q, -1)
        out[self.last] = flow[:, 1]
        return np.maximum(-q, 0.0), np.maximum(out, 0.0)

    def route(self, mode, tr, geo, record, flow, source, dt):
        left, right = self.outflow(flow)
        if mode.startswith("rest"):
            left.fill(0)
            right.fill(0)
        friction = None
        if mode.startswith("friction"):
            base = memory.initial(tr, geo, record, memory.signed_q(tr, flow))
            friction = np.sqrt(base / 1000.0)
        area = geo.surface[record, self.ch] / tr.net.n[self.ch]
        factor = 2 if mode.startswith("fine") else 1
        e, lost, exported, err, n = propagate(
            self.energy,
            self.volume,
            tr.v,
            area,
            source,
            left,
            right,
            self.first,
            self.last,
            dt,
            friction,
            factor,
        )
        self.volume = tr.v.copy()
        self.energy = e
        self.peak = max(self.peak, e.sum())
        self.worst = max(self.worst, err)
        self.nmax = max(self.nmax, n)
        self.total += [source.sum() * dt, lost.sum(), exported]
        return lost / dt

    def ledger(self):
        supplied, spent, exported = self.total
        remainder = self.energy.sum()
        residual = abs(supplied - spent - exported - remainder) / max(1.0, supplied)
        if residual > 1.0e-9:
            raise ValueError("Cumulative drift")
        return {
            "supplied_GJ": supplied / 1.0e9,
            "lost_GJ": spent / 1.0e9,
            "exported_GJ": exported / 1.0e9,
            "retained_GJ": remainder / 1.0e9,
            "max_retained_GJ": self.peak / 1.0e9,
            "max_substeps": self.nmax,
            "worst_step": self.worst,
            "relative_closure": residual,
        }


class Drift(remix.Lift):
    def __init__(self, mapping, mode, g, base, clock, issue):
        super().__init__(mapping, mode, g, base, clock, issue)
        self.current = Current(g.net)

    def step(self, record, tr, geo, flow, dt):
        if self.clock[record] <= self.issue:
            work.Work.step(self, record, tr, geo, flow, dt)
            if self.clock[record] == self.issue:
                self.current.volume = tr.v.copy()
            return
        if self.mode.endswith("Lift"):
            remix.Lift.step(self, record, tr, geo, flow, dt)
        else:
            self.dt = dt
            work.Work.step(self, record, tr, geo, flow, dt)

    def mechanical(self, record, tr, geo, flow):
        super().mechanical(record, tr, geo, flow)
        power, rate = self.state
        self.state = (
            self.current.route(self.mode, tr, geo, record, flow, power, self.dt),
            rate,
        )

    def quantities(self, record, tr, geo, flow, dt):
        area, mass, power = super().quantities(record, tr, geo, flow, dt)
        heat = self.current.route(self.mode, tr, geo, record, flow, power, dt)
        return area, mass, 0.1 * heat

    def ledger(self):
        data = (
            super().ledger() if self.mode.endswith("Lift") else work.Work.ledger(self)
        )
        data["turbulence"] = self.current.ledger()
        if self.mode != "both":
            expected = data["turbulence"]["lost_GJ"] * (
                0.1 if self.mode.endswith("Lift") else 1.0
            )
            if abs(expected - data["network"]["supply_GJ"]) > 1.0e-9 * max(
                1.0, expected
            ):
                raise ValueError("Energy credited twice")
        return data


def run(water, inputs, out, d):
    with patch.dict(work.CASES, SETTINGS):
        work.execute(water, inputs, out, d, MODES, Drift)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), sys.argv[4])
