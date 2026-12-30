"""Short-interval thermal association at Turner. No routing or source adjustments."""

import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from branches import readings
from timing import KEYS, connect, get_input, masks, record


def series(db, s, t):
    a = readings(db, s, t[0], t[-1])
    return np.array([a.get(k, (np.nan, None))[0] for k in t], float)


def gain(q, vol):
    """First-order perfectly mixed volume with water entering from the river."""
    return -np.expm1(3600.0 * np.minimum(q, 0.0) / vol)


def summarize(y, contrast, q, m, vol, k):
    ok = k & np.isfinite(y + contrast + q + m + vol) & (vol > 0)
    result = {"n": int(ok.sum())}
    if not ok.any():
        return result
    obs = y[ok]
    g = contrast[ok]
    size = vol[ok]
    result["bias"] = float(obs.mean())
    result["rms"] = {}
    result["response"] = {}
    for label, speed in (("gauge", q[ok]), ("model", m[ok]), ("hold", np.zeros_like(obs))):
        residual = obs - g * gain(speed, size)
        result["rms"][label] = float(np.sqrt(np.mean(residual**2)))
        if label == "hold":
            continue
        groups = result["response"][label] = {}
        for name, drift in (("in", speed < 0), ("out", speed > 0)):
            use = drift & (abs(g) >= 0.1)
            groups[name] = {
                "eligible": int(use.sum()),
                "toward": int((use & (abs(obs - g) < abs(g))).sum()),
                "same_sign": int((use & (obs * g > 0.0)).sum()),
            }
    return result


def inputs(w, x, db, d):
    meta, _, t, c, obs, sim, _ = get_input(d, w, x)
    y = series(db, "TRN", t)
    river = series(db, "RRI", t)
    neighbor = series(db, "HOL", t)
    with np.load(x / "turner" / (d + ".npz")) as f:
        np.testing.assert_array_equal(t, f["clock"][: len(t)])
        vol = f["172vol"][: len(t)]
    assert np.all(vol > 0.0)
    return meta, t, c, y, river, neighbor, vol, obs["TRN", 20], obs["TRN", 21], sim["TRNq"]


def one(w, x, db, d):
    meta, t, c, y, river, neighbor, vol, q, v, m = inputs(w, x, db, d)

    def valid(a):
        return int(np.isfinite(a).sum())

    rec = {
        "issue": meta["issue"],
        "water": meta["water"],
        "n": len(t),
        "availability": {
            k: valid(a)
            for k, a in (("TRN", y), ("RRI", river), ("HOL", neighbor), ("flow", q), ("velocity", v))
        },
        "periods": {},
    }
    changes = y[4:] - y[:-4]
    net = changes - (neighbor[4:] - neighbor[:-4])
    robust = (abs(v) > 0.03) & (np.sign(v) == np.sign(q))
    for period, sel in masks(c).items():
        by = rec["periods"][period] = {}
        for name, use in (("hour", sel & (t % 3600 == 0)), ("quarter", sel)):
            settings = by[name] = {}
            for group, mask in (("all", use), ("robust", use & robust)):
                settings[group] = {}
                for label, diff in (("raw", changes), ("after_holland", net)):
                    settings[group][label] = summarize(
                        diff, (river - y)[:-4], q[:-4], m[:-4], vol[:-4], mask[:-4]
                    )
    return rec


def main(w, x, ref, out):
    with closing(connect(ref)) as db:
        cases = {d: one(w, x, db, d) for d in KEYS}
    record(cases, out / "temperature.json")
    for d, r in cases.items():
        print(d, r["availability"])
        for name, entry in r["periods"]["all"]["hour"].items():
            print(
                name, [(v["n"], [round(y, 5) for y in v.get("rms", {}).values()]) for v in entry.values()]
            )
        if d == "10-18":
            print(r["periods"]["all"]["hour"]["robust"]["raw"])
            print(r["periods"]["rising"]["hour"]["all"]["raw"])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
