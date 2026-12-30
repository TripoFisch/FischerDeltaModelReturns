"""Diagnostic two-zone deposition and shear on the frozen Sturgeon network."""

import json
import sys
from pathlib import Path

import numpy as np
from forms import CHANNELS, LEGACY
from paths import SITES, Trial, run
from replay import digest

GEOMETRY = Path(__file__).with_name("geometry.json")
SCENARIOS = ("uniform", "shared", "split", "settle", "higher", "exclude_pool")


def partitions(f, r):
    """Return water and discharge shares and the stress multipliers."""
    if (r <= 0).any() or (f < 0).any():
        raise ValueError("Invalid dimensions")
    volume = f * r
    capacity = f * r ** (5.0 / 3.0)
    normal = capacity.sum(axis=0)
    flux = capacity / normal
    factor = r / normal**2
    if not np.allclose(volume.sum(axis=0), 1.0) or not np.allclose(f.sum(axis=0), 1.0):
        raise ValueError("Volume duplicated or omitted")
    return volume, flux, factor


def change(mode, available, capacity, settle, area):
    if mode == "shared":
        limited = np.minimum(available.sum(axis=0), capacity.sum(axis=0))
        out = capacity * np.divide(
            limited,
            capacity.sum(axis=0),
            out=np.zeros_like(limited),
            where=capacity.sum(axis=0) > 0.0,
        )
        left = available.sum(axis=0) - limited
        return out, area * left + settle
    out = np.minimum(available, capacity)
    return out, available - out + settle


def deposits(mode, f, r, v, suspended, amount):
    if mode == "settle":
        return suspended * v * (-np.expm1(-amount / r))
    return suspended * f * (-np.expm1(-amount))


class Shelf(Trial):
    def __init__(self, mode, mask, g, base, clock, issue):
        super().__init__(mask, g, base, clock, issue)
        self.test = mode
        self.cut = mode if mode in ("higher", "exclude_pool") else "zero"
        maps = json.loads(GEOMETRY.read_bytes())
        assert digest(LEGACY) == maps["receipt"]["reference_sha256"]
        columns = [g.channel_ids.index(n) for n in CHANNELS]
        self.cells = np.concatenate(
            [np.flatnonzero(g.net.channel_of == j) for j in columns]
        )
        bands = [row for n in CHANNELS for row in maps["profiles"][self.cut][str(n)]]
        if len(bands) != len(self.cells):
            raise ValueError("Grid changed")
        self.area = np.array([b["area"] for b in bands]).T
        self.r = np.array([b["relative_depth"] for b in bands]).T
        if mode == "uniform":
            self.r.fill(1.0)
        self.volume, self.flow, self.stress = partitions(self.area, self.r)
        self.names = g.net.channel_of[self.cells]
        self.labels = np.array(g.channel_ids, dtype=object)[self.names].astype(int)
        self.frac = (self.cells - g.net.first[self.names] + 0.5) / g.net.n[self.names]
        self.exposure = np.zeros((4, 2, len(bands)))
        self.size = len(self.clock[self.clock > self.issue])
        self.max_error = 0.0
        self.min_c = np.inf
        self.patches = None
        self.half = None

    def step(self, record, tr, geo, flow, dt):
        b = self.base
        ix = self.cells
        if self.clock[record] <= self.issue:
            super().step(record, tr, geo, flow, dt)
            if self.clock[record] == self.issue:
                self.start = self.area * b.bed[ix]
                self.patches = self.start.copy()
            return
        # Compute the reference once, then replace only the two local increments.
        water = tr.c[ix] * tr.v[ix] / 1000.0
        stock = b.bed[ix]
        super().step(record, tr, geo, flow, dt)
        ch = self.names
        top = geo.surface[record, ch] / tr.net.n[ch]
        v = tr.v[ix]
        if np.any(v <= 0.0) or np.any(top <= 0.0):
            raise ValueError("No wet support")
        q = flow[ch, 0] * (1.0 - self.frac) + flow[ch, 1] * self.frac
        inv = 1.0 / (v / tr.net.dx[ix])
        shear = (
            9810.0
            * (geo.manning[ch] * q * inv) ** 2
            * np.cbrt(geo.perimeter[record, ch] * inv)
        )
        rate = b.ws * dt * top / v
        removed = water * -np.expm1(-rate)
        original = stock + removed - b.bed[ix]
        f = self.area
        deposit = deposits(self.test, f, self.r, self.volume, water, rate)
        tau = self.stress * shear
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

    def budget(self):
        result = super().budget()
        eroded, settled, active, shear = self.exposure
        delta = self.patches - self.start
        error = delta + eroded - settled
        if self.max_error > 1.0e-7 or abs(error.sum(axis=0)).max() > 1.0e-6:
            raise ValueError("Exchange ledger")
        if self.test != "shared" and abs(error).max() > 1.0e-6:
            raise ValueError("Patch ledger")
        data = {}
        for n in CHANNELS:
            mask = self.labels == n

            def combine(terms, mode=mask):
                return terms[:, mode].sum(axis=1)

            data[str(n)] = {
                "area": self.area[:, mask].mean(axis=1).tolist(),
                "flow_share": self.flow[:, mask].mean(axis=1).tolist(),
                "volume_share": self.volume[:, mask].mean(axis=1).tolist(),
                "stress_pa": (shear[:, mask] / self.size).mean(axis=1).tolist(),
                "active": (active[:, mask] / self.size).mean(axis=1).tolist(),
                "initial_kg": combine(self.start).tolist(),
                "day7_kg": combine(self.half).tolist(),
                "end_kg": combine(self.patches).tolist(),
                "gain_kg": combine(delta).tolist(),
                "deposited_kg": combine(settled).tolist(),
                "eroded_kg": combine(eroded).tolist(),
            }
        result["shelf"] = {
            "test": self.test,
            "peak_cell_residual_kg": self.max_error,
            "peak_cumulative_kg": abs(error.sum(axis=0)).max(),
            "min_concentration": self.min_c,
            "areas": data,
        }
        return result


def execute(w, out, date, modes):
    for mode in modes:
        if mode not in SCENARIOS:
            raise ValueError("Not registered")
        dest = out / mode
        dest.mkdir(exist_ok=True)

        def build(*args, test=mode):
            return Shelf(test, *args)

        print(mode, date, flush=True)
        run(w, dest, date, [7], factory=build, unaltered=False)


if __name__ == "__main__":
    execute(
        Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4:] or SCENARIOS
    )
