"""Controlled 264 split-flow experiment. Reuse the previous conserved sediment exchanges."""

import json
import sys
from pathlib import Path

import numpy as np
from edge import cap
from forms import CHANNELS, LEGACY
from margin import areas
from mud import Shelf, change, deposits, partitions
from paths import SITES, Trial, run
from replay import digest

CASES = ("steady", "velocity", "inertia", "pool", "together", "east")
PROFILE = Path(__file__).with_name("passages.json")
EAST = Path(__file__).resolve().parents[1] / "delta_franks_width_20261230/geometry.json"


def momentum(mean, fraction, coefficient, dt, old):
    """Subtract the two implicit velocity equations so the common pressure cancels."""
    a, b = fraction
    k, j = dt * coefficient
    delta = old.copy()
    for _ in range(20):
        u, v = mean + b * delta, mean - a * delta
        residual = delta - old + k * u * abs(u) - j * v * abs(v)
        if abs(residual).max() < 1.0e-11:
            return np.stack([u, v]), delta
        delta -= residual / (1 + 2 * k * b * abs(u) + 2 * j * a * abs(v))
    raise ValueError("Momentum did not converge")


class Passage(Shelf):
    def __init__(self, mode, peak, *args):
        super().__init__("split", *args)
        self.test = mode
        dimensions = json.loads(PROFILE.read_bytes())
        if (
            digest(EAST) != dimensions["survey_sha"]
            or digest(LEGACY) != dimensions["base"]
        ):
            raise ValueError("Geometry changed")
        west = dimensions["profiles"][
            "mapped_pool" if mode == "pool" else "mapped_channel"
        ]["cells"]
        east = json.loads(EAST.read_bytes())["profiles"]["agree"]["121"]
        maximum = peak[self.names] / args[1].net.n[self.names]
        source = east + west
        rows = [cap(b, a) for b, a in zip(source, maximum, strict=True)]
        self.area = np.array([s["area"] for s in rows]).T
        self.r = np.array([s["relative_depth"] for s in rows]).T
        disabled = np.zeros(len(rows), bool)
        if mode not in ("together", "east"):
            disabled |= self.labels == 121
        if mode == "east":
            disabled |= self.labels == 264
        self.area[:, disabled] = np.array([[0.0], [1.0]])
        self.r[:, disabled] = 1.0
        self.cap_error = float(
            max(
                0.0,
                np.max(
                    self.area[0] * maximum
                    - np.array([100 * s["shallow_n"] for s in rows])
                ),
            )
        )
        if self.cap_error > 1.0e-6:
            raise ValueError("Uncovered bed")
        self.volume, self.flow, self.stress = partitions(self.area, self.r)
        self.use = (self.labels == 264) & (self.area[0] > 0.0)
        self.previous = None
        self.total = np.zeros_like(self.area)
        self.opposed = np.zeros(len(rows))
        self.peak_error = 0.0
        self.max_counter = np.zeros(len(rows))

    def velocities(self, bulk, perimeter, rough, dt):
        # Local hydraulic radius scales with depth, preserving the original whole-cell stress.
        friction = 9.81 * rough**2 * (perimeter / self.r) ** (4.0 / 3.0)
        velocity = (
            np.divide(
                self.flow,
                self.volume,
                out=np.ones_like(self.flow),
                where=self.volume > 0.0,
            )
            * bulk
        )
        if self.test == "velocity":
            velocity[:, self.use] = bulk[self.use]
        if self.test in ("inertia", "pool", "together"):
            if self.previous is None:
                self.previous = (velocity[0] - velocity[1])[self.use]
            u, self.previous = momentum(
                bulk[self.use],
                self.volume[:, self.use],
                friction[:, self.use],
                dt,
                self.previous,
            )
            velocity[:, self.use] = u
        self.peak_error = max(
            self.peak_error,
            float(np.max(np.abs((velocity * self.volume).sum(axis=0) - bulk))),
        )
        return velocity

    def budget(self):
        out = super().budget()
        if self.peak_error > 1.0e-10:
            raise ValueError("Flow duplication")
        observed = self.total[:, self.use]
        out["shelf"]["equilibrium_share"] = out["shelf"]["areas"]["264"].pop(
            "flow_share"
        )
        out["shelf"]["route"] = {
            "source_sha": digest(PROFILE),
            "cap_error_m2": self.cap_error,
            "peak_velocity_error": self.peak_error,
            "cells": (np.where(self.use)[0] - sum(self.labels == 121) + 1).tolist(),
            "volume_fraction": self.volume[0, self.use].tolist(),
            "area_fraction": self.area[0, self.use].tolist(),
            "actual_north_absolute_fraction": (
                observed[0] / observed.sum(axis=0)
            ).tolist(),
            "counterflow_fraction": (self.opposed[self.use] / self.size).tolist(),
            "peak_counter_m3s": self.max_counter[self.use].tolist(),
        }
        return out

    def step(self, record, tr, geo, flow, dt):
        b = self.base
        ix = self.cells
        if self.clock[record] <= self.issue:
            Trial.step(self, record, tr, geo, flow, dt)
            if self.clock[record] == self.issue:
                self.start = self.area * b.bed[ix]
                self.patches = self.start.copy()
            return
        # Compute the reference once, then replace only the two local increments.
        water = tr.c[ix] * tr.v[ix] / 1000.0
        stock = b.bed[ix]
        Trial.step(self, record, tr, geo, flow, dt)
        ch = self.names
        top = geo.surface[record, ch] / tr.net.n[ch]
        v = tr.v[ix]
        if np.any(v <= 0.0) or np.any(top <= 0.0):
            raise ValueError("No wet support")
        q = flow[ch, 0] * (1.0 - self.frac) + flow[ch, 1] * self.frac
        inv = 1.0 / (v / tr.net.dx[ix])
        p = geo.perimeter[record, ch] * inv
        velocity = self.velocities(q * inv, p, geo.manning[ch], dt)
        rate_q = velocity * self.volume / inv
        self.total += np.abs(rate_q)
        opposed = rate_q[0] * rate_q[1] < 0
        self.opposed += opposed
        self.max_counter = np.maximum(
            self.max_counter, np.min(np.abs(rate_q), axis=0) * opposed
        )
        rate = b.ws * dt * top / v
        removed = water * -np.expm1(-rate)
        original = stock + removed - b.bed[ix]
        f = self.area
        deposit = deposits(self.test, f, self.r, self.volume, water, rate)
        tau = 9810.0 * (geo.manning[ch] * velocity) ** 2 * np.cbrt(p / self.r)
        capacity = dt * top * b.coefficient * f * np.maximum(tau / b.tau - 1.0, 0.0)
        out, self.patches = change(self.test, self.patches, capacity, deposit, f)
        fresh = water - deposit.sum(axis=0) + out.sum(axis=0)
        now = self.patches.sum(axis=0)
        self.max_error = max(
            self.max_error, float(np.abs(water + stock - now - fresh).max())
        )
        if (
            self.patches.min() < 0.0
            or fresh.min() < 0.0
            or not np.isfinite(now + fresh).all()
        ):
            raise ValueError("Negative mass")
        tr.c[ix] = 1000.0 * fresh / v
        b.eroded += float(out.sum() - original.sum())
        b.deposited += float(deposit.sum() - removed.sum())
        b.bed[ix] = now
        b.transferred = -1000.0 * float(b.bed.sum())
        for i, n in enumerate(SITES):
            if n in CHANNELS:
                self.stock[record, i] = now[self.labels == n].sum()
        self.min_c = min(self.min_c, float(tr.c[ix].min()))
        self.exposure[0] += out
        self.exposure[1] += deposit
        self.exposure[2] += tau > b.tau
        self.exposure[3] += tau
        if self.clock[record] == self.issue + 7 * 86400:
            self.half = self.patches.copy()


if __name__ == "__main__":
    w, out = map(Path, sys.argv[1:3])
    date = sys.argv[3]
    peak = areas(w, date)
    for mode in sys.argv[4:] or CASES:
        if mode not in CASES:
            raise ValueError("Unknown case")
        dest = out / mode
        dest.mkdir(exist_ok=True)

        def build(*args, test=mode):
            return Passage(test, peak, *args)

        print(mode, date, flush=True)
        run(w, dest, date, [7], factory=build, unaltered=False)
