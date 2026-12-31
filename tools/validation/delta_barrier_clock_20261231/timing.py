"""Trace the imposed tide and temporary barriers in the original source packages."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone, timedelta
from pathlib import Path
import sys
import time

import h5py
import numpy as np

HERE = Path(__file__).resolve().parent
PHASE = HERE.parent / "delta_sugar_phase_20261231"
sys.path.insert(0, str(PHASE))
import surface as sf

PST = timezone(timedelta(hours=-8))
NAMES = ("oldr", "glc", "midr")
# The DWR project calendar has calendar days, not breach times. Use the
# start of the day AFTER each proposed breach as an exploratory bound.
DATES = dict(oldr="2026-10-28", glc="2026-11-05", midr="2026-11-19")
CLEAR = "2026-11-24"
CHANNELS = {"MAL": 437, "RVB": 430}
PARAMS = {"glc_elev", "glc_width", "glc_pipeopdown", "mid_elev", "midr_pipeopdown", "oldr_pipeop"}
PARAMS.update(x + "_install" for x in NAMES)


def midnight(date):
    return int(datetime.fromisoformat(date).replace(tzinfo=PST).timestamp())


def changes(ts, values):
    return [[int(ts[i]), float(values[i])] for i in np.flatnonzero(np.r_[True, np.diff(values) != 0])]


def interior():
    out = {}
    for code, channel in CHANNELS.items():
        m = sf.read(sf.MAP)["mapping"][code]
        a, b = m["model"], m["reference"]
        pos = a["projected_m"] / a["length_m"]
        sf.require(m["eligible"] and channel == m["channel"] and 0 < pos < 1 and a["assignment_m"] < 400 and
                   abs(pos - b["projected_m"] / b["length_m"]) < 1e-5, "interior assignment")
        out[code] = dict(a, fraction=pos, channel=channel)
    return out


def source(folder, label):
    proof = sf.read(sf.SUGAR / "hydro-lock.json")["inputs"][label]
    tf, base, _, files = sf.package(folder, label)
    sf.require(files == proof and base.dt == 300, "unrecognized package")
    return tf, base


def extract(folder, label, cases):
    tf, base = source(folder, label)
    tool = str(folder / "runtime/dsstool")
    # Read the original forcing independently of the stage the solver saw.
    with h5py.File(tf, "r") as h:
        inp, geo, data = (h["hydro/" + k] for k in ("input", "geometry", "data"))
        name, node, fill, source_file, record = inp["boundary_stage"][:][0]
        sf.require(len(inp["boundary_stage"]) == 1 and (name, int(node), fill) == (b"mtz", 361, b"linear"),
                   "tidal boundary")
        path = record.decode().strip()
        sf.require(path.startswith("/FILL+CHAN/RSAC054/STAGE//15MIN/"), "tide station")
        file, = (folder / "dss").glob("*-" + Path(source_file.decode().strip()).name)
        j = base.channel_ids.index(441)
        sf.require(base.node_ids[base.net.down[j]] == 361, "tide endpoint")
        model = data["channel stage"][:, j, 1].astype(float) + float(geo["channel_bottom"][1, j])
        table = geo["hydro_comp_point"][:]
        ix = int(table[table["channel"] == j + 1]["comp_index"][-1]) - 1
        eta = data["inst water surface"][:, ix].astype(float)
    ts = base.t0 + base.dt * np.arange(len(model))
    units = []
    supplied = sf.operate.series_on_steps(("mtz", "linear", str(file), path), ts, tool, units)
    sf.require(units == ["FEET"] and np.all(np.isfinite(supplied)), "boundary units")
    # Step zero is HYDRO's independent initialization. Every scored and
    # warmed-up step must be beyond it, with no shift to either clock.
    surface_error = float(abs(model[1:] - eta[1:]).max())
    tide_error = float(abs(model[1:] - supplied[1:]).max())
    sf.require(max(surface_error, tide_error) < .0001, "unreconciled incoming tide")
    table = sf.operate.tables(tf)
    rows = {r[0]: r for r in table.series if r[0] in PARAMS}
    sf.require(set(rows) == PARAMS and len({v[2] for v in rows.values()}) == 1, "temporary barrier sources")
    series = {k: sf.operate.series_on_steps(v, ts, tool) for k, v in rows.items()}
    states = {}
    for gate in NAMES:
        name = gate + "_install"
        mode = series[name]
        sf.require(np.all(np.isin(mode, [0, 1])), "partial installation")
        rules = [r for r in table.rules if "ts(name=" + name + ")" in r[2] and "gate_install(" in r[1]]
        sf.require(len(rules) == 2 and any(r[1].endswith("1.0") and r[2].endswith(">= 1.0") for r in rules)
                   and any(r[1].endswith("0.0") and r[2].endswith("<= 0.0") for r in rules), "install rules")
        states[gate] = dict(rules=rules, confirmed_absent=bool(np.all(mode[ts >= midnight(CLEAR)] == 0)),
                            proposed=int(mode[np.searchsorted(ts, midnight(DATES[gate]))]))
    proof = dict(forcing=sf.digest(file), barrier=sf.digest(Path(rows["glc_install"][2])), tide_record=path,
                 t0=int(ts[0]), end=int(ts[-1]), dt=base.dt, states=states, max_surface_error_ft=surface_error,
                 max_forcing_error_ft=tide_error, initial_ft=dict(dss=float(supplied[0]), hydro=float(model[0])),
                 changes={k: changes(ts, v) for k, v in series.items()}, paths={k: r[3] for k, r in rows.items()})
    results = {}
    for case, meta in cases.items():
        start, end = (np.searchsorted(ts, meta[k]) for k in ("issue", "end"))
        sf.require(0 < start < end and ts[end] == meta["end"] and ts[start] == meta["issue"], "clock")
        sl = slice(start + 3, end + 1, 3)
        interior_stages, _ = sf.references(tf, base, interior(), sl)
        data = dict(time=ts[sl], MRZ_dss=supplied[sl], MRZ_hydro=model[sl], **interior_stages)
        effects = {}
        for arm, dates in (("confirmed", dict.fromkeys(NAMES, CLEAR)), ("exploratory", DATES)):
            effects[arm] = {}
            for name in NAMES:
                possible = ts[(ts > ts[start]) & (ts <= ts[end]) & (ts >= midnight(dates[name])) &
                              (series[name + "_install"] > 0)]
                if len(possible):
                    effects[arm][name] = dict(start=int(possible[0]), last=int(possible[-1]), steps=len(possible))
        results[case] = data, dict(issue=int(ts[start]), end=int(ts[end]), package=label, effects=effects)
    return proof, results


def seal(store, out):
    sf.environment()
    out.mkdir(exist_ok=False)
    cases = sf.read(PHASE / "levels-lock.json")["runs"]
    lock = dict(previous=sf.digest(PHASE / "levels-lock.json"), software=sf.digest(Path(__file__)), runs={},
                sources={}, sites=interior(), confirmed=CLEAR, exploratory=DATES)
    for label in sorted({v["package"] for v in cases.values()}):
        group = {c: m for c, m in cases.items() if m["package"] == label}
        report, results = extract((store / label).resolve(), label, group)
        for case, (data, entry) in results.items():
            path = out / (case + ".npz")
            np.savez_compressed(path, **data)
            lock["runs"][case] = dict(entry, sha256=sf.digest(path))
        lock["sources"][label] = report
        print(label, "verified tide and gate clocks", flush=True)
    sf.write(out / "forcing-lock.json", dict(lock, sealed=int(time.time())))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("store", type=Path)
    p.add_argument("out", type=Path)
    seal(**vars(p.parse_args()))
