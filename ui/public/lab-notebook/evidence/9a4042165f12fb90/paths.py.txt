"""Conserve settled mass while varying three individual paths to the same node."""

import json
import pickle
import sys
import time
from pathlib import Path

import numpy as np
from replay import DATES, REFERENCE, ROOT, Intervention, digest, signature

BRANCH = (120, 121, 264)
SITES = (117, *BRANCH)
LEGACY = Path(__file__).resolve().parents[1] / "delta_holland_mud_20261230/results.json"


def released(mask):
    if mask not in range(8):
        raise ValueError("Unregistered activation")
    return [v for i, v in enumerate(BRANCH) if mask & (1 << i)]


class Trial(Intervention):
    def __init__(self, mask, g, base, clock, issue):
        super().__init__("omit_end_alone", g, base, clock, issue)
        assert self.ports[102] == list(BRANCH)
        idx = [g.channel_ids.index(n) for n in BRANCH if n not in released(mask)]
        self.disabled = np.isin(g.net.channel_of, idx)
        self.columns = [g.net.channel_of == g.channel_ids.index(n) for n in SITES]
        self.stock = np.zeros((len(clock), len(self.columns)))
        self.geometry = None

    def step(self, record, tr, geo, flow, dt):
        super().step(record, tr, geo, flow, dt)
        if self.clock[record] < self.issue:
            return
        if self.geometry is None:
            self.geometry = [
                {
                    "id": n,
                    "cells": int(self.columns[i].sum()),
                    "length": float(tr.net.dx[self.columns[i]].sum()),
                    "cross_section": float(
                        tr.v[self.columns[i]].sum() / tr.net.dx[self.columns[i]].sum()
                    ),
                }
                for i, n in enumerate(SITES)
            ]
        self.stock[record] = [self.base.bed[ix].sum() for ix in self.columns]


def run(w, out, date, masks, factory=Trial, unaltered=True):
    from fdmr_plugins.dsm2 import operated_quality as oq
    from fdmr_runner import delta

    if date not in DATES or not set(masks) <= set(range(1, 8)):
        raise ValueError("Unsupported origin or activation")
    ref = json.loads(REFERENCE.read_bytes())["inputs"][date]
    earlier = json.loads(LEGACY.read_bytes())[date]["ledger"]["both"]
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
    times = clock[(clock % 900 == 0) | (clock == clock[0])]
    slots = [g.channel_ids.index(s["channel"]) for s in checks]
    sections = oq.surface_exchange.sections(ch, z, water)
    for mask in masks:
        start = time.monotonic()
        source, first, bed = oq.forcing(data, cfg, "ssc", g, clock)
        trial = factory(mask, g, bed, clock, ref["issue"])
        if mask == 7 or not unaltered:
            from node import observe

            manager = observe(g, clock, ref["issue"], out, date)
        else:
            from contextlib import nullcontext

            manager = nullcontext()
        with manager:
            layer, budget = oq.carry(
                "ssc",
                g,
                water,
                times,
                sections,
                (source, first, trial),
                first=1,
                checks=checks,
            )
        sha = signature(layer.channels)
        assert trial.initial == earlier["issue"] and budget["relative_error"] < 1e-7
        stock = trial.stock[clock >= ref["issue"]]
        if mask == 7 and unaltered:
            assert sha == earlier["channel_hash"] and budget == earlier["closure"]
        if not np.isfinite(stock).all() or stock.min() < 0:
            raise ValueError("Invalid stock")
        for i, n in enumerate(SITES):
            if i and n not in released(mask):
                assert np.diff(stock[:, i]).min() > -1.0e-9
        info = {
            "date": date,
            "sources": released(mask),
            "water": earlier["water"],
            "source": earlier["source"],
            "issue": trial.initial,
            "channel_hash": sha,
            "closure": budget,
            "geometry": trial.geometry,
            "stock_kg": {
                "issue": stock[0].tolist(),
                "final": stock[-1].tolist(),
                "net_gain": (stock[-1] - stock[0]).tolist(),
            },
        }
        path = out / (date + "-" + str(mask))
        np.savez(
            path.with_suffix(".npz"),
            times=times[times > ref["issue"]],
            sites=[s["site"] for s in checks],
            ssc=layer.channels[times > ref["issue"]][:, slots],
            stock=stock,
        )
        path.with_suffix(".json").write_text(json.dumps(info, indent=2) + "\n")
        print(
            date,
            mask,
            budget["relative_error"],
            round(time.monotonic() - start, 1),
            flush=True,
        )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], list(map(int, sys.argv[4:])))
