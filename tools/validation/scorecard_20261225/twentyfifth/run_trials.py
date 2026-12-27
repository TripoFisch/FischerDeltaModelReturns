"""Recreate the trial forecasts on a private Linux checkout. The patch adds rejected storage trials.

Uses the same case, ledger and warm-up as ../twentyfourth/replay.py.
Run with repository/python on PYTHONPATH and an empty, trusted work path.
"""
import argparse
import json
import pickle
import sys
from pathlib import Path

import numpy as np

from cut import CutExchange
from fdmr_plugins.transport import Transport
from fdmr_plugins.transport.salt_restart import initialize

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT.parent / "twentyfourth"
sys.path.insert(0, str(PREVIOUS))
from branches import ISSUES, free, junction_flux, mean_ec, qd, reconcile, water_hash  # noqa: E402
from replay import issued, prepare  # noqa: E402

GAP = {15: 1797297300, 16: 1797383700, 17: 1797470100, 18: 1797556500, 19: 1797650100}


def settings(root):
    return [json.loads(block.split("```")[0]) for block in
            (root / "selection.md").read_text(encoding="utf-8").split("```json")[1:]]


def forecast(work, a, base, day, issue, sites, cut, ledger):
    g, water = a.grid, a.water
    with (work / f"state-{day}.pkl").open("rb") as f:
        tr = pickle.load(f)
    start = (ISSUES[day] - g.t0) // g.dt
    first = (issue - g.t0) // g.dt
    assert g.t0 + first * g.dt == issue and start <= first
    if first > start:
        qd.run(water, a.sources, g, start, first, [], start=tr, every=first+1)
    np.testing.assert_equal(mean_ec(tr), base["ec"][first])
    before = tr.mass()
    prior = slice(first - 300, first + 1)
    config = None
    if cut == "split":
        config = dict(tributary=258, preferred=144, other=145, requires=["OH4", "VCU"])
    obj = initialize(g, tr, base["times"][prior], base["ec"][prior], sites, issued(ledger, issue),
                     split=config)
    assert abs(tr.mass() - obj["added"] - before) < 1e-9 * before
    if config:
        assert tr.split is not None
    elif cut:
        tr.cut = CutExchange(g, tr, *cut)
    last = min(first + 120*12, water.records-1)
    rows = []
    port = 0.

    def tally(i, state, *_):
        nonlocal port
        port += junction_flux(g, water, i, state)
        if (i-first) % 12 == 0:
            v = mean_ec(state)
            assert np.isfinite(v).all() and np.min(v) > 0
            rows.append(v)

    _, _, _, check = qd.run(water, a.sources, g, first, last, [], start=tr, every=last+1, tally=tally)
    reconcile(check, port)
    assert str(base["water_hash"]) == water_hash(water)
    budget = dict(added=obj["added"], before=before, solver=check, gauges=obj["gauges"])
    if cut:
        budget["shifted"] = (tr.split if config else tr.cut).shifted
    return np.array(rows), budget


def run(region, case, ledger, work):
    params, later = settings(ROOT)
    baseline = settings(PREVIOUS)[0][2:]
    south = params["south"] + baseline
    trials = {"current": (baseline, None), "marsh": (params["marsh"], None),
              "bank": (south, "split"), "joint": (params["south"] + params["marsh"], "split")}
    if hasattr(Transport, "_cut_step"):
        trials.update(south=(south, params["cut"]), seed=(south, None), mix=(south, [0.5, 6, 0]))
    tag = {"20261202T0023Z": "02", "20261220T0800Z-asof": "20"}[case.name]
    days = list(range(11, 15) if tag == "02" else range(20, 26))
    starts = {"first": {d: ISSUES[d] for d in days}, "late": {d: later[str(d)] for d in days}}
    if tag == "20":
        ISSUES.update(GAP)
        starts["gap"] = GAP
        starts["evening"] = dict(zip(GAP, [1797362100, 1797448500, 1797534900, 1797628500, 1797707700]))
        days += list(GAP)
    work.mkdir(mode=0o700)
    a = prepare(region, case, work)
    free(work, a, days)
    with np.load(work / "base.npz") as f:
        base = dict(f)
    audit = json.loads((ROOT / "inventory.json").read_bytes())
    assert str(base["water_hash"]) == audit["first" + tag]["water_sha256"]
    for label, clock in starts.items():
        for option, (sites, cut) in trials.items():
            if (label != "first" and option in ("seed", "mix")) or (
                    label in ("gap", "evening") and option == "south"):
                continue
            rows, budgets = {}, {}
            for day, issue in clock.items():
                rows[str(day)], budgets[day] = forecast(work, a, base, day, issue, sites, cut, ledger)
            np.savez(work / (label + option + ".npz"), audit=json.dumps(budgets), **rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("region", "case", "ledger", "work"):
        parser.add_argument(name, type=Path)
    run(**vars(parser.parse_args()))
