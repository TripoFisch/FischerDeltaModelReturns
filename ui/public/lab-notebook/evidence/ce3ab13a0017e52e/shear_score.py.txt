"""Compare only the previously studied quarter-hour observations."""
import json
import os
import pickle
import sys
from pathlib import Path

import numpy as np
from fdmr_plugins.dsm2.operated_quality import clock_of
from run import measurement, observations
from shear import advance, coefficients
from water import CASES, SITES, digest

PREV = Path(__file__).resolve().parents[1] / "delta_turner_transient_20261230"
W, X = Path(os.environ["W"]), Path(os.environ["X"])


def get(d):
    meta = CASES[d]
    base = X / "season/09-18" if d == "09-18" else W if d == "11-19" else W / d
    src = base / "network.pickle"
    assert digest(src) == meta["water_sha256"]
    with src.open("rb") as f:
        g, h, _, _z = pickle.load(f)
    t = clock_of(g, h)
    ix = np.flatnonzero((t >= meta["issue"]) & (t <= meta["last"]))
    assert t[ix[0]] == meta["issue"] and np.all(np.diff(t[ix]) == 300)
    net = dict(np.load(X / "turnerfork" / (d + ".npz")))
    np.testing.assert_array_equal(t[ix[3::3]], net["clock"])
    np.testing.assert_array_equal(g.net.up, net["start"])
    np.testing.assert_array_equal(g.net.down, net["end"])
    picks = np.array([g.channel_ids.index(k) for k, _ in SITES.values()])
    f = np.array([v[1] for v in SITES.values()]) * 0.3048 / net["length"][picks]
    net["fractions"] = f
    q = h.flow[ix].mean(axis=2, dtype=float)
    for j, s in enumerate(SITES):
        old = h.flow[ix[3::3], picks[j]].astype(float)
        np.testing.assert_allclose(old[:, 0] * (1 - f[j]) + old[:, 1] * f[j], net[s + "q"], atol=1e-9)
    assert q.shape[1] == 553
    return net, q, picks


def masks(d, t):
    mark = np.load(X / "heatreturns/pulse" / (d + ".npz"))
    ix = np.searchsorted(t, mark["t"])
    np.testing.assert_array_equal(t[ix], mark["t"])
    base = np.zeros(len(t))
    base[ix] = mark["base"][:, 1]
    up = np.diff(base, prepend=0) > 0
    return {"rising": (base > 0.01) & up, "falling_or_steady": (base > 0.01) & ~up, "other": base <= 0.01}


def evaluate(d, net, output, checks):
    t = net["clock"]
    obs, hold = observations(X, d, t)
    groups = masks(d, t)
    tests = {}
    for name, changes in output.items():
        stations = {}
        passage = {}
        for j, s in enumerate(SITES):
            flow = net[s + "q"] + changes[:, j, 0]
            stage = net[s + "z"] + changes[:, j, 1]
            stations[s] = {"flow": measurement(flow, obs[s, 20]), "stage": measurement(stage, obs[s, 1], True)}
            if s == "TRN":
                for key, keep in groups.items():
                    stat = measurement(flow[keep], obs[s, 20][keep])
                    for field in ("delay", "amplitude", "truth_amp"):
                        stat.pop(field, None)
                    passage[key] = stat
        tests[name] = {"stations": stations, "passage": passage}
    old = json.loads((PREV / (d + ".json")).read_bytes())["tests"]["identity"]
    for cat in ("stations", "passage"):
        for key in old[cat]:
            for sub in (["stage", "flow"] if cat == "stations" else [None]):
                a = old[cat][key]
                b = tests["identity"][cat][key]
                if sub:
                    a, b = a[sub], b[sub]
                assert a.keys() == b.keys()
                np.testing.assert_allclose(list(a.values()), [b[k] for k in a], atol=1e-7)
    return {"day": d, "water_sha256": CASES[d]["water_sha256"], "hold": {
        s: {"age_quarters": age, "score": measurement(np.full(len(t), v), obs[s, 20])}
        for s, (v, age) in hold.items()}, "tests": tests, "checks": checks}


def replay(d):
    net, q, picks = get(d)
    _, _, excess, weight = coefficients(net)
    params = {"identity": (excess * 0, weight), "memory": (excess, weight), "inertia": (excess, np.ones_like(weight))}
    outputs, checks = {}, {}
    for mode, (shape, w) in params.items():
        outputs[mode], checks[mode] = advance(net, q, picks, shape, w)
    assert np.max(abs(outputs["identity"])) < 1e-7
    return evaluate(d, net, outputs, checks)


if __name__ == "__main__":
    target = Path(sys.argv[1])
    for d in sys.argv[2:]:
        record = replay(d)
        (target / (d + ".json")).write_text(json.dumps(record, allow_nan=False, indent=1) + "\n")
        print(d, [round(k["stations"]["TRN"]["flow"]["rmse"], 4) for k in record["tests"].values()], flush=True)
