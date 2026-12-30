"""Research-only paired bed interventions on the previously frozen solver water."""

import hashlib
import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REFERENCE = HERE.parent / "delta_mud_clock_20261230/report.json"
DATES = ("10-18", "11-02", "11-19")
SWITCHES = ("both", "neither", "local", "remote", "passive", "bypass")
TRIALS = ("mosaic", "shared", "slow")
FOLLOWUP = ("adjacent", "distant", "omit_start", "omit_end", "omit_end_alone")
MODES = SWITCHES + TRIALS + FOLLOWUP


def approaches(g):
    home = g.channel_ids.index(117)
    ids = np.array(g.channel_ids, dtype=object)
    a, b = np.asarray(g.net.up), np.asarray(g.net.down)

    def neighbours(node):
        return ((a == node) | (b == node)) & (ids != 117)

    p = neighbours(a[home])
    q = neighbours(b[home])
    if (p & q).any():
        raise ValueError("Parallel channels cannot be assigned to one mouth")
    ports = {
        int(g.node_ids[node]): ids[neighbours(node)].tolist()
        for node in (a[home], b[home])
    }
    return ports, {
        "adjacent": p | q,
        "distant": ~(p | q) & (ids != 117),
        "omit_start": ~p & (ids != 117),
        "omit_end_alone": ~q,
        "omit_end": ~q & (ids != 117),
    }


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def signature(a):
    return hashlib.sha256(a.astype("<f4").tobytes()).hexdigest()


def release(mode, stock, shear, limit, tau, depth, dt, local, patch=None):
    """Requested release in kg, truncated at the finite old stock."""
    if mode in ("shared", "mosaic"):
        fraction = np.array([0.6, 0.4])[:, None]
        threshold = np.array([0.14, 0.11])[:, None]
        potential = fraction * limit * np.maximum(shear / threshold - 1.0, 0.0)
        if mode == "mosaic":
            if patch is None:
                patch = fraction * stock
            actual = np.minimum(potential, patch)
            return actual.sum(axis=0), patch - actual
        return np.minimum(stock, potential.sum(axis=0)), None
    available = stock
    if mode == "slow":
        rate = np.divide(
            0.4 * np.sqrt(shear / 1000.0),
            depth,
            out=np.zeros_like(depth),
            where=depth > 0,
        )
        available = stock * -np.expm1(-dt * rate)
    possible = limit * np.maximum(shear / tau - 1.0, 0.0)
    out = np.minimum(available, possible)
    if mode in ("passive", "neither"):
        out.fill(0)
    elif mode == "local":
        out[~local] = 0
    elif mode in ("remote", "bypass"):
        out[local] = 0
    return out, None


class Intervention:
    def __init__(self, mode, g, base, clock, issue):
        self.base = base
        self.mode = mode
        self.clock = clock
        self.issue = issue
        self.local = g.net.channel_of == g.channel_ids.index(117)
        if mode in FOLLOWUP:
            self.ports, masks = approaches(g)
            self.disabled = ~masks[mode][g.net.channel_of]
        self.patch = None
        self.initial = None
        self.trace = np.zeros((len(clock), 5))

    @property
    def transferred(self):
        return self.base.transferred

    def budget(self):
        return self.base.budget()

    def step(self, record, tr, geo, flow, dt):
        b = self.base
        if self.clock[record] <= self.issue:
            b.step(record, tr, geo, flow, dt)
            if self.clock[record] == self.issue:
                self.initial = {
                    "bed": signature(b.bed),
                    "water": signature(tr.c),
                    "pool": signature(tr.cp),
                    "stock_kg": float(b.bed.sum()),
                    "local_kg": float(b.bed[self.local].sum()),
                }
            return
        net = tr.net
        ch = net.channel_of
        top = geo.surface[record, ch] / net.n[ch]
        cross = tr.v / net.dx
        frac = (np.arange(net.cells) - net.first[ch] + 0.5) / net.n[ch]
        q = flow[ch, 0] * (1.0 - frac) + flow[ch, 1] * frac
        inv = np.divide(1.0, cross, out=np.zeros_like(cross), where=cross > 0)
        shear = (
            9810.0
            * (geo.manning[ch] * q * inv) ** 2
            * np.cbrt(geo.perimeter[record, ch] * inv)
        )
        depth = np.divide(tr.v, top, out=np.zeros_like(top), where=top > 0)
        erosion, patch = release(
            self.mode,
            b.bed,
            shear,
            dt * top * b.coefficient,
            b.tau,
            depth,
            dt,
            self.local,
            self.patch,
        )
        if self.mode in FOLLOWUP:
            erosion[self.disabled] = 0.0
        suspended = tr.c * tr.v / 1000.0
        exponent = np.divide(
            -b.ws * dt * top, tr.v, out=np.zeros_like(top), where=tr.v > 0
        )
        deposit = suspended * -np.expm1(exponent)
        if self.mode == "passive":
            deposit.fill(0)
        if self.mode == "bypass":
            deposit[self.local] = 0
        if patch is None:
            b.bed -= erosion
            b.bed += deposit
        else:
            self.patch = patch + np.array([0.6, 0.4])[:, None] * deposit
            b.bed[:] = self.patch.sum(axis=0)
        if b.bed.min() < 0 or not np.isfinite(b.bed).all():
            raise ValueError("Invalid bed")
        tr.c[:] = np.divide(
            1000.0 * (suspended - deposit + erosion),
            tr.v,
            out=np.zeros_like(top),
            where=tr.v > 0,
        )
        b.eroded += float(erosion.sum())
        b.deposited += float(deposit.sum())
        b.transferred = -1000.0 * float(b.bed.sum())
        ix = self.local
        self.trace[record] = [
            erosion[ix].sum(),
            deposit[ix].sum(),
            b.bed[ix].sum(),
            float(shear[ix].mean()),
            float((suspended - deposit + erosion)[ix].sum()),
        ]


