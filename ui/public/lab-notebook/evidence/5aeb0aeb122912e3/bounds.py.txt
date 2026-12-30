"""Broad sensitivity to incoming drain heat, no calibration or forecast."""

import json
import multiprocessing as mp
import re
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import local_exchange as exchange
import numpy as np
from branches import KEYS, connect, load, readings
from paired import SITES, study

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_heat_branches_20261230"
MODES = ("cool", "warm")


def shift(x, q, t, issue, delta):
    mask = (t > issue) & (q > 0)
    y = np.where(mask, np.clip(x + delta, 0.0, 40.0), x)
    v = np.where(mask, q * 300.0, 0.0)
    return y, float(v.sum()), float(v @ (y - x) * exchange.heat.RHO_CP)


def one(job):
    def alter(case, packet, src, air, mode, meta):
        rec = exchange.modify(case, packet, src, air, "base", meta)
        _, _, cfg, _, g, w, _, clock = case
        ports = 0
        volume = energy = 0.0
        patterns = cfg["temperature"]["inflows"]["drainage"]
        for j, name in enumerate(g.qext_names):
            if not any(re.fullmatch(p, name) for p in patterns):
                continue
            ports += 1
            x = src.conc[name].astype(float)
            q = w.qext[:, j].astype(float)
            y, v, e = shift(x, q, clock, packet["issue"], -5.0 if mode == "cool" else 5.0)
            volume += v
            energy += e
            if v:
                src.conc[name] = y
        rec.update(volume=volume, energy=energy, ports=ports)
        return rec

    # Reuse experiment driver, injecting the two new source perturbations only.
    original = exchange.modify

    def handler(case, packet, src, air, mode, meta):
        with patch.object(exchange, "modify", original):
            return alter(case, packet, src, air, mode, meta)

    with patch.object(exchange, "modify", handler):
        exchange.simulate(job)


def measure(e, cold, hot):
    assert len(e) and np.isfinite(e + cold + hot).all()

    def rms(x):
        return float(np.sqrt(np.mean(x * x)))

    lower = np.minimum(np.minimum(cold, hot), 0.0)
    upper = np.maximum(np.maximum(cold, hot), 0.0)
    optimal = e + np.clip(-e, lower, upper)
    return {
        "n": len(e),
        "original": rms(e),
        "cool": rms(e + cold),
        "warm": rms(e + hot),
        "optimistic": rms(optimal),
        "inside": int(np.sum(optimal == 0.0)),
        "cool_mean": float(cold.mean()),
        "warm_mean": float(hot.mean()),
        "opposite": int(np.sum((cold > 1.0e-5) | (hot < -1.0e-5))),
    }


def book(x, ref, out):
    old = load(PRIOR / "rivers.json")
    results = {}
    with closing(connect(ref)) as db:
        for d in KEYS:
            _, a, n, arms, rec = study(d, x, out, MODES)
            t = a["times"][:n]
            rec["sites"] = {}
            for j, s in enumerate(SITES):
                if s not in old[d]["sites"]:
                    continue
                readings_s = readings(db, s, rec["issue"] + 1, int(t[-1]))
                obs = np.array([readings_s.get(u, (np.nan, None))[0] for u in t])
                ok = np.isfinite(obs)
                e = (a["base"][:n, j].astype(float) - obs)[ok]
                r = measure(e, arms["cool"][:n, j][ok], arms["warm"][:n, j][ok])
                assert (
                    r["n"] == old[d]["sites"][s]["n"]
                    and abs(r["original"] - old[d]["sites"][s]["base"]["original"]) < 1.0e-10
                )
                rec["sites"][s] = r
            results[d] = rec
    (out / "bounds.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    args = tuple(map(Path, sys.argv[1:]))
    for mode in MODES:
        (args[-1] / mode).mkdir(exist_ok=True)
    jobs = [(d, m, *args) for m in MODES for d in KEYS]
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(one, jobs, chunksize=1))
    book(*args[1:])
