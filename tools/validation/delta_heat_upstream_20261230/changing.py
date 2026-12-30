"""Use contemporaneous tributary mixtures and finite memories at arrival."""

import json
import multiprocessing as mp
import sys
from pathlib import Path

import numpy as np
from freeport import advance
from mixture import KEYS, issue_data, load


def departure(temp, q, end):
    z = temp[end : end + 24]
    f = q[end : end + 24]
    good = np.isfinite(z) & np.isfinite(f) & (f > 0.0)
    if good.sum() < 18:
        return None
    return float(np.mean(f[good])), float(np.average(z[good], weights=f[good]))


def parts(history, wet, path, anchor, lead):
    records = {}
    for k, v in path.items():
        row = departure(history[k], wet[k], max(v["lag_h"] - lead, 0))
        if row is None:
            return None
        flow, temp = row
        contrast = (temp - anchor) * v["decay"]
        records[k] = {"rate": flow, "contrast": contrast}
    total = sum(v["rate"] for v in records.values())
    for v in records.values():
        v["weight"] = v["rate"] / total
    return records


def memory(hours, tau):
    return float(np.exp(-max(0, hours - tau) / tau))


def change(history, wet, anchor, constant, paths, weights, prior):
    result = {}
    detail = {}
    for mode, name in (("branch", "mixed"), ("fast", "mixed_fast")):
        path = paths[mode]
        current = parts(history, wet, path, anchor, 0)
        targets = []
        mixed = prior[mode].copy()
        share = mixed.copy()
        fade = mixed.copy()
        fixed = mixed.copy()
        for i in range(len(mixed)):
            lead = 24 * (i + 1)
            future = parts(history, wet, path, anchor, lead)
            targets.append(future)
            factors = {k: memory(lead, v["lag_h"]) for k, v in path.items()}
            fixed[i] = (
                anchor
                - constant
                + sum(factors[k] * weights[k] * v["decay"] * (v["change"][i] or 0.0) for k, v in path.items())
            )
            if not current or not future:
                continue
            d = {
                k: future[k]["weight"] * future[k]["contrast"] - current[k]["weight"] * current[k]["contrast"]
                for k in path
            }
            mixed[i] = anchor - constant + sum(d.values())
            fade[i] = anchor - constant + sum(v * factors[k] for k, v in d.items())
            share[i] = (
                anchor
                - constant
                + sum((future[k]["weight"] - current[k]["weight"]) * current[k]["contrast"] for k in path)
            )
        detail[mode] = {"arrival": current, "later": targets}
        result[name] = mixed
        if mode == "branch":
            result.update(share=share, fade=fade, fixed_fade=fixed)
    return result, {"mixtures": detail}


def prepare(work, root, db, out):
    prior = load(out / "supply.json")["starts"]
    stores = {}
    for k in KEYS:
        rec = issue_data(work, root, db, k, change)
        for name, val in prior[k].items():
            if name in ("scores", "delta"):
                for m, v in val.items():
                    assert rec[name][m] == v
            else:
                assert rec[name] == val
        stores[k] = {"mixtures": rec["mixtures"]}
        for name in ("scores", "delta"):
            stores[k][name] = {m: v for m, v in rec[name].items() if m not in prior[k][name]}
    (out / "mix.json").write_text(json.dumps(stores, indent=2, allow_nan=False) + "\n")
    for k in stores[KEYS[0]]["scores"]:
        print(k, np.mean([r["scores"][k]["rmse"] for r in stores.values()]), flush=True)


def solver(job):
    day, w, x, db, out = job
    rec = load(out / "mix.json")[day]
    advance(day, w, x, db, out / "second", {"delta": {"river": rec["delta"]["mixed"]}})
    print(day, flush=True)


if __name__ == "__main__":
    args = tuple(map(Path, sys.argv[1:]))
    prepare(*args)
    (args[-1] / "second").mkdir(exist_ok=True)
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(solver, [(d, *args) for d in KEYS]))
