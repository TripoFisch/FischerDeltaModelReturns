"""Open only hash-verified prior Turner development windows."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
from fdmr_plugins.dsm2.operated_quality import clock_of
from shear_score import get, evaluate, CASES, digest, X, W


def hydraulic(d):
    net, q, picks = get(d)
    meta = CASES[d]
    base = X / "season/09-18" if d == "09-18" else W if d == "11-19" else W / d
    src = base / "network.pickle"
    assert digest(src) == meta["water_sha256"]
    with src.open("rb") as file:
        g, h, _, z = pickle.load(file)
    time = clock_of(g, h)
    ix = np.flatnonzero((time >= meta["issue"]) & (time <= meta["last"]))
    assert len(ix) == len(q) and np.all(np.diff(time[ix]) == 300)
    raw = h.flow[ix].astype(float)
    np.testing.assert_allclose(q, raw.mean(axis=2))
    filling = raw[:, :, 0] - raw[:, :, 1]
    slope = np.column_stack([z[k][ix, 0].astype(float) - z[k][ix, -1].astype(float)
                             for k in range(q.shape[1])])
    assert np.isfinite(slope).all() and np.isfinite(filling).all()
    return net, q, picks, filling, slope


def replay(d):
    from reach_storage import solve

    inputs = hydraulic(d)
    net = inputs[0]
    out, checks = {}, {}
    for kind in ("lumped", "distributed", "dynamic"):
        for shear in (False, True):
            name = {"lumped": "identity", "distributed": kind, "dynamic": kind}[kind]
            if shear:
                name = "memory" if kind == "lumped" else kind + "_memory"
            out[name], checks[name] = solve(*inputs, kind, shear)
    assert np.max(abs(out["identity"])) < 1e-7
    data = evaluate(d, net, out, checks)
    previous = Path(__file__).resolve().parents[1] / "turner_shear_20261230" / (d + ".json")
    ref = json.loads(previous.read_bytes())["tests"]["memory"]
    for site in ref["stations"]:
        for metric in ("flow", "stage"):
            for key, score in ref["stations"][site][metric].items():
                now = data["tests"]["memory"]["stations"][site][metric][key]
                np.testing.assert_allclose(now, score, rtol=1e-9, atol=1e-9)
    return data


if __name__ == "__main__":
    for day in sys.argv[2:]:
        result = replay(day)
        (Path(sys.argv[1]) / (day + ".json")).write_text(json.dumps(result, indent=1, allow_nan=False) + "\n")
        print(day, max(x["global_budget"] for x in result["checks"].values()), flush=True)
