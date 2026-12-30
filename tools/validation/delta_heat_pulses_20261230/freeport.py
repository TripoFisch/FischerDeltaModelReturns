"""Pre-issue Freeport changes and a direct transport of the thermal forecast."""

import json
import multiprocessing as mp
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import cross
import numpy as np
from fdmr_plugins.river_routing import heat
from imports import measure, volumes
from measure import connect
from memory import oq, readings
from pulse import KEYS, inject
from validate import load
from warming import signal, surface

HERE = Path(__file__).resolve().parent
PAST = HERE.parent / "delta_heat_flux_20261230" / "imports.json"
DAY = 86400


def forecast_delta(history, power, depth, active):
    slope = history.get("slope_C_day", 0.0) if active else 0.0
    anomaly = (power - history["mean_W_m2"]) * DAY / (depth * heat.RHO_CP) if active else np.zeros_like(power)
    return {"river": anomaly + slope, "trend": np.full_like(power, slope), "weather": anomaly}


def make(case, packet, day, work, root, db):
    _, water, cfg, data, g, w, geometry, clock = case
    issue = data["issue"]
    k = g.qext_names.index("sac")
    assert not g.qext_pool[k] and g.qext_names.count("sac") == 1
    node = int(g.qext_at[k])
    reach = (np.asarray(g.net.up) == node) | (np.asarray(g.net.down) == node)
    before = (clock > issue - 7 * DAY) & (clock <= issue)
    depth = float(
        np.sum(w.volume[before][:, reach], dtype=float)
        / np.sum(geometry.surface[before][:, reach], dtype=float)
    )
    assert np.isfinite(depth) and depth > 0.0
    meta = load(PAST)["records"][day]
    assert water == meta["water"] and issue == meta["issue"]
    prev = meta["inputs"]["sac"]
    assert prev["site"] == "FPT"
    prior_air, past, _ = surface(work, root, day, issue)
    with closing(connect(db)) as conn:
        prior = readings(conn, "FPT", past[0], issue)
    _, history = signal(prior_air, past, prior)
    assert len(prior) == prev["prior_n"] and len(prior) - history["by_issue"] == prev["late_retrievals"]
    active = history["days"] >= 5 and bool(prior) and max(prior) >= issue - 14400
    t = np.arange(issue + 900, meta["end"] + 1, 900)
    ix = (t - packet["start"]) // 900
    assert np.array_equal(t, packet["start"] + ix * 900)
    constant = np.asarray(packet["temperature"]["sac"])[ix]
    assert np.all(constant == constant[0])
    fields = {
        name: np.asarray(packet["weather"][name])[ix]
        for name in ("air_temperature", "dew_point", "wind_speed", "cloud_cover")
    }
    met = oq.surface_exchange.Atmosphere(fields, t, cfg["temperature"]["scalars"])
    power = heat.net_flux(constant, met.air, met.dew, met.wind, met.sun, met.cloud)
    daily = np.array([power[i : i + 96].mean() for i in range(0, len(power), 96)])
    delta = forecast_delta(history, daily, depth, active)
    vol = volumes(g, w, clock, t, cfg["temperature"]["inflows"])["sac"]
    recent = prior[max(prior)][0]
    pred = {k: constant + x[np.arange(len(t)) // 96] for k, x in delta.items()}
    pred.update(constant=constant, last=np.full_like(constant, recent))
    with closing(connect(db)) as conn:
        truth = readings(conn, "FPT", issue + 1, t[-1])
    stamps = np.array(sorted(truth), dtype=int)
    j = np.searchsorted(t, stamps)
    np.testing.assert_array_equal(t[j], stamps)
    z = np.array([truth[u][0] for u in stamps])
    pos = vol[j] > 0
    scores = {k: measure(vol[j][pos], (v[j] - z)[pos]) for k, v in pred.items()}
    for k in ("constant", "last"):
        assert scores[k] == prev["scores"]["all"]["errors"][k]
    rec = {
        "history": history,
        "active": active,
        "depth_m": depth,
        "reach_count": int(reach.sum()),
        "n": int(pos.sum()),
        "scores": scores,
        "daily_heat": daily.tolist(),
        "delta": {k: v.tolist() for k, v in delta.items()},
    }
    return rec


def advance(d, work, root, db, out, record):
    original = cross.inputs

    def adjust(case, packet, name):
        src, t0, atmosphere = original(case, packet, name)
        clock = case[-1]
        issue = packet["issue"]
        dx = np.zeros_like(clock, dtype=float)
        after = clock > issue
        dx[after] = np.asarray(record["delta"]["river"])[(clock[after] - issue - 1) // DAY]
        inject(src, dx, issue, clock)
        return src, t0, atmosphere

    with patch.object(cross, "inputs", adjust):
        cross.run((d, ("C",), work, root, db, out))


def run(job):
    d, task, w, x, db, out = job
    path = out / (d + "-input.json")
    if task == "inputs":
        case, packet, _, _ = cross.prepare(d, w, x)
        rec = make(case, packet, d, w, x, db)
        path.write_text(json.dumps(rec, allow_nan=False) + "\n")
    else:
        advance(d, w, x, db, out, load(path))
    print(d, task, flush=True)


if __name__ == "__main__":
    task = sys.argv[1]
    args = tuple(map(Path, sys.argv[2:]))
    if task == "inputs":
        for k in KEYS:
            run((k, task, *args))
    elif task == "solver":
        with mp.get_context("spawn").Pool(3) as pool:
            list(pool.imap_unordered(run, [(k, task, *args) for k in KEYS], chunksize=1))
