"""Join fixed archived L weather to a pre-issue water restart. No bed component."""

import hashlib
import json
import sqlite3
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fdmr_plugins.dsm2 import operated_quality as oq
from forcing import PIN, inputs, weather
from local_cycles import revise
from memory import (
    ARCHIVE,
    RHO_CP,
    SITES,
    digest,
    donor,
    pass_water,
    read_case,
    readings,
    snapshot,
)
from network import FOLDS, anchors_for
from replay import HOLD, SIB, WINDOWS, september
from routing import apply, attenuate, exchange

TRAVEL = SIB / "delta_travel_heat_20261230/audit.json"
SKY = SIB / "delta_sky_heat_20261230"
EXTRA = SIB / "delta_sky_extra_20261230/driver.json"


def load(path):
    return json.loads(path.read_bytes())


def run(key, work, prior, archive, dest):
    extra = key == HOLD
    assert extra or key in WINDOWS
    assert digest(archive) == ARCHIVE
    driver = prior / ("sky_extra" if extra else "sky") / "driver.json"
    pin = load(EXTRA)["driver_sha256"] if extra else PIN
    assert digest(driver) == pin
    sky = load(driver)[key]
    case = september(prior / "season" / key) if extra else read_case(work, key)
    _, water, cfg, data, g, w, _, clock = case
    origin = data["issue"]
    ix = int(np.searchsorted(clock, origin))
    assert clock[ix] == origin and ix % 3 == 0
    full, horizon = weather(data, sky)
    packet, limit = revise(full, data, sky, "L")
    meta = load(prior / ("transfer" if extra else "coastal") / (key + ".json"))
    assert meta["issue"] == origin and meta["water"] == water and horizon == meta["full_h"] * 3600
    assert meta["cycle"] == sky["cycle"] < origin
    receipt = meta["branches" if extra else "trial"]["L"]["digest"]
    previous = load(TRAVEL)["eligible"][key]
    assert previous["water"] == water and previous["issue"] == origin
    sites = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    assert set(sites) == set(SITES)
    cols = [sites[name] for name in SITES]
    budget = {}
    past, control, budget["warm"] = pass_water(case, 1, ix)
    assert budget["warm"] == previous["budgets"]["warm"]

    def future_run(state):
        # Use the original L packet for every forcing component, including
        # its air-temperature proxy at unmeasured inflows, on a fresh tally.
        forecast = inputs(case, packet, "C")
        with patch.object(oq, "forcing", return_value=forecast):
            return pass_water(case, ix, len(clock) - 1, state)

    future, _, budget["L"] = future_run(snapshot(control))
    fingerprint = hashlib.sha256(np.concatenate([past, future[1:]]).astype("<f4").tobytes()).hexdigest()
    assert fingerprint == receipt
    print(key, "L reproduced", flush=True)
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        donors = {
            s: donor(readings(db, s, origin - 25 * 3600, origin), origin, past[:, col])
            for s, col in sites.items()
        }
    finally:
        db.close()
    assert donors == previous["donors"]
    meta = {
        "issue": origin,
        "cycle": sky["cycle"],
        "water": water,
        "weather": pin,
        "full_h": horizon / 3600,
        "L_digest": receipt,
        "limits": limit,
        "updates": {},
        "budgets": budget,
        "last_donor": max(d.get("last", 0) for d in donors.values()),
    }
    assert meta["last_donor"] <= origin
    adj, flow = exchange(g.net, w, ix)
    v = np.r_[np.bincount(g.net.channel_of, control.v), control.vp]
    outputs = {m: future[1:, cols].copy() for m in ("L", "eligible", "paired")}
    for i, targets in enumerate((SITES, *FOLDS)):
        mode = "paired" if i else "eligible"
        anchors = anchors_for(sites, donors, targets if i else ())
        old = load(TRAVEL)[mode][key]["groups"][str(max(0, i - 1))]
        assert set(targets) == set(old["targets"])
        assert {sites[s] for s in old["sources"]} == {n for n, _, _ in anchors}
        if i:
            assert set(targets).isdisjoint(old["sources"])
        if len(anchors) < 2:
            updated, change = None, {"skipped": "too few donors"}
        else:
            fields, _ = attenuate(adj, flow, v, anchors)
            updated, change = apply(g.net, control, v, fields["T"])
        assert all(old["modes"]["T"][k] == x for k, x in change.items())
        meta["updates"][str(i)] = {"targets": targets, "sources": old["sources"], "analysis": change}
        if updated is not None:
            result, _, b = future_run(updated)
            residual = b["start"] - budget["warm"]["end"] - change["adjustment_J"] / RHO_CP
            b["restart_relative"] = abs(residual) / max(abs(b["start"]), 1.0)
            assert b["restart_relative"] < 1.0e-7
            budget[str(i)] = b
            for name in targets:
                outputs[mode][:, SITES.index(name)] = result[1:, sites[name]]
        print(key, mode, i, flush=True)
    np.savez(dest / (key + ".npz"), sites=SITES, times=clock[ix + 3 :: 3], **outputs)
    (dest / (key + ".json")).write_text(json.dumps(meta, indent=2, allow_nan=False) + "\n")
    print(key, "finished", flush=True)


if __name__ == "__main__":
    run(sys.argv[1], *map(Path, sys.argv[2:]))
