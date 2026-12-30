"""Separate the observed-to-forecast joins for wind, air and drainage temperature."""

from pathlib import Path
import hashlib
import json
import sys
from unittest.mock import patch

import numpy as np

from sky import prepare
from clock_scores import DT, KEYS, SITES
from forcing import inputs, weather, oq
from local_cycles import revise
import judge

ARMS = ("L", "air_raw", "wind_raw", "both_raw", "surface_only")


def splice(data, sky, arm):
    assert arm in ARMS
    full, _ = weather(data, sky)
    fields = full["weather"]
    t = data["start"] + np.arange(len(fields["air_temperature"])) * DT
    mask = t > data["issue"]
    stamps = np.array([v["t"] for v in sky["points"]])
    change = []
    if arm in ("air_raw", "both_raw", "surface_only"):
        change.append("air_temperature")
    if arm in ("wind_raw", "both_raw"):
        change.append("wind_speed")
    for k in change:
        v = np.array(fields[k], dtype=float)
        v[mask] = np.interp(t[mask], stamps, [p[k] for p in sky["points"]])
        if k == "wind_speed":
            v[mask] = np.maximum(v[mask], 0.0)
        fields[k] = v.tolist()
    pkt, limits = revise(full, data, sky, "L")
    for k, a in pkt["weather"].items():
        np.testing.assert_array_equal(
            np.asarray(a)[~mask], np.asarray(data["weather"][k])[~mask]
        )
    return pkt, limits


def run(key, work, root, out):
    assert key in KEYS
    case, control, ref, logs = prepare(key, work, root)
    _, _, cfg, data, g, w, geom, clock = case
    times = clock[clock % DT == 0]
    after = times > data["issue"]
    lookup = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    columns = [lookup[s] for s in SITES]
    sky = json.loads(
        (root / ("sky_extra" if key == "09-18" else "sky") / "driver.json").read_bytes()
    )[key]
    with np.load(root / "switch" / (key + ".npz")) as f:
        np.testing.assert_array_equal(f["times"], times[after])
        assert tuple(f["sites"]) == tuple(SITES)
        values = {"base": f["base"], "L": f["L"]}
    original, initial, _ = inputs(case, control, "C")
    for name in ARMS:
        packet, info = splice(data, sky, name)
        if name == "L":
            assert packet == control
        source, start, surface = inputs(case, packet, "C")
        assert start == initial
        if name == "surface_only":
            source = original
        changed = 0
        for k, v in source.conc.items():
            np.testing.assert_array_equal(
                v[clock <= data["issue"]], original.conc[k][clock <= data["issue"]]
            )
            if not np.array_equal(v, original.conc[k]):
                changed += 1
        assert (changed > 0) == (name in ("air_raw", "both_raw"))
        for k, v in source.boundary.items():
            np.testing.assert_array_equal(v, original.boundary[k])
        layer, budget = oq.carry(
            "temperature", g, w, times, geom, (source, start, surface), first=1
        )
        v = layer.channels
        assert budget["relative_error"] < 1.0e-7 and -2 <= v.min() and v.max() <= 45
        sha = hashlib.sha256(v.astype("<f4").tobytes()).hexdigest()
        if name == "L":
            assert sha == ref["ledger"]["L"]["digest"]
            warm = v[~after].copy()
            np.testing.assert_array_equal(v[after][:, columns], values["L"])
        else:
            np.testing.assert_array_equal(v[~after], warm)
            values[name] = v[after][:, columns]
        logs["ledger"][name] = dict(
            digest=sha,
            budget=budget,
            limits=info,
            low=float(v.min()),
            high=float(v.max()),
            changed_ports=changed,
        )
        print(key, name, sha[:12], flush=True)
    np.savez(out / (key + ".npz"), times=times[after], sites=SITES, **values)
    (out / (key + ".json")).write_text(json.dumps(logs, allow_nan=False))


def score(out, archive):
    with patch.dict(judge.ARMS, {"join": ARMS}):
        data = judge.verify("join", out, archive, KEYS)
    for name, checks in data["checks"].items():
        checks["passes_join"] = bool(
            checks["L"]["passed"]
            and checks["L"]["lead"]["day_1"] < 1
            and max(
                max(checks["base"]["site"].values()),
                max(checks["base"]["lead"].values()),
                checks["base"]["september_rvb"],
            )
            <= 1.05
        )
    return data


if __name__ == "__main__":
    if sys.argv[1] == "verify":
        print(json.dumps(score(*map(Path, sys.argv[2:])), indent=2, allow_nan=False))
    else:
        run(sys.argv[1], *map(Path, sys.argv[2:]))
