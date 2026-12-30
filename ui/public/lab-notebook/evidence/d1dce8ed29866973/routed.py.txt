"""Run the tested upstream cycles through the full Delta heat calculation."""

from pathlib import Path
import copy
import hashlib
import json
import sqlite3
import sys
from unittest.mock import patch

import numpy as np
from trace_heat import load, oq
from clock_scores import ARCHIVE, digest, KEYS, DT, SITES, readings, HERE
from sky import CONTROL
from inflow import meteorology, PAST
from rhythm import predict
from judge import checks
import pairing

MODES = ("base", "solar", "both", "binned")


def run(key, work, root, archive, out):
    assert key in KEYS and digest(archive) == ARCHIVE
    ref, water, cfg, data, g, w, geo, clock = load(key, work, root / "season" / "09-18")
    previous = json.loads(CONTROL.read_bytes())["issues"][key]["meta"]
    origin = data["issue"]
    assert water == previous["water"] and origin == previous["issue"]
    expected = (
        ref["runs"]["control"]["sha256"] if key == "09-18" else ref["heat_sha256"]
    )
    sites = {q["site"]: g.channel_ids.index(q["channel"]) for q in cfg["temp_checks"]}
    cols = [sites[s] for s in SITES]
    times = clock[clock % DT == 0]
    t, ix, met = meteorology(data, root, key, previous, cfg["temperature"]["scalars"])
    db = sqlite3.connect(archive.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    estimates = {}
    for cfg_s in cfg["temperature"]["water"]:
        name = cfg_s["name"]
        past = readings(db, cfg_s["site"], t[0], origin)
        series = np.asarray(data["temperature"][name])[ix[PAST:]]
        assert np.all(series == series[0])
        estimates[name], info = predict(t, met, past, float(series[0]))
        assert (
            info
            == json.loads((HERE / "rhythm.json").read_bytes())["records"][key][name][
                "info"
            ]
        )
    db.close()
    meta = dict(issue=origin, full_h=previous["full_h"], water=water, ledger={})
    values = {}
    for j, name in enumerate(MODES):
        packet = copy.deepcopy(data)
        if j:
            for source, forecasts in estimates.items():
                a = np.asarray(data["temperature"][source], dtype=float).copy()
                a[ix[PAST:]] = forecasts[:, j]
                packet["temperature"][source] = a.tolist()
        inputs = oq.forcing(packet, cfg, "temperature", g, clock)
        layer, budget = oq.carry("temperature", g, w, times, geo, inputs, first=1)
        v = layer.channels
        sha = hashlib.sha256(v.astype("<f4").tobytes()).hexdigest()
        assert -2 <= v.min() and v.max() <= 45 and budget["relative_error"] < 1e-7
        if not j:
            assert sha == expected
            warm = v[times <= origin].copy()
        else:
            np.testing.assert_array_equal(warm, v[times <= origin])
        values[name] = v[times > origin][:, cols]
        meta["ledger"][name] = dict(
            sha256=sha, low=float(v.min()), high=float(v.max()), budget=budget
        )
        print(key, name, sha[:12], flush=True)
    np.savez(out / (key + ".npz"), times=times[times > origin], sites=SITES, **values)
    (out / (key + ".json")).write_text(json.dumps(meta, allow_nan=False))


def verify(folder, archive):
    controls = json.loads(CONTROL.read_bytes())["issues"]
    with patch.object(pairing, "WINDOWS", KEYS), patch.object(pairing, "MODES", MODES):
        v = pairing.summary(folder, archive)
    for k, row in v["issues"].items():
        for period, sites in row["metrics"].items():
            earlier = controls[k]["metrics"][period]
            assert set(sites) == set(earlier)
            for s, record in sites.items():
                for n in ("base", "hold"):
                    assert record.get(n) == earlier[s].get(n)
    assert v["lead"]["all"]["n"] == 50954 and v["common"]["all"]["n"] == 50345
    for method in MODES[1:]:
        rules = checks(v, method, "base")
        n = sum(x < 1 for x in rules["site"].values())
        rules.update(improved_sites=n, passed=rules["passed"] and n >= 4)
        v["checks"][method] = rules
    return v


if __name__ == "__main__":
    if sys.argv[1] == "verify":
        print(json.dumps(verify(*map(Path, sys.argv[2:])), allow_nan=False, indent=2))
    else:
        run(sys.argv[1], *map(Path, sys.argv[2:]))
