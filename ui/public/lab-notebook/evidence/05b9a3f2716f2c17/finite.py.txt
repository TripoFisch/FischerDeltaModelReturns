"""Explore discretization of finite-bed exchange. These branches are research only."""
import csv
import hashlib
import json
from pathlib import Path
import pickle
import sys

import numpy as np
from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_plugins.transport.surface_exchange import FineBed
from fdmr_runner import delta

from check import CONFIG, ORIGIN, DAY, PRIOR, sha, score


PAIRS = "a0d03952e1464e3cd4ce8a665ab0d2fb0f07b2fd4f28d9c4a33486eb88ea31e0"
MODES = ("simultaneous", "quadrature", "combined", "ten")


def exchange(mobile, bed, potential, x):
    """Return suspended and settled masses. x is settling rate times duration."""
    decay = -np.expm1(-x)
    survival = np.divide(decay, x, out=np.ones_like(x), where=x > 0.)
    gain = potential * survival - mobile * decay
    change = np.minimum(gain, bed)
    return mobile + change, bed - change


def stress_excess(mid, half, scale):
    """Integrate over a cell, with a linear variation of flow from one face to the other."""
    s = half / np.sqrt(3.)
    return .5 * (np.maximum(scale * (mid - s)**2 - 1., 0.)
                 + np.maximum(scale * (mid + s)**2 - 1., 0.))


class Study(FineBed):
    def __init__(self, mode, params, net):
        super().__init__(params, net)
        self.mode = mode
        if mode not in MODES:
            raise ValueError(mode)
        ch = net.channel_of
        self.frac = (np.arange(net.cells) - net.first[ch] + .5) / net.n[ch]

    def step(self, record, tr, geometry, flow, dt):
        if self.mode == "ten":
            for _ in range(10):
                super().step(record, tr, geometry, flow, dt / 10)
            return
        net = tr.net
        ch = net.channel_of
        top = geometry.surface[record, ch] / net.n[ch]
        cross = tr.v / net.dx
        q = flow[ch, 0] * (1. - self.frac) + flow[ch, 1] * self.frac
        inv = np.divide(1., cross, out=np.zeros_like(cross), where=cross > 0)
        scale = 9810. * (geometry.manning[ch] * inv)**2 * np.cbrt(geometry.perimeter[record, ch] * inv) / self.tau
        if self.mode in ("quadrature", "combined"):
            excess = stress_excess(q, .5 * (flow[ch, 1] - flow[ch, 0]) / net.n[ch], scale)
        else:
            excess = np.maximum(scale * q ** 2 - 1., 0.)
        potential = dt * top * self.coefficient * excess
        mobile = tr.c * tr.v / 1000.
        x = np.divide(self.ws * dt * top, tr.v, out=np.zeros_like(top), where=tr.v > 0)
        if self.mode == "quadrature":
            erosion = np.minimum(self.bed, potential)
            deposit = mobile * -np.expm1(-x)
            self.bed += deposit - erosion
            updated = mobile - deposit + erosion
        else:
            updated, self.bed = exchange(mobile, self.bed, potential, x)
        if np.any(self.bed < 0) or np.any(updated < 0):
            raise ValueError("negative component")
        tr.c[:] = np.divide(1000 * updated, tr.v, out=np.zeros_like(top), where=tr.v > 0)
        self.transferred = -1000. * float(self.bed.sum())

    def budget(self):
        # The simultaneous method identifies the net change, not the gross turnover.
        return dict(bed_kg=float(self.bed.sum()))


def summarize(pairs, candidate):
    if sha(pairs) != PAIRS:
        raise ValueError("different gauge pairs")
    with pairs.open() as f:
        rows = list(csv.DictReader(f))
    records = {}
    for site in sorted({r["site"] for r in rows}):
        data = [r for r in rows if r["site"] == site]
        t = np.array([int(r["t"]) for r in data])
        obs = np.array([float(r["observed"]) for r in data])
        values = {k: np.array([float(r[k]) for r in data]) for k in ("held", "baseline")}
        values["trial"] = np.array([candidate[(int(r["t"]), int(r["column"]))] for r in data])
        cases = {"full": t > ORIGIN, "hourly": t % 3600 == 0,
                 "first": t <= ORIGIN + 7*DAY, "later": t > ORIGIN + 7*DAY}
        for period, mask in cases.items():
            records.setdefault(period, {})[site] = {
                "count": int(mask.sum()), **{k: score(v[mask], obs[mask]) for k, v in values.items()}}
    overview = {k: {method: {metric: float(np.mean([st[method][metric] for st in stations.values()]))
                             for metric in ("mae", "rmse")} for method in ("held", "baseline", "trial")}
                for k, stations in records.items()}
    return records, overview


def inputs(directory, folder):
    receipt = json.loads(PRIOR.read_bytes())
    with (directory / "network.pickle").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != receipt["local_cache_sha256"]:
            raise ValueError("local solver cache changed")
        f.seek(0)
        grid, water, channels, z = pickle.load(f)
    if sha(folder / oq.INPUT) != receipt["inputs"]["input_sha256"]:
        raise ValueError("different boundary vectors")
    forcing = json.loads((folder / oq.INPUT).read_bytes())
    cfg = delta.load(CONFIG.parent)
    clock = oq.clock_of(grid, water)
    times = clock[(clock % oq.STEP == 0) | (clock == clock[0])]
    geometry = oq.surface_exchange.sections(channels, z, water)
    prepared = oq.forcing(forcing, cfg, "ssc", grid, clock)
    return grid, water, times, geometry, prepared, cfg["sediment"]["scalars"]


def run(mode, directory, folder, out):
    g, w, times, geometry, (src, start, _), params = inputs(directory, folder)
    run, budget = oq.carry("ssc", g, w, times, geometry, (src, start, Study(mode, params, g.net)), first=1)
    with (out / "pairs.csv").open() as f:
        cols = sorted({int(r["column"]) for r in csv.DictReader(f)})
    candidate = {(int(t), c): float(run.channels[i, c]) for i, t in enumerate(times) for c in cols}
    records, overview = summarize(out / "pairs.csv", candidate)
    result = dict(method=mode, pairs=PAIRS, budget=budget, aggregate=overview, sites=records,
                  digest=hashlib.sha256(run.channels.astype("<f4").tobytes()).hexdigest())
    (out / (mode + ".json")).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(mode, overview["full"], budget["relative_error"], result["digest"])


if __name__ == "__main__":
    run(sys.argv[1], *map(Path, sys.argv[2:]))
