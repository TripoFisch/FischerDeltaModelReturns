"""Reconstruct upstream heat once, then run the unmodified physical solver."""

import hashlib
import json
import multiprocessing as mp
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from flow_map import history, transfer
from measure import connect
from memory import SITES, digest, donor, pass_water, readings, snapshot
from network import FOLDS, HISTORY
from routing import apply
from trace_heat import KEYS, load

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "delta_heat_flux_20261230"
ARMS = ("base", "U", "Q", "C", "C0", "C1", "C2")


def coherent(residual):
    a = np.asarray(residual, dtype=float)
    ms = float(np.mean(a * a))
    return min(1.0, float(np.mean(a)) ** 2 / ms) if ms else 0.0


def combine(operator, indices, deltas, stable, retain, mode):
    v = deltas.copy()
    info = []
    for j, x in enumerate(indices):
        keep = np.arange(len(indices)) != j
        prior = 0.0
        if mode == "C" and keep.sum() >= 2:
            field, _ = transfer(operator, list(indices[keep]), deltas[keep])
            prior = float(field[x])
        weight = 1.0 if mode == "U" else stable[j] * (retain[j] if mode == "C" else 1.0)
        v[j] = weight * deltas[j] + (1.0 - weight) * prior
        info.append(
            {
                "input": float(deltas[j]),
                "stable": float(stable[j]),
                "retained": float(retain[j]),
                "independent": prior,
                "direct": float(weight),
                "adjusted": float(v[j]),
            }
        )
    field, gap = transfer(operator, list(indices), v)
    return field, gap, info


def compute(job):
    day, modes, work, root, db, out = job
    ref, sha, cfg, data, g, w, _, clock = case = load(day, work, root / "season" / "09-18")
    baseline = json.loads((OLD / "initialization.json").read_bytes())["records"][day]
    cut = int(HISTORY / g.dt)
    end = len(clock) - 1
    restart = int(clock[cut])
    issue = data["issue"]
    assert restart == baseline["restart"] and sha == baseline["water"] and end % 3 == 0
    columns = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    cols = [columns[s] for s in SITES]
    past, state, budget = pass_water(case, 1, cut)
    assert budget == baseline["early"]
    sources = {}
    strength = {}
    with closing(connect(db)) as conn:
        for name, col in columns.items():
            raw = readings(conn, name, int(clock[0]), restart)
            sources[name] = donor(raw, restart, past[:, col])
            assert sources[name] == baseline["donors"][name]
            if "difference" in sources[name]:
                strength[name] = coherent(
                    [y - past[(t - clock[0]) // 900, col].item() for t, (y, _) in raw.items()]
                )
    ops, arrival, _, paired, _, _ = history(g, w, cut)
    volumes = np.r_[np.bincount(g.net.channel_of, state.v), state.vp]
    t = clock[cut : end + 1 : 3]
    later = t > issue
    assert t[0] == restart and t[-1] == clock[-1] and (t == issue).sum() == 1
    for mode in modes:
        omitted = FOLDS[int(mode[-1])] if mode[-1].isdigit() else ()
        names = [s for s in SITES if s in strength and s not in omitted]
        start = snapshot(state)
        record = {
            "issue": issue,
            "restart": restart,
            "water": sha,
            "omit": omitted,
            "donors": [],
            "early": budget,
        }
        if mode != "base":
            ix = np.array([columns[s] for s in names])
            d = np.array([sources[s]["difference"] for s in names])
            consistency = np.array([strength[s] for s in names])
            renewal = np.maximum(0.0, arrival[ix] - paired[ix])
            assert min(volumes[ix]) > 0
            retention = np.exp(-renewal * HISTORY / volumes[ix])
            field, gap, stats = combine(ops["U"], ix, d, consistency, retention, mode[0])
            trial, change = apply(g.net, state, volumes, field[: len(volumes)])
            assert trial is not None
            start = trial
            record.update(change=change, gap=gap, donors=names, terms=dict(zip(names, stats, strict=True)))
        water, _, final = pass_water(case, cut, end, start)
        record["budget"] = final
        # The restart copy at t0 in pass_water is a placeholder. Use only later records.
        if mode == "base":
            v = np.concatenate((past, water[1:]))
            pin = ref["runs"]["control"]["sha256"] if day == "09-18" else ref["heat_sha256"]
            assert hashlib.sha256(v.astype("<f4").tobytes()).hexdigest() == pin
            record["control"] = pin
        tail = water[~later][-100:, cols]
        if mode in ("base", "U"):
            path = root / "heatflux" / (day + "-early.npz")
            assert digest(path) == baseline["arrays"]
            with np.load(path, allow_pickle=False) as check:
                np.testing.assert_array_equal(check["all" if mode == "base" else "availableU"], tail)
        tag = day + "-" + mode
        p = out / (tag + ".npz")
        np.savez(p, times=t[later], future=water[later][:, cols], warm=tail, sites=SITES)
        record["array"] = digest(p)
        (out / (tag + ".json")).write_text(json.dumps(record, allow_nan=False) + "\n")
        print(day, mode, flush=True)
    return day


if __name__ == "__main__":
    args = tuple(map(Path, sys.argv[1:]))
    jobs = [(d, m, *args) for m in (("base", "U"), ("Q", "C"), ("C0",), ("C1",), ("C2",)) for d in KEYS]
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(compute, jobs, chunksize=1))
