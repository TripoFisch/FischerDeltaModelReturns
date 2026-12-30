"""Measured daily Vernalis attribution only. Never call this from forecast experiments."""

import json
import multiprocessing as mp
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import numpy as np
from imports import measure
from origin import KEYS, PULSE, RHO_CP, connect, cross, load, readings

HERE = Path(__file__).resolve().parent
ORIG = HERE.parent / "delta_heat_origins_20261230"
SOURCE = HERE.parent / "delta_heat_flux_20261230" / "imports.json"
MODES = ("vernalis", "both")


def daily_proxy(water, values, constant):
    assert len(values) * 12 == len(water)
    volume = water.reshape(-1, 12).sum(axis=1)
    records = []
    for at in range(0, len(values), 24):
        vol = volume[at : at + 24]
        obs = values[at : at + 24]
        ok = np.isfinite(obs) & (vol > 0)
        share = float(vol[ok].sum() / vol.sum()) if vol.sum() > 0 else 0.0
        r = int(ok.sum())
        delta = float(np.average(obs[ok] - constant, weights=vol[ok])) if r >= 12 and share >= 0.8 else None
        records.append({"hours": r, "coverage": share, "delta": delta})
    return records


def vernal(db, issue, t, constant, vol, earlier):
    assert issue % 3600 == 0 and t[-1] % 3600 == 0
    with closing(connect(db)) as conn:
        raw = readings(conn, "VER", issue + 1, int(t[-1]))
    assert len(raw) == earlier["n"] and all(u % 3600 == 0 for u in raw)
    values = np.array([raw.get(int(u), (np.nan, None))[0] for u in t[11::12]])
    assert np.isfinite(values).sum() == len(raw)
    # Confirm earlier quarter-hour observations separately from the hourly proxy.
    point = vol.reshape(-1, 12)[:, -3:].sum(axis=1)
    valid = np.isfinite(values) & (point > 0.0)
    assert valid.sum() == earlier["positive"]
    if valid.sum() >= 48:
        scores = measure(point[valid], (constant - values)[valid])
        for k, v in scores.items():
            assert abs(earlier["scores"]["all"]["errors"]["constant"][k] - v) < 1.0e-10
    return daily_proxy(vol, values, constant)


def deposit(src, key, rate, sl, records):
    q = rate[sl].astype(float)
    volume = np.maximum(q, 0) * 300
    increments = np.array([x["delta"] or 0.0 for x in records])[np.arange(len(q)) // 288]
    changed = np.where(q > 0, increments, 0.0)
    result = src.conc[key].copy()
    result[sl] += changed
    assert np.all(result[sl.start : sl.stop][q <= 0] == src.conc[key][sl][q <= 0])
    assert np.all(np.isfinite(result)) and result.min() >= -2 and result.max() <= 45
    src.conc[key] = result
    heat = changed * np.maximum(q, 0) * 300 * RHO_CP
    return {
        "positive": int((q > 0).sum()),
        "negative": int((q < 0).sum()),
        "volume": float(volume.sum()),
        "heat_J": [float(heat[i : i + 288].sum()) for i in range(0, len(q), 288)],
    }


def simulate(job):
    day, mode, work, root, db, out = job
    folder = out / mode
    meta = load(PULSE / "pulses.json")[day]["meta"]
    previous = load(SOURCE)["records"][day]["inputs"]["sjr"]
    old = cross.inputs
    info = {}

    def adjust(case, packet, name):
        src, t0, air = old(case, packet, name)
        _, water, cfg, _, g, w, _, clock = case
        issue = packet["issue"]
        assert issue == meta["issue"] and water == meta["water"] and g.dt == 300
        n = int(meta["supported_h"] * 12)
        at = int(np.searchsorted(clock, issue))
        sl = slice(at + 1, at + 1 + n)
        assert clock[at] == issue and cfg["temperature"]["inflows"]["sjr"] == ["vernalis"]
        k = g.qext_names.index("vernalis")
        q = w.qext[:, k]
        values = src.conc["vernalis"][sl][2::3]
        assert np.all(values == values[0])
        change = vernal(
            db, issue, clock[sl], float(values[0]), np.maximum(q[sl].astype(float), 0.0) * 300, previous
        )
        receipt = deposit(src, "vernalis", q, sl, change)
        info.update(issue=issue, water=water, sjr=receipt, days=change)
        if mode == "both":
            sac = load(PULSE / "attribution.json")[day]["days"]
            info["sac"] = deposit(src, "sac", w.qext[:, g.qext_names.index("sac")], sl, sac)
            original = load(ORIG / "retrospective.json")[day]["ledger"]["daily"]["heat"]["signed_J"]
            np.testing.assert_array_equal(info["sac"]["heat_J"], original)
        return src, t0, air

    with patch.object(cross, "inputs", adjust):
        cross.run((day, ("C",), work, root, db, folder))
    assert info
    (folder / (day + "-forcing.json")).write_text(json.dumps(info, allow_nan=False) + "\n")
    print(day, mode, flush=True)


if __name__ == "__main__":
    args = tuple(map(Path, sys.argv[1:]))
    for m in MODES:
        (args[-1] / m).mkdir(exist_ok=True)
    jobs = [(d, m, *args) for m in MODES for d in KEYS]
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(simulate, jobs, chunksize=1))
