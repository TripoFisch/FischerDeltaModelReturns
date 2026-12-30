"""Conserved source and inherited-bed interventions on combined 268 hydraulics."""

import json
import pickle
import re
import sys
import time
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import momentum216
import numpy as np
import wet216
from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_runner import delta
from jointwater import inputs, transfer
from paths import Trial
from replay import DATES, REFERENCE, ROOT, digest, signature

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_franks_coupled_20261230" / "paired.json"
CASES = (
    "paired",
    "bare",
    "no_drain",
    "no_new",
    "old_local",
    "old_all",
    "seed_only",
    "old_arms",
)
LOCKED = ("old_local", "old_all", "old_arms")


class Inventory(Trial):
    """A retained deep layer is still in the system and in the sediment budget."""

    def __init__(self, mode, g, base, clock, issue):
        super().__init__(7, g, base, clock, issue)
        self.reserve = 0.0
        self.treatment = mode
        self.inherited = None
        self.mask = {
            "old_local": self.local,
            "old_all": np.ones_like(self.local),
            "old_arms": np.logical_or.reduce(self.columns[1:]),
        }.get(mode)

    def step(self, record, tr, geo, flow, dt):
        if self.clock[record] > self.issue and self.inherited is None:
            self.inherited = float(self.base.bed.sum())
            if self.mask is not None:
                self.reserve = float(self.base.bed[self.mask].sum())
                self.base.bed[self.mask] = 0.0
        super().step(record, tr, geo, flow, dt)

    @property
    def transferred(self):
        return self.base.transferred - 1000.0 * self.reserve

    def budget(self):
        record = self.base.budget()
        record["bed_kg"] += self.reserve
        return record


def alter(mode, cfg, source, first, clock, issue):
    pattern = cfg["sediment"]["inflows"]["drainage"]
    drains = {
        name for name in source.conc if any(re.fullmatch(p, name) for p in pattern)
    }
    assert drains
    if mode == "bare":
        first = 0.0
    if mode == "no_drain":
        assert all(np.all(source.conc[name] == 20.0) for name in drains)
        source = replace(
            source,
            conc={
                n: (np.zeros_like(v) if n in drains else v)
                for n, v in source.conc.items()
            },
        )
    elif mode in ("no_new", "seed_only"):

        def restrict(values):
            mask = clock > issue if mode == "no_new" else np.ones_like(clock, bool)
            return {name: np.where(mask, 0.0, v) for name, v in values.items()}

        source = replace(
            source, conc=restrict(source.conc), boundary=restrict(source.boundary)
        )
    return source, first, len(drains)


def params(mode, profiles):
    assert mode == "hydraulic"
    return wet216.ANGLES["deep_end_100"], None


def run(w, previous, work, day, modes):
    if day not in DATES or not set(modes) <= set(CASES):
        raise ValueError("Unregistered replay")
    ref = json.loads(REFERENCE.read_bytes())["inputs"][day]
    prior = json.loads(PRIOR.read_bytes())["cases"][day]
    baseline = prior["ledger"]["combined"]
    origin = w if day == "11-19" else w / day
    src = origin / "wired" / oq.INPUT
    file = origin / "network.pickle"
    if digest(src) != ref["input_sha256"] or digest(file) != ref["water_sha256"]:
        raise ValueError("Unexpected archive")
    with file.open("rb") as stream:
        g, water, ch, z = pickle.load(stream)
    data = json.loads(src.read_bytes())
    cfg = delta.load(ROOT / "regions/sf-bay-delta")
    checks = cfg["sediment_checks"]
    assert not (
        {r["site"] for r in checks} & {r["site"] for r in cfg["sediment"]["water"]}
    )
    clock = oq.clock_of(g, water)
    assert (
        ref["issue"] == data["issue"]
        and ref["issue"] in clock
        and np.all(np.diff(clock) == 300)
    )
    times = clock[(clock % 900 == 0) | (clock == clock[0])]
    slots = [g.channel_ids.index(s["channel"]) for s in checks]
    sections = oq.surface_exchange.sections(ch, z, water)
    new, override = transfer(g, water, inputs(previous, day), "wave100")
    assert override == prior["water_override"] and override["water_pass"]
    for mode in modes:
        start = time.monotonic()
        print(day, mode, flush=True)
        out = work / mode
        out.mkdir(exist_ok=True)
        source, first, bed = oq.forcing(data, cfg, "ssc", g, clock)
        source, first, count = alter(mode, cfg, source, first, clock, ref["issue"])
        trial = Inventory(mode, g, bed, clock, ref["issue"])
        with (
            patch.object(momentum216, "parameters", params),
            momentum216.observe(g, clock, ref["issue"], out, day, "hydraulic"),
        ):
            layer, budget = oq.carry(
                "ssc",
                g,
                new,
                times,
                sections,
                (source, first, trial),
                first=1,
                checks=checks,
            )
        sha = signature(layer.channels)
        log = json.loads((out / (day + "-routes.json")).read_bytes())
        assert (
            log["pool_updates"] == log["substeps"]
            and abs(sum(log["delta_kg_by_port"])) < 1.0e-7
        )
        assert budget["relative_error"] < 1.0e-7 and np.min(bed.bed) >= 0.0
        assert abs(
            budget["deposited_kg"] - budget["eroded_kg"] - budget["bed_kg"]
        ) < max(1.0, 1.0e-7 * budget["bed_kg"])
        if mode in ("paired", "no_new", *LOCKED):
            assert trial.initial == baseline["issue"]
        if mode == "paired":
            assert sha == baseline["channel_hash"] and budget == baseline["closure"]
        picked = times > ref["issue"]
        info = {
            "mode": mode,
            "first": float(first),
            "drain_count": count,
            "issue": trial.initial,
            "inherited_kg": trial.inherited,
            "retained_kg": trial.reserve,
            "channel_hash": sha,
            "closure": budget,
            "route": log,
            "water": override,
        }
        np.savez(
            out / (day + ".npz"),
            times=times[picked],
            sites=[s["site"] for s in checks],
            ssc=layer.channels[picked][:, slots],
            stock=trial.stock[clock >= ref["issue"]],
        )
        (out / (day + ".json")).write_text(
            json.dumps(info, allow_nan=False, indent=2) + "\n"
        )
        print(
            "done",
            day,
            mode,
            round(time.monotonic() - start, 1),
            budget["relative_error"],
            trial.reserve,
            flush=True,
        )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), sys.argv[4], sys.argv[5:] or CASES)
