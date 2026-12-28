"""Replay the paired trial and control from an identical pre-update restart."""
import json
import sys
import tomllib
from pathlib import Path
import numpy as np

import tidal_feeder
from ports import Flux
from warm import (HERE, PRIOR, SPEC, driver, load, qd, means, sha, solve, dump)
from initialize import apply, data, salt_restart, SITES

CFG = tomllib.loads(SPEC.read_text())["shadow"]
CODES = {"OH4": 90, "VCU": 229}


def channels(grid, given):
    return {site: next(i for i, p in enumerate(given) if p[1] == grid.channel_ids.index(ch))
            for site, ch in CODES.items()}


def setup(case, area, state, trial):
    water, src, grid, issue, last, tr, clock, given, held, prior, obs = state
    recent = slice(issue-300, issue+1)
    dates = clock[recent]
    old = tr.c.copy()
    before = tr.mass()
    old_added = tr.added
    if area == "river":
        anchors = channels(grid, given)
        values = {s: [(int(t), float(y)) for t, y in zip(dates, obs[:, j])
                      if np.isfinite(y) and t <= dates[-1]] for s, j in anchors.items()}
        used = CFG["salt_start"][:2]
        assert [s["site"] for s in used] == list(CODES)
        start = salt_restart.initialize(grid, tr, dates, prior, used, values, split=CFG["salt_split"])
        supported = tr.split is not None
        parent = used[0]["channels"]
        assert len(parent) == 35
        targets = {"Old River": parent}
    else:
        assert area == "marsh" and case in ("nov02", "nov19")
        station = CFG["salt_start"][2]
        start = apply(grid, tr, water, clock, issue, prior, station, CFG["salt_approach"],
                      data("reserve", int(clock[issue])))
        supported = "difference" in start["gauges"][0]
        parent = station["channels"]
        targets = {"First": [489], "Second": [490]}
    fringe = dict(endpoints=[], added=0.)
    if trial and supported:
        reserved = {c for s in CFG["salt_start"] for c in s["channels"]}
        for k in ("from_up", "from_down"):
            reserved.update(CFG["salt_approach"][k])
        fringe = tidal_feeder.extend(grid, tr, water.flow[issue-299:issue+1], old, parent, reserved)
    measured = float((tr.c-old) @ tr.v)
    for x in (tr.mass()-before, tr.added-old_added, start["added"]+fringe["added"]):
        assert abs(measured-x) < 1.e-10*before
    meta = dict(case=case, area=area, trial=bool(trial), start=start, added=measured,
                fringe=fringe, supported=supported, targets=targets, before=before)
    return meta


def stations(area, case, grid, given, held):
    if area == "river":
        return [(code, *given[i][1:]) for code, i in channels(grid, given).items()] + held
    old = solve.BASE / ("branchsalt-"+case+".json")
    stations = json.loads(old.read_bytes())["stations"]
    extra = [(site, grid.channel_ids.index(stations[site]["channel"]),
              stations[site]["xs"][0]) for site in SITES]
    return extra + held


def water_check(water, warm):
    ref = warm["water"]
    for key, expected in ref.items():
        v = getattr(water, key)
        if isinstance(expected, list):
            assert [driver.array_digest(x) for x in v] == expected
        else:
            assert driver.array_digest(v) == expected


def run(case, area, variant):
    assert variant in ("control", "extend")
    name = case + "-" + area + "-" + variant
    stem = Path(name + ".npz")
    assert not stem.exists()
    state = load(case)
    water, src, grid, issue, last, tr, clock, given, held, _, _ = state
    warm = json.loads(Path(case + "-warm.json").read_bytes())
    water_check(water, warm)
    meta = setup(case, area, state, variant == "extend")
    obs = stations(area, case, grid, given, held)
    meta["stations"] = [s[0] for s in obs]
    meter = Flux(grid, tr, meta["targets"]) if variant == "control" else None
    minimum = float(np.min(tr.c))
    group = 90000 // grid.dt

    def tally(r, block, *_):
        nonlocal minimum
        assert np.isfinite(block.c).all()
        minimum = min(minimum, float(block.c.min()))
        if meter and (r == last or (r-issue) % group == 0):
            meter.finish_cycle(block, int(((r-issue-1) % group + 1) * grid.dt))

    rr, predicted, _, check = qd.run(water, src, grid, issue, last, obs,
                                     every=3, start=tr, tally=tally)
    assert minimum >= 0. and np.isfinite(predicted).all()
    assert np.array_equal(clock[rr], np.arange(clock[issue]+900, clock[last]+1, 900))
    assert abs(check["mass_start"] - meta["before"] - meta["added"]) < 1.e-10 * meta["before"]
    assert abs(check["unaccounted"]) < 1.e-6 * check["mass_start"]
    water_check(water, warm)
    meta.update(minimum=minimum, budget=check, source=warm['state'])
    values = dict(t=clock[rr], predicted=predicted)
    if meter:
        values.update(meter.arrays())
        if area == 'marsh':
            path = PRIOR / ("wetstart-" + case + "-reserve.npz")
            with np.load(path, allow_pickle=False) as previous:
                np.testing.assert_array_equal(previous['t'], values['t'])
                np.testing.assert_array_equal(previous['profiles'][:, [0,6]], predicted[:, :2])
            meta["control_archive"] = sha(path)
    np.savez_compressed(stem, **values)
    meta["sha256"] = sha(stem)
    dump(stem.with_suffix(".json"), meta)
    print(name, meta["supported"], meta["fringe"]["added"], check["unaccounted"] / check["mass_start"])


if __name__ == "__main__":
    run(*sys.argv[1:])

