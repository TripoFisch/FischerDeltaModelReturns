"""Pulse attribution by release time and measured indicator mass, on fixed water."""

import json
import multiprocessing as mp
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from branches import KEYS, connect, cross, load
from delivery import oq, summary

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "delta_heat_branches_20261230" / "delivery.json"
SOURCE = "11303500"
PARAM = {"discharge": "m3/s", "water_temperature": "degC", "specific_conductance": "uS/cm"}
MODES = ("base", "early", "adjusted")
STATIONS = ("OH4", "TRN")


def data(db, site, parameter, t):
    source = "usgs" if site == SOURCE else "cdec"
    sql = """SELECT o.t,o.value,o.qualifier,s.unit,o.fetched_at FROM obs o JOIN series s ON o.series_id=s.id
    WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>=? AND o.t<=? ORDER BY o.t"""
    v = np.full(len(t), np.nan)
    assert np.all(np.diff(t) == 900)
    late = excluded = 0
    for stamp, x, q, unit, received in db.execute(sql, (source, site, parameter, int(t[0]), int(t[-1]))):
        assert unit == PARAM[parameter]
        if (
            (stamp - t[0]) % 900
            or (q and not (source == "usgs" and q in {"Approved", "Provisional"}))
            or x is None
            or not np.isfinite(x)
            or x <= -9997
        ):
            excluded += 1
            continue
        j = int((stamp - t[0]) // 900)
        assert np.isnan(v[j])
        v[j] = x
        late += int(received > int(t[0] - 900))
    return v, {"n": int(np.isfinite(v).sum()), "late": late, "rejected": excluded}


def release(q, obs, mode):
    positive = np.maximum(q.astype(float), 0)
    vol = positive.reshape(-1, 3).sum(axis=1) * 300
    ok = np.isfinite(obs) & (vol > 0)
    supported = float(vol[ok].sum() / vol.sum())
    values = np.ones(len(obs))
    if mode == "early":
        values[72 * 4 :] = 0.0
    elif mode == "adjusted":
        values[ok] = np.maximum(obs[ok], 0) * 900 / vol[ok]
    else:
        assert mode == "base"
    return values.repeat(3), float(vol @ values), supported


def simulate(day, case, rec, obs, mode):
    _, water, cfg, inputs, g, w, _, clock = case
    assert g.dt == 300 and inputs["issue"] == rec["issue"] and rec["water"] == water
    at = int(np.searchsorted(clock, rec["issue"]))
    end = at + int(rec["hours"] * 12)
    assert clock[at] == rec["issue"] and clock[end] == clock[at] + rec["hours"] * 3600
    q = w.qext[at + 1 : end + 1, g.qext_names.index("vernalis")]
    signal, amount, support = release(q, obs, mode)
    assert amount > 0 and np.isfinite(signal).all()
    off = np.zeros_like(clock, dtype=float)
    tag = off.copy()
    tag[at + 1 : end + 1] = signal
    fields = {s: (tag if s == "vernalis" else off) for s in g.qext_names}
    src = oq.qd.Sources(fields, {b: off for b in g.net.boundary_nodes}, list(fields))
    sites = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    cols = [sites[s] for s in STATIONS]
    channel = g.net.channel_of
    rows = []

    def capture(i, tr, *_):
        if i > at and (i - at) % 3 == 0:
            rows.append(np.bincount(channel, tr.c * tr.v)[cols] / np.bincount(channel, tr.v)[cols])

    _, _, _, ledger = oq.qd.run(w, src, g, at, end, [], 0.0, every=w.records, tally=capture)
    x = np.asarray(rows)
    assert x.shape == (len(obs), len(STATIONS)) and np.isfinite(x).all()
    budget = {k: float(ledger[k]) for k in ("in", "out", "mass_start", "mass_end", "unaccounted")}
    assert (
        budget["mass_start"] == 0
        and abs(budget["in"] / amount - 1) < 1.0e-6
        and abs(budget["unaccounted"]) / amount < 1.0e-7
    )
    if mode == "base":
        for j, s in enumerate(STATIONS):
            assert summary(x[:, j]) == rec["stations"][s]
    return x, {"mass": amount, "support": support, "ledger": budget, "peak_input": float(signal.max())}


def work(args):
    day, w, x, ref, out = args
    rec = load(ORIGINAL)["sjr"][day]
    case, *_ = cross.prepare(day, w, x)
    t = rec["issue"] + np.arange(1, int(rec["hours"] * 4) + 1) * 900
    with closing(connect(ref)) as db:
        obs, count = data(db, SOURCE, "discharge", t)
    result = {
        "issue": rec["issue"],
        "water": rec["water"],
        "hours": rec["hours"],
        "source": count,
        "runs": {},
        "sites": {},
    }
    signal = {}
    for mode in MODES:
        signal[mode], result["runs"][mode] = simulate(day, case, rec, obs, mode)
        print(day, mode, flush=True)
    np.savez(out / (day + ".npz"), t=t, **signal)
    for j, s in enumerate(STATIONS):
        original = signal["base"][:, j]
        k = int(np.argmax(original))
        runs = {}
        for m, a in signal.items():
            y = a[:, j]
            runs[m] = {
                **summary(y),
                "peak_h": float((np.argmax(y) + 1) * 0.25),
                "at_peak": float(y[k]),
                "above_h": float(np.sum(y > 0.01) * 0.25),
            }
        result["sites"][s] = runs
    (out / (day + ".json")).write_text(json.dumps(result, allow_nan=False) + "\n")


if __name__ == "__main__":
    args = tuple(map(Path, sys.argv[1:]))
    jobs = [(d, *args) for d in sorted(KEYS, key=lambda d: d != "10-18")]
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(work, jobs, chunksize=1))