def replay(w, out, date, modes):
    from fdmr_plugins.dsm2 import operated_quality as oq
    from fdmr_runner import delta

    if date not in DATES or not set(modes) <= set(MODES):
        raise ValueError("Unregistered case")
    ref = json.loads(REFERENCE.read_bytes())["inputs"][date]
    origin = w if date == "11-19" else w / date
    src = origin / "wired" / oq.INPUT
    p = origin / "network.pickle"
    if digest(src) != ref["input_sha256"] or digest(p) != ref["water_sha256"]:
        raise ValueError("Unexpected archive")
    with p.open("rb") as stream:
        g, water, ch, z = pickle.load(stream)
    data = json.loads(src.read_bytes())
    cfg = delta.load(ROOT / "regions/sf-bay-delta")
    checks = cfg["sediment_checks"]
    if {r["site"] for r in checks} & {r["site"] for r in cfg["sediment"]["water"]}:
        raise ValueError("Input overlap")
    clock = oq.clock_of(g, water)
    assert (
        ref["issue"] == data["issue"]
        and ref["issue"] in clock
        and np.all(np.diff(clock) == 300)
    )
    idx = np.flatnonzero(clock > ref["issue"])
    times = clock[(clock % 900 == 0) | (clock == clock[0])]
    slots = [g.channel_ids.index(s["channel"]) for s in checks]
    sections = oq.surface_exchange.sections(ch, z, water)
    for mode in modes:
        started = time.monotonic()
        source, first, bed = oq.forcing(data, cfg, "ssc", g, clock)
        experiment = Intervention(mode, g, bed, clock, ref["issue"])
        layer, budget = oq.carry(
            "ssc",
            g,
            water,
            times,
            sections,
            (source, first, experiment),
            first=1,
            checks=checks,
        )
        sha = signature(layer.channels)
        if mode == "both" and sha != ref["sediment"]["channel_sha256"]:
            raise ValueError("Control differs from earlier replay")
        if experiment.initial is None:
            raise ValueError("Issue not reached")
        trace = experiment.trace[idx]
        err = (
            trace[-1, 2]
            - experiment.initial["local_kg"]
            - trace[:, 1].sum()
            + trace[:, 0].sum()
        )
        if abs(err) > 1e-5 or budget["relative_error"] > 1e-7:
            raise ValueError("Bed closure failure")
        path = out / (date + "-" + mode)
        info = {
            "mode": mode,
            "date": date,
            "source": ref["input_sha256"],
            "water": ref["water_sha256"],
            "issue": experiment.initial,
            "channel_hash": sha,
            "closure": budget,
            "local": {
                "erosion_kg": trace[:, 0].sum(),
                "deposition_kg": trace[:, 1].sum(),
                "final_stock_kg": trace[-1, 2],
                "error_kg": err,
            },
        }
        if mode in FOLLOWUP:
            info["ports"] = experiment.ports
        np.savez(
            path.with_suffix(".npz"),
            times=times[times > ref["issue"]],
            sites=[s["site"] for s in checks],
            ssc=layer.channels[times > ref["issue"]][:, slots],
            trace=trace,
        )
        path.with_suffix(".json").write_text(json.dumps(info, indent=2) + "\n")
        print(
            date,
            mode,
            budget["relative_error"],
            round(time.monotonic() - started, 1),
            flush=True,
        )


if __name__ == "__main__":
    replay(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4:] or MODES)
