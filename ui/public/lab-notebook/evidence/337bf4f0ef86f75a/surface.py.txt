"""Replay matched water with alternative surface exposures, keeping drainage fixed."""

import json
import sqlite3
import sys
from collections import defaultdict
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fdmr_plugins.dsm2 import operated_quality as oq
from forcing import PIN, inputs, weather
from local_cycles import revise
from memory import RHO_CP, SITES, digest, pass_water, read_case, snapshot
from network import anchors_for
from replay import HOLD, SIB, WINDOWS, september
from routing import apply, attenuate, exchange

TRAVEL = SIB / "delta_travel_heat_20261230/audit.json"
REF = SIB / "delta_travel_sky_20261230/results.json"
EXTRA = SIB / "delta_sky_extra_20261230/driver.json"
AIR = "01bc0192aa1964b6007210ce2d08334d9177727518afa39e55a460b6c6eb0752"
FIELDS = {"air_temperature": ("degC", -60, 60), "dew_point": ("degC", -75, 50), "cloud_cover": ("1", 0, 1)}
WEST = {"KSUU", "SFXC1"}
EAST = {"KSCK"}


def load(p):
    return json.loads(p.read_bytes())


def climate(db, station, field, issue):
    unit, lo, hi = FIELDS[field]
    values = {}
    query = """select s.unit,o.t,o.value,o.qualifier,o.fetched_at from series s join obs o on o.series_id=s.id
             where s.source=? and s.site=? and s.parameter=? and o.t>? and o.t<=? order by o.t"""
    for source in ("ghcnh", "nws", "ndbc"):
        if source not in station:
            continue
        for u, t, y, flag, ingested in db.execute(
            query, (source, station[source], field, issue - 7 * 86400, issue)
        ):
            assert u == unit
            if not flag and y is not None and lo <= y <= hi:
                values[t] = (float(y), ingested)
    # One median per hour first, so high-frequency reports get no extra votes.
    hours = defaultdict(list)
    for t, (v, _) in values.items():
        assert issue - 7 * 86400 < t <= issue
        hours[(t + 3599) // 3600].append(v)
    days = defaultdict(list)
    for h, obs in hours.items():
        days[h % 24].append(float(np.median(obs)))
    curve = {k: float(np.median(v)) for k, v in days.items() if len(v) >= 4}
    return curve, {
        "n": len(values),
        "hours": len(hours),
        "slots": len(curve),
        "last": max(values, default=None),
        "later": sum(t > issue for _, t in values.values()),
    }


def contrast(curves, group):
    differences = np.zeros(24)
    supported = 0
    for hour in range(24):
        vals = {site: c[hour] for site, c in curves.items() if hour in c}
        local = [v for k, v in vals.items() if k in group]
        if local and len(vals) > len(local):
            differences[hour] = np.mean(local) - np.mean(list(vals.values()))
            supported += 1
    return differences, supported


def exposures(db, cfg, issue):
    assert issue % 3600 == 0
    stations = {s["nws"] if "nws" in s else s["ndbc"]: s for s in cfg["temperature"]["stations"]}
    assert WEST | EAST <= set(stations)
    obs = {}
    out = {"W": {}, "S": {}}
    for field in FIELDS:
        curves = {}
        obs[field] = {}
        for name, station in stations.items():
            curves[name], obs[field][name] = climate(db, station, field, issue)
        for key, g in (("W", WEST), ("S", EAST)):
            diff, n = contrast(curves, g)
            out[key][field] = {"cycle": diff.tolist(), "supported": n, "mean": float(diff.mean())}
    return {"stations": obs, "contrast": out}


def alter(packet, obs, mode):
    assert mode in ("W", "S", "A")
    alt = deepcopy(packet)
    cut = 1 + (packet["issue"] - packet["start"]) // 900
    n = len(packet["weather"]["air_temperature"]) - cut
    h = np.arange(1, n + 1) / 4.0
    clock = (packet["issue"] / 3600 + h) % 24
    adjust = obs["contrast"]["W" if mode == "A" else mode]
    future = {}
    for field, (_, lo, hi) in FIELDS.items():
        delta = np.interp(clock, np.arange(24), adjust[field]["cycle"], period=24)
        if mode == "A" and field != "air_temperature":
            delta *= 0.0
        vals = np.array(packet["weather"][field][cut:]) + delta * np.minimum(1.0, h)
        future[field] = np.clip(vals, lo, hi)
    future["dew_point"] = np.minimum(future["dew_point"], future["air_temperature"])
    for field, array in future.items():
        alt["weather"][field][cut:] = array.tolist()
        assert alt["weather"][field][:cut] == packet["weather"][field][:cut]
    return alt


def run(key, work, prior, archive, dest):
    extra = key == HOLD
    assert extra or key in WINDOWS
    assert digest(archive) == AIR
    driver = prior / ("sky_extra" if extra else "sky") / "driver.json"
    assert digest(driver) == (load(EXTRA)["driver_sha256"] if extra else PIN)
    sky = load(driver)[key]
    case = september(prior / "season" / key) if extra else read_case(work, key)
    _, cache, cfg, data, g, w, _, clock = case
    origin = data["issue"]
    ix = int(np.searchsorted(clock, origin))
    assert clock[ix] == origin and ix % 3 == 0
    full, horizon = weather(data, sky)
    packet, _ = revise(full, data, sky, "L")
    original = load(REF)["receipts"][key]
    assert cache == original["water"] and horizon == original["full_h"] * 3600 and origin == original["issue"]
    assert sky["cycle"] == original["cycle"] < origin
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        info = exposures(db, cfg, origin)
    finally:
        db.close()
    sites = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    cols = [sites[s] for s in SITES]
    _, cold, warm = pass_water(case, 1, ix)
    assert warm == original["budgets"]["warm"]
    past = load(TRAVEL)["eligible"][key]
    assert past["issue"] == origin and past["water"] == cache
    anchors = anchors_for(sites, past["donors"], ())
    adj, flow = exchange(g.net, w, ix)
    v = np.r_[np.bincount(g.net.channel_of, cold.v), cold.vp]
    fields, _ = attenuate(adj, flow, v, anchors)
    start, delta = apply(g.net, cold, v, fields["T"])
    assert start is not None and delta == original["updates"]["0"]["analysis"]
    outputs = {}
    budgets = {}
    for name in ("TL", "W", "S", "A"):
        src, initial, air = inputs(case, packet, "C")
        if name != "TL":
            # Replace the surface independently, preserving the same drain temperatures.
            air = inputs(case, alter(packet, info, name), "C")[2]
        with patch.object(oq, "forcing", return_value=(src, initial, air)):
            forecast, _, b = pass_water(case, ix, len(clock) - 1, snapshot(start))
        err = b["start"] - warm["end"] - delta["adjustment_J"] / RHO_CP
        b["restart_relative"] = abs(err) / max(1.0, abs(b["start"]))
        assert b["restart_relative"] < 1e-7
        budgets[name] = b
        outputs[name] = forecast[1:, cols]
        if name == "TL":
            assert b == original["budgets"]["0"]
            with np.load(prior / "travelsky" / (key + ".npz"), allow_pickle=False) as f:
                np.testing.assert_array_equal(outputs[name], f["eligible"])
                np.testing.assert_array_equal(clock[ix + 3 :: 3], f["times"])
                assert f["sites"].tolist() == list(SITES)
        print(key, name, flush=True)
    receipt = {
        "issue": origin,
        "full_h": horizon / 3600,
        "weather": digest(driver),
        "water": cache,
        "budgets": budgets,
        "analysis": delta,
        **info,
    }
    np.savez(dest / (key + ".npz"), times=clock[ix + 3 :: 3], sites=SITES, **outputs)
    (dest / (key + ".json")).write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    run(sys.argv[1], *map(Path, sys.argv[2:]))
