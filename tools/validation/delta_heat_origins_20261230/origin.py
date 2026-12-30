"""Direct heat replays. Earlier data for candidate forecasts, separate late diagnostics."""

import json
import multiprocessing as mp
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import cross
import numpy as np
from attribution import daily
from changing import parts
from imports import quarters
from memory import RHO_CP
from mixture import (
    KEYS,
    PULSE,
    SITES_BY_REACH,
    connect,
    day_mean,
    hours,
    load,
    readings,
    upstream,
)
from pulse import inject

PREVIOUS = PULSE.parent / "delta_heat_upstream_20261230"
DIAGNOSTIC = ("daily", "subdaily")
FORECAST = ("share", "anchor")


def earlier(db, issue, day, constant):
    source = load(PREVIOUS / "supply.json")["starts"][day]
    mix = load(PREVIOUS / "mix.json")[day]
    assert source["issue"] == issue and source["cycle"] < issue
    with closing(connect(db)) as conn:
        fpt = readings(conn, "FPT", issue - 604800 + 900, issue)
        assert fpt and max(fpt) <= issue
        z = day_mean(hours(list(fpt), [v[0] for v in fpt.values()], issue), 0)
        if z is None:
            z = fpt[max(fpt)][0] if issue - max(fpt) <= 14400 else constant
        temp, discharge = {}, {}
        for k, s in SITES_BY_REACH.items():
            temp[k], r = upstream(conn, s, "water_temperature", issue)
            discharge[k], q = upstream(conn, s, "discharge", issue)
            assert source["records"][k] == {"temperature": r, "flow": q}
            assert r["last"] <= issue and q["last"] <= issue
    path = source["path"]["branch"]
    now = parts(temp, discharge, path, z, 0)
    assert now and now == mix["mixtures"]["branch"]["arrival"]
    share = []
    for i in range(14):
        future = parts(temp, discharge, path, z, (i + 1) * 24)
        assert future and future == mix["mixtures"]["branch"]["later"][i]
        share.append(
            z - constant + sum((future[k]["weight"] - now[k]["weight"]) * now[k]["contrast"] for k in path)
        )
    anchor = [z - constant] * 14
    assert anchor == source["delta"]["anchor"] and share == mix["delta"]["share"]
    return {"anchor": anchor, "share": share}


def measured(v, obs, constant):
    items = daily(v, obs, constant)
    average = np.array([r["delta"] or 0.0 for r in items])[np.arange(len(v)) // 96]
    active = np.array([r["delta"] is not None for r in items])[np.arange(len(v)) // 96]
    detailed = np.where(active & np.isfinite(obs), obs - constant, average)
    return items, average, detailed


def restrict(increment, active):
    assert len(active) == 3 * len(increment)
    return np.where(active > 0, np.repeat(increment, 3), 0.0)


def simulate(job):
    day, mode, work, root, db, out = job
    folder = out / mode
    meta = load(PULSE / "pulses.json")[day]["meta"]
    old = cross.inputs
    info = {}

    def adjust(case, packet, name):
        src, t0, air = old(case, packet, name)
        _, water, _, _, g, w, _, clock = case
        issue = packet["issue"]
        assert issue == meta["issue"] and water == meta["water"] and g.dt == 300
        n = int(meta["supported_h"] * 4)
        at = np.searchsorted(clock, issue)
        assert clock[at] == issue and g.qext_names.count("sac") == 1
        k = g.qext_names.index("sac")
        sl = slice(at + 1, at + 1 + 3 * n)
        t = clock[sl][2::3]
        np.testing.assert_array_equal(t, issue + 900 * np.arange(1, n + 1))
        q = w.qext[sl, k].astype(float)
        vol = quarters(q[:, None])
        constant = src.conc["sac"][sl]
        ix = (t - packet["start"]) // 900
        expected = np.array(packet["temperature"]["sac"])[ix]
        assert np.all(expected == expected[0])
        assert np.max(abs(constant[2::3] - expected)) < 1e-8
        offset = constant - np.repeat(expected, 3)
        assert np.max(abs(offset[2:])) < 1e-8
        if mode in FORECAST:
            means = earlier(db, issue, day, float(expected[0]))[mode]
            change = np.array(means)[np.arange(n) // 96]
        else:
            assert mode in DIAGNOSTIC
            with closing(connect(db)) as conn:
                raw = readings(conn, "FPT", issue + 1, int(t[-1]))
            obs = np.array([raw.get(u, (np.nan, None))[0] for u in t])
            days, one, sub = measured(vol, obs, expected)
            assert days == load(PULSE / "attribution.json")[day]["days"]
            change = one if mode == "daily" else sub
        step = np.zeros_like(clock, dtype=float)
        step[sl] = restrict(change, q)
        assert np.all(step[w.qext[:, k] <= 0] == 0) and np.all(step[: at + 1] == 0.0)
        heat = step[sl] * np.maximum(q, 0) * 300 * RHO_CP
        info.update(
            issue=issue,
            water=water,
            transition_steps=int((abs(offset) > 1e-8).sum()),
            max_transition=float(np.max(abs(offset))),
            positive=int((q > 0).sum()),
            withdrawals=int((q < 0).sum()),
            steps=len(q),
            n_changed=int((step != 0.0).sum()),
            signed_J=[float(heat[i : i + 288].sum()) for i in range(0, len(q), 288)],
            gross_J=[float(abs(heat[i : i + 288]).sum()) for i in range(0, len(q), 288)],
        )
        inject(src, step, issue, clock)
        return src, t0, air

    with patch.object(cross, "inputs", adjust):
        cross.run((day, ("C",), work, root, db, folder))
    assert info
    (folder / (day + "-heat.json")).write_text(json.dumps(info, allow_nan=False) + "\n")
    print(day, mode, flush=True)


if __name__ == "__main__":
    args = tuple(map(Path, sys.argv[1:]))
    modes = (*DIAGNOSTIC, *FORECAST)
    for m in modes:
        (args[-1] / m).mkdir(exist_ok=True)
    jobs = [(d, m, *args) for m in modes for d in KEYS]
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(simulate, jobs, chunksize=1))
