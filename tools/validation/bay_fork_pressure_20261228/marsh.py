"""Conservative filling and draining of a share of the existing tidal prism."""

import json
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def curve(profile, levels, mode, z, v):
    """Build S(V) from the same pre-issue hydraulic storage curve in both arms."""
    kind = "dwr" if mode == "two_m" else "lidar"
    dz = {"higher": 0.15, "lower": -0.15}.get(mode, 0.0)
    levels = np.asarray(levels) + dz
    area = np.array(profile["bank_m2"][kind], float)
    # The axial solver distributes volume equally. Use one common
    # bank share so each cell keeps exactly its original storage change.
    share = area.sum(1) / (area.sum(1) + sum(profile["core_m2"]))
    fraction = np.broadcast_to(share[:, None], area.shape).copy()
    if mode in ("control", "neutral"):
        fraction[:] = 0.0
    n = len(profile["core_m2"])
    bins = np.linspace(z.min(), z.max(), 64)
    # Average over a band to avoid fitting an individual flood or ebb.
    x = np.array([v[abs(z - t) < 0.05].mean() / n for t in bins])
    x = np.maximum.accumulate(x)
    assert np.isfinite(x).all() and x[0] > 0
    ix = np.r_[True, np.diff(x) > 0.0]
    x, bins = x[ix], bins[ix]
    mid = 0.5 * (bins[1:] + bins[:-1])
    f = np.column_stack([np.interp(mid, levels, r, left=0) for r in fraction.T])
    # Add one extrapolation segment for high water. Below the pre-issue
    # minimum, retain no bank volume. Nothing here fits later observations.
    x = np.r_[x, 2 * x[-1]]
    slope = np.vstack([f, f[-1]])
    s = np.vstack([np.zeros(n), np.cumsum(slope * np.diff(x)[:, None], axis=0)])
    assert np.all(s >= 0) and np.all(s < x[:, None]) and np.max(slope) < 1.0
    return x, s, slope


def storage(table, v):
    x, s, slope = table
    if v <= x[0]:
        return np.zeros(s.shape[1])
    assert v <= x[-1]
    i = int(np.searchsorted(x, v)) - 1
    return s[i] + slope[i] * (v - x[i])


def exchange(bank, stored, core, mobile, target):
    # Transfer tracer at the donor concentration in either direction.
    diff = target - stored
    ratio = np.divide(bank, stored, out=np.zeros_like(bank), where=stored > 0.0)
    mass = diff * np.where(diff >= 0.0, core, ratio)
    newbank = np.where(target > 0, bank + mass, 0.0)
    newcore = (core * mobile - (newbank - bank)) / (mobile - diff)
    return newbank, newcore


class Marsh:
    def __init__(self, tr, g, mode, case, issue, water):
        data = json.loads((HERE / "marsh-geometry.json").read_bytes())
        self.tr = tr
        self.mode = mode
        self.rows = {}
        self.series = []
        self.maximum = 0.0
        self.drift = 0.0
        self.original = tr.step
        self.read = tr.at
        with np.load(case + "-faces.npz") as f:
            for ch in (489, 490):
                j = g.channel_ids.index(ch)
                assert tr.tidal_return is None or tr.tidal_return.host != j
                n = int(tr.net.n[j])
                cells = np.arange(tr.net.first[j], tr.net.last[j] + 1)
                z = f["z"][: issue + 1, list(f["ids"]).index(ch)].mean(1)
                v = water.volume[: issue + 1, j].astype(float)
                table = curve(data[str(ch)], data["stages"], mode, z, v)
                s = storage(table, v[-1] / n)
                assert len(s) == n
                self.rows[j] = [table, cells, s, s * tr.c[cells], tr.c[cells].copy()]
        if mode != "control":
            tr.step = self.step
            tr.at = self.sample

    def sample(self, j, x, **kwargs):
        if j not in self.rows:
            return self.read(j, x, **kwargs)
        _, cells, _, _, core = self.rows[j]
        old = self.tr.c[cells]
        self.tr.c[cells] = core
        try:
            return self.read(j, x, **kwargs)
        finally:
            self.tr.c[cells] = old

    def step(self, w):
        tr = self.tr
        volume = w.volume.astype(float).copy()
        # Keep the previous step's stored water out of both ends of this step.
        # This preserves the hydraulic volume increment and every flux.
        for j, (_, cells, s, bank, core) in self.rows.items():
            tr.v[cells] -= s
            tr.c[cells] = core
            volume[j] -= s.sum()
            assert volume[j] > 0 and min(tr.v[cells]) > 0
        n = self.original(replace(w, volume=volume))
        log = []
        for j, row in self.rows.items():
            table, cells, s, bank, _ = row
            v = float(w.volume[j]) / len(cells)
            new = storage(table, v)
            mobile = tr.v[cells]
            assert max(abs(mobile + s - v)) < 1e-7
            before = tr.c[cells] * mobile + bank
            mass, c = exchange(bank, s, tr.c[cells], mobile, new)
            assert min(mass) >= -1e-8 and min(c) >= 0 and np.isfinite(c).all()
            after = mass + c * (v - new)
            self.maximum = max(self.maximum, float(new.max() / v))
            self.drift = max(
                self.drift, float(np.max(abs(after - before) / np.maximum(1, before)))
            )
            row[2:] = [new, mass, c]
            tr.v[cells] = v
            tr.c[cells] = after / v
            log.extend(
                [
                    new.sum(),
                    (new - s).sum(),
                    mass.sum(),
                    (mass - bank).sum(),
                    float(c.mean()),
                ]
            )
        self.series.append(log)
        return n

    def results(self):
        assert self.drift < 1e-10 and self.maximum < 1.0
        return {"max_bank_fraction": self.maximum, "max_transfer_error": self.drift}
