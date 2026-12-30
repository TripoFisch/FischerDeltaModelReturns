"""Launch immutable synthetic forecast origins, without reading post-issue gauges."""

import hashlib
import json
import pickle
import sqlite3
import sys
from pathlib import Path

import numpy as np
from evaluate import WINDOWS
from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_runner import delta
from memory import (
    ARCHIVE,
    RHO_CP,
    ROOT,
    SITES,
    digest,
    donor,
    pass_water,
    read_case,
    readings,
    snapshot,
)
from network import FOLDS, adjust, anchors_for
from routing import apply, attenuate, exchange

SIB = Path(__file__).resolve().parent.parent
SEPTEMBER = SIB / "delta_bed_heat_20261230/september.json"
GATED = SIB / "delta_thermal_memory_20261230/network-report.json"
ALL = SIB / "delta_tidal_initial_20261230/scores.json"
HOLD = "09-18"
MODES = ("base", "T", "U", "V", "D", "E")


def september(folder):
    ref = json.loads(SEPTEMBER.read_bytes())
    source = folder / oq.INPUT
    assert ref["day"] == HOLD and digest(source) == ref["input_sha256"]
    # Read only a locally prepared hydraulic cache with its own signed-off receipt.
    path = folder / "network.pickle"
    water_hash = digest(path)
    if "Private cache " + water_hash not in (folder / "water.log").read_text():
        raise ValueError("Hydraulic digest mismatch")
    with path.open("rb") as stream:
        g, w, ch, z = pickle.load(stream)
    data = json.loads(source.read_bytes())
    clock = oq.clock_of(g, w)
    assert data["issue"] == ref["origin"] == 1789718400
    assert clock[0] == ref["origin"] - 7 * 86400 and clock[-1] == ref["origin"] + 14 * 86400
    assert not any(s["forecast"] for s in data["weather_support"].values())
    cfg = delta.load(ROOT / "regions/sf-bay-delta")
    return (ref, water_hash, cfg, data, g, w, oq.surface_exchange.sections(ch, z, w), clock)


def earlier(folder, key, regime, clock, base):
    if regime == "paired":
        prior = json.loads(GATED.read_bytes())["by_issue"][key]
        path = folder / "heat/graph" / (key + ".npz")
    else:
        prior = json.loads(ALL.read_bytes())["verification"][key]
        path = folder / "initial" / (key + ".npz")
    if digest(path) != prior["pairs_sha256"]:
        raise ValueError("Earlier comparison arrays changed")
    with np.load(path, allow_pickle=False) as saved:
        assert saved["sites"].tolist() == list(SITES) and np.array_equal(saved["times"], clock)
        np.testing.assert_array_equal(saved["base"], base)
        return {mode: saved[mode].copy() for mode in ("D", "E")}


def run(work, archive, root, prior, key):
    if digest(archive) != ARCHIVE:
        raise ValueError("Unexpected observations")
    fresh = key in (HOLD + "a", HOLD + "b")
    assert fresh or key in WINDOWS
    case = september(prior / "season" / HOLD) if fresh else read_case(work, key)
    ref, cache, cfg, data, grid, water, _, clock = case
    origin = data["issue"]
    ix = int(np.searchsorted(clock, origin))
    assert clock[ix] == origin and ix % 3 == 0 and clock[1] - clock[0] == 300
    sites = {s["site"]: grid.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    assert set(sites) == set(SITES) and not any(q["site"] in sites for q in cfg["temperature"]["water"])
    budget = {}
    past, control, budget["warm"] = pass_water(case, 1, ix)
    future, _, budget["base"] = pass_water(case, ix, len(clock) - 1, snapshot(control))
    sha = hashlib.sha256(np.concatenate([past, future[1:]]).astype("<f4").tobytes()).hexdigest()
    assert sha == (ref["runs"]["control"]["sha256"] if fresh else ref["heat_sha256"])
    print(key, "control reproduced", flush=True)
    donors = {}
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        for name, col in sites.items():
            rows = readings(db, name, origin - 25 * 3600, origin)
            assert all(t <= origin for t in rows)
            donors[name] = donor(rows, origin, past[:, col])
    finally:
        db.close()
    forcing = ref["input_sha256"] if fresh else ref["checks"]["operated_quality"]["inputs_sha256"]
    net = grid.net
    adj, flow = exchange(net, water, ix)
    v = np.r_[np.bincount(net.channel_of, control.v), control.vp]
    base = future[1:, [sites[n] for n in SITES]]
    references = MODES[1:] if fresh else ("T", "U", "V")
    for regime in ("eligible", "paired"):
        if regime == "eligible" and key == HOLD + "b":
            continue
        report = {
            "issue": origin,
            "end": int(clock[-1]),
            "water": cache,
            "forcing": forcing,
            "control_hash": sha,
            "donors": donors,
            "groups": {},
            "budgets": budget.copy(),
        }
        forecasts = {mode: base.copy() for mode in MODES}
        if not fresh:
            forecasts.update(earlier(prior, key, regime, clock[ix + 3 :: 3], base))
        for i, targets in enumerate(FOLDS if regime == "paired" else (SITES,)):
            if regime == "paired" and ((key == HOLD + "a" and i > 0) or (key == HOLD + "b" and i == 0)):
                continue
            withheld = targets if regime == "paired" else ()
            anchors = anchors_for(sites, donors, withheld)
            assert not {sites[t] for t in withheld}.intersection(a[0] for a in anchors)
            names = [next(n for n, col in sites.items() if col == a) for a, _, _ in anchors]
            fold = report["groups"][str(i)] = {"targets": targets, "sources": names, "modes": {}, "hours": {}}
            if len(anchors) >= 2:
                fields, dist = attenuate(adj, flow, v, anchors)
                for site in targets:
                    fold["hours"][site] = {
                        name: float(d / 3600) if np.isfinite(d) else None
                        for name, d in zip(names, dist[:, sites[site]], strict=True)
                    }
            for mode in references:
                if len(anchors) < 2:
                    state, info = None, {"skipped": "too few donors"}
                elif mode in ("D", "E"):
                    state, info = adjust(net, control, adj, anchors, mode)
                else:
                    state, info = apply(net, control, v, fields[mode])
                fold["modes"][mode] = info
                if state is None:
                    continue
                result, _, summary = pass_water(case, ix, len(clock) - 1, state)
                offset = summary["start"] - budget["warm"]["end"] - info["adjustment_J"] / RHO_CP
                error = abs(offset) / max(1.0, abs(summary["start"]))
                assert error < 1e-7
                info["restart_relative"] = error
                report["budgets"][mode + str(i)] = summary
                for n in targets:
                    forecasts[mode][:, SITES.index(n)] = result[1:, sites[n]]
                print(key, regime, i, mode, flush=True)
        out = root / regime
        np.savez(out / (key + ".npz"), times=clock[ix + 3 :: 3], sites=SITES, **forecasts)
        (out / (key + ".json")).write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(key, "finished", flush=True)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:5]), sys.argv[5])
