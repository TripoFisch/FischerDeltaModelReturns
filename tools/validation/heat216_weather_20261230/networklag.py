"""Reconstruct donors and targets together with a common observation cutoff."""

import os
import sys
from pathlib import Path

import numpy as np
from campaign import LAYOUT, TARGETS, load, report
from harbortrend import departures
from memory import SITES, digest
from thermfront import centre

# Two earlier experiments both have modules called shadow. Use only
# the clock-aware point predictor while importing its reconstruction.
MARGIN = Path(__file__).resolve().parent.parent / "heat216_margin_20261230"
sys.path.insert(0, str(MARGIN))
try:
    import rebuild
finally:
    sys.path.pop(0)
assert Path(rebuild.__file__).parent == MARGIN
assert Path(sys.modules["shadow"].__file__).parent == MARGIN

LAGS = (0, 1, 2, 4)
NAMES = {h: ("damped" if not h else "delayed" + str(h)) for h in LAGS}
METHODS = ["channel"]
for h in LAGS:
    METHODS.extend((NAMES[h], "local" + str(h)))
    if h:
        METHODS.append("hold" + str(h))


def setup(d):
    proof, x = load(d)
    frozen = Path(os.environ["T"]) / "matched"
    info, data = rebuild.packet(d, Path(os.environ["X"]), frozen)
    assert info["issue"] == proof["issue"] and info["cycle"] == proof["cycle"]
    assert info["water"] == proof["water"]
    np.testing.assert_array_equal(x["history"], data["clock"][: rebuild.WEEK])
    np.testing.assert_array_equal(x["times"], data["clock"][rebuild.WEEK :])
    for j, s in enumerate(SITES):
        i = TARGETS.index(s)
        np.testing.assert_allclose(
            x["observed"][:, i], data["past"][:, j], atol=1e-10, rtol=0, equal_nan=True
        )
        np.testing.assert_array_equal(x["temperature"][:, i], data["base"][:, j])
    record = {
        **proof,
        "earlier_past": info["array_sha256"],
        "controls": data["receipt"],
    }
    # Passing the raw history as an explicit argument below makes cutoff testing possible.
    del data["past"]
    return record, x, data


def clip(history, z, cutoff):
    valid = history <= cutoff
    return np.where(valid[:, None], z, np.nan)


def latest(history, obs, cutoff):
    ok = (history <= cutoff) & (history >= cutoff - 14400) & np.isfinite(obs)
    ind = np.flatnonzero(ok)
    if not len(ind):
        return None, None
    j = ind[-1]
    return int(history[j]), float(obs[j])


def regular(data, measured):
    proj = {}
    for j, site in enumerate(SITES):
        i = TARGETS.index(site)
        run, ok = rebuild.estimate(measured[:, i], site, j, data)
        if ok:
            proj[LAYOUT[site]["channel"]] = run
    return proj


def transferred(temperature, anchor, remaining, donors):
    local = anchor + (temperature - temperature[0])
    if len(donors) < 3:
        return local, local.copy()
    slow = centre(temperature)
    fast = temperature - slow
    routine = anchor + (fast - fast[0]) + departures(donors)
    return local, temperature + remaining * (routine - temperature)


def test_snapshot(x, data, cutoff, history):
    earlier = clip(x["history"], history, cutoff)
    donors = regular(data, earlier)
    results = {}
    log = {}
    for j, s in enumerate(TARGETS):
        stamp, last = latest(x["history"], earlier[:, j], cutoff)
        if last is None:
            continue
        remaining = [v for ch, v in donors.items() if ch != LAYOUT[s]["channel"]]
        u, v = transferred(
            x["temperature"][:, j], last, x["remaining"][:, j], remaining
        )
        results[s] = [u, v, np.full_like(v, last)]
        log[s] = {"age_s": int(x["history"][-1]) - stamp, "count": len(remaining)}
    return results, donors, log


def compute(d):
    proof, x, data = setup(d)
    saved = Path(os.environ["T"]) / "matched" / (d + ".npz")
    assert digest(saved) == proof["earlier_past"]
    with np.load(saved) as archive:
        reference = archive["pair"]
    proof["lags"] = {}
    predictions = {}
    for h in LAGS:
        cut = proof["issue"] - 3600 * h
        est, donors, note = test_snapshot(x, data, cut, x["observed"])
        if not h:
            deviation = max(
                float(np.max(abs(a - reference[:, SITES.index(s)])))
                for s in SITES
                for code, a in donors.items()
                if code == LAYOUT[s]["channel"]
            )
            assert deviation < 1e-5
            proof["original_deviation"] = deviation
            predictions = {
                s: {"channel": x["temperature"][:, TARGETS.index(s)]} for s in est
            }
        else:
            spike = x["observed"].copy()
            spike[x["history"] > cut] = 999.0
            altered, peers, note2 = test_snapshot(x, data, cut, spike)
            assert (
                note2 == note
                and altered.keys() == est.keys()
                and peers.keys() == donors.keys()
            )
            for s, v in est.items():
                np.testing.assert_array_equal(v, altered[s])
            for k, p in donors.items():
                np.testing.assert_array_equal(p, peers[k])
        proof["lags"][str(h)] = {
            "cutoff": cut,
            "donors": sorted(donors),
            "targets": note,
        }
        for s in predictions:
            local, point, hold = est[s]
            predictions[s][NAMES[h]] = point
            predictions[s]["local" + str(h)] = local
            if h:
                predictions[s]["hold" + str(h)] = hold
    return predictions, x["times"], proof


if __name__ == "__main__":
    report("networklag", METHODS, compute)
