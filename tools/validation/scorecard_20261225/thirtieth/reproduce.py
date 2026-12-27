"""Rerun the verified salt calculation on a private copy of the original Delta inputs."""

import argparse
import csv
import json
import pickle
import sys
import tomllib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "twentyeighth"))

RECENT = {26: 1798262100, 27: 1798290900, 28: 1798301700, 29: 1798312500}


def inputs(issue, ledger):
    from run_trials import issued

    values = issued(ledger, issue)
    with (ROOT / "grizzly.csv").open(encoding="utf-8") as stream:
        values["GZL"] = [
            (int(row["reading"]), float(row["conductivity"]))
            for row in csv.DictReader(stream)
            if int(row["stored"]) <= issue
            and issue - 31 * 3600 < int(row["reading"]) <= issue - 6 * 3600
        ]
    return values


def advance(work, case, base, day, issue, ledger, config, hours):
    from run_trials import ISSUES, junction_flux, mean_ec, qd, reconcile, water_hash
    from fdmr_plugins.transport import salt_restart, salt_approach

    grid, water = case.grid, case.water
    with (work / f"state-{day}.pkl").open("rb") as f:
        tr = pickle.load(f)
    tr.split = None
    start, first = [(t - grid.t0) // grid.dt for t in (ISSUES[day], issue)]
    assert first >= start and issue == grid.t0 + first * grid.dt
    if first > start:
        qd.run(water, case.sources, grid, start, first, [], start=tr, every=first + 1)
    np.testing.assert_equal(mean_ec(tr), base["ec"][first])
    assert water_hash(water) == str(base["water_hash"])
    before = tr.mass()
    days = slice(max(0, first - 372), first + 1)
    prior = slice(first - 300, first + 1)
    stations = config["salt_start"]
    values = inputs(issue, ledger)
    result = salt_restart.initialize(
        grid,
        tr,
        base["times"][days],
        base["ec"][days],
        stations,
        values,
        split=config["salt_split"],
    )
    salt_approach.extend(
        grid,
        tr,
        water.volume[prior],
        water.flow[prior],
        stations,
        result,
        config["salt_approach"],
    )
    assert abs(tr.mass() - before - result["added"]) < 1e-9 * before
    from dataclasses import replace

    inflow, status = salt_restart.held_source(
        base["times"], first, case.sources.conc, stations, values
    )
    sources = replace(case.sources, conc=inflow)
    last = min(first + hours * 12, water.records - 1)
    rows = []
    port = 0.0

    def tally(i, state, *_):
        nonlocal port
        port += junction_flux(grid, water, i, state)
        if (i - first) % 12 == 0:
            row = mean_ec(state)
            assert np.isfinite(row).all() and np.min(row) > 0
            rows.append(row)

    _, _, _, check = qd.run(
        water, sources, grid, first, last, [], start=tr, every=last + 1, tally=tally
    )
    reconcile(check, port)
    assert water_hash(water) == str(base["water_hash"])
    return np.array(rows), dict(
        before=before,
        added=result["added"],
        solver=check,
        gauges=result["gauges"],
        supply=status,
    )


def run(region, case, ledger, work):
    from run_trials import ISSUES, GAP, previous, free, prepare

    tag = {"20261202T0023Z": "02", "20261220T0800Z-asof": "20"}[case.name]
    config = tomllib.loads((region / "dsm2.toml").read_text(encoding="utf-8"))["shadow"]
    _, later = previous(ROOT.parent / "twentyfifth")
    days = list(range(11, 15) if tag == "02" else range(20, 26))
    starts = {
        "first" + tag: {d: ISSUES[d] for d in days},
        "late" + tag: {d: later[str(d)] for d in days},
    }
    if tag == "20":
        ISSUES.update(GAP)
        starts["gap"] = GAP
        starts["evening"] = dict(
            zip(GAP, [1797362100, 1797448500, 1797534900, 1797628500, 1797707700])
        )
        starts["recent"] = RECENT
        days += list(GAP)
    work.mkdir(mode=0o700)
    prepared = prepare(region, case, work)
    free(work, prepared, days)
    with np.load(work / "base.npz") as data:
        base = dict(data)
    audit = json.loads((ROOT.parent / "twentyeighth/inventory.json").read_bytes())
    assert str(base["water_hash"]) == audit["first" + tag]["water_sha256"]
    for group, times in starts.items():
        arrays, budgets = {}, {}
        for key, issue in times.items():
            day = key if group != "recent" else 25
            arrays[str(key)], budgets[key] = advance(
                work,
                prepared,
                base,
                day,
                issue,
                ledger,
                config,
                24 if group == "recent" else 120,
            )
        np.savez(work / f"{group}.npz", audit=json.dumps(budgets), **arrays)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("region", "case", "ledger", "work"):
        parser.add_argument(name, type=Path)
    run(**vars(parser.parse_args()))
