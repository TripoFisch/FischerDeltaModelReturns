"""Sample four fixed positions without changing the water or heat calculation."""

import json
import multiprocessing as mp
import os
from pathlib import Path
from unittest.mock import patch

import numpy as np
from memory import SITES, digest, oq
from origin import KEYS, cross, load
from paired import baseline, effect

MODES = ("instrument", "registry", "saltpoint", "sedpoint")
HERE = Path(__file__).resolve().parent
RECEIPT = HERE / "chainage.json"


def place(label, r):
    s = r["distances_ft"]
    match label:
        case "instrument":
            return r["anchor"]["projected_ft"] if "anchor" in r else s["temperature"]
        case "registry":
            return s["temperature"]
        case "saltpoint":
            return s["ec"]
        case "sedpoint":
            return s.get("sediment", s["temperature"])
        case _:
            raise ValueError(label)


def setup(case, air):
    cfg, g, clock = case[2], case[4], case[7]
    issue = case[3]["issue"]
    locations = load(RECEIPT)["sites"]
    indices = np.flatnonzero((clock > issue) & (clock % 900 == 0))
    spec = {x["site"]: x for x in cfg["temp_checks"]}
    readings = {}
    placement = {}
    details = {}
    for label in MODES:
        targets = [{**spec[s], "distance": place(label, locations[s])} for s in SITES]
        points, missing = oq.sensors(g, targets, clock[indices], np.nan)
        assert not missing and [r.site for r in points] == list(SITES)
        placement[label] = points
        readings[label] = np.full((len(indices), len(points)), np.nan)
        details[label] = {}
        for s in points:
            n = int(g.net.n[s.column])
            end = g.net.length[s.column]
            raw = n * s.distance_m / end - 0.5
            a = int(g.net.first[s.column])
            assert a <= s.left <= s.right < a + n
            details[label][s.site] = {
                "channel": s.channel,
                "cells": n,
                "distance_m": s.distance_m,
                "left": s.left - a,
                "right": s.right - a,
                "weight": s.weight,
                "outside_centres": bool(raw < 0 or raw > n - 1),
            }
    step = air.step

    def sample(i, tr, *args):
        step(i, tr, *args)
        if i < indices[0] or (i - indices[0]) % 3:
            return
        slot = (i - indices[0]) // 3
        assert i == indices[slot]
        for name, sensors in placement.items():
            for j, p in enumerate(sensors):
                t = tr.c[p.left]
                readings[name][slot, j] = t + p.weight * (tr.c[p.right] - t)

    air.step = sample
    return clock[indices], readings, details


def capture(d):
    work, root, db, out = (Path(os.environ[k]) for k in ("W", "X", "REF", "U"))
    out = out / "instrument"
    keep = out / "restored"
    old = cross.inputs
    history = []

    def collect(case, packet, name):
        source, start, air = old(case, packet, name)
        history.append(setup(case, air))
        return source, start, air

    with patch.object(cross, "inputs", collect):
        cross.run((d, ("C",), work, root, db, keep))
    path, a, info = baseline(d, root)
    delta, control = effect(path, a, info, keep)
    assert not np.any(delta)
    (record,) = history
    ticks, metrics, points = record
    file = keep / (d + "-C.npz")
    old_receipt = load(file.with_suffix(".json"))
    with np.load(file) as z:
        packed = dict(z)
    np.testing.assert_array_equal(packed["times"], ticks)
    assert info["cycle"] < info["issue"] < int(ticks[0])
    for mode, values in metrics.items():
        assert np.isfinite(values).all() and values.shape == packed["future"].shape
        diff = values - packed["future"]
        n = int(info["supported_h"] * 4)
        for j, s in enumerate(SITES):
            points[mode][s]["rms_C"] = float(np.sqrt(np.mean(diff[:n, j] ** 2)))
            points[mode][s]["peak_C"] = float(np.max(abs(diff[:n, j])))
        target = out / mode / file.name
        np.savez(target, **{**packed, "future": values})
        fingerprint = digest(target)
        receipt = {**old_receipt, "array": fingerprint, "diagnostic": mode}
        target.with_suffix(".json").write_text(
            json.dumps(receipt, allow_nan=False) + "\n"
        )
        rec = {k: info[k] for k in ("cycle", "driver_sha256", "issue", "water")}
        rec.update(
            array=fingerprint,
            effect={
                "positions": points[mode],
                "restored": control["hash"],
                "chainage": digest(RECEIPT),
                "peak_response_C": float(abs(diff).max()),
            },
        )
        (out / mode / (d + "-forcing.json")).write_text(
            json.dumps(rec, allow_nan=False) + "\n"
        )
    print(d, "exact control and four noninteracting diagnostics", flush=True)


if __name__ == "__main__":
    dest = Path(os.environ["U"]) / "instrument"
    for label in (*MODES, "restored"):
        (dest / label).mkdir(parents=True, exist_ok=True)
    with mp.get_context("spawn").Pool(3) as workers:
        list(workers.imap_unordered(capture, KEYS, chunksize=1))
