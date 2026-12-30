"""Compare the same semidiurnal component across clocks and neighboring gauges."""

import sys
from pathlib import Path

import numpy as np
from timing import KEYS, LOCAL, get_input, record

MINUTES = 745
W = 2 * np.pi / MINUTES
PEERS = tuple(k for k in LOCAL if k != "TRN")


def wrap(minutes):
    return float((minutes + MINUTES / 2) % MINUTES - MINUTES / 2)


def middle(xs):
    anchor = xs[0]
    return wrap(anchor + float(np.median([wrap(x - anchor) for x in xs])))


def sample(t, y):
    z = 2 * np.mean((y - y.mean()) * np.exp(-1j * W * (t / 60)))
    return {"minutes": float(-np.angle(z) / W), "magnitude": float(abs(z))}


def pair(t, series):
    ok = np.isfinite(np.stack(list(series.values()))).all(axis=0)
    r = {"n": int(ok.sum())}
    if ok.mean() >= 0.75:
        r.update({k: sample(t[ok], v[ok]) for k, v in series.items()})
    return r


def by_phase(t, m, y):
    station = {}
    peers = {}
    for code, key in ((1, "z"), (20, "q")):
        for s in LOCAL:
            name = s + key
            r = pair(t, {"model": m[name], "field": y[s, code]})
            station[name] = r
            if s != "TRN":
                q = pair(
                    t, {"ours": m["TRN" + key], "peer": m[name], "trn": y["TRN", code], "other": y[s, code]}
                )
                out = peers[name] = {"n": q["n"]}
                if "ours" in q:
                    out.update(
                        model=wrap(q["ours"]["minutes"] - q["peer"]["minutes"]),
                        field=wrap(q["trn"]["minutes"] - q["other"]["minutes"]),
                    )
    station["TRNv"] = pair(t, {"field": y["TRN", 21]})
    panel = {}
    for label in ("field", "model"):
        p = middle([station[s + "z"][label]["minutes"] for s in PEERS if label in station[s + "z"]])
        panel[label] = p
        for name, r in station.items():
            if label in r:
                r[label]["relative"] = wrap(r[label]["minutes"] - p)
    return {"station": station, "pair": peers, "panel": panel}


def shift(a, k):
    out = np.roll(a, -k)
    if k < 0:
        out[:-k] = np.nan
    if k > 0:
        out[-k:] = np.nan
    return out


def stress(a, b, u, v):
    outputs = {}
    diffs = {"original": u - v}
    for k, label in ((-4, "earlier"), (4, "later")):
        p, q = shift(u, k), shift(v, k)
        diffs["turner_" + label] = p - v
        diffs["neighbor_" + label] = u - q
        diffs["both_" + label] = p - q
    ok = np.isfinite(a + b)
    for x in diffs.values():
        ok &= np.isfinite(x)
    outputs["n"] = int(ok.sum())
    if ok.mean() >= 0.75:
        for key, val in diffs.items():
            err = (a - b - val)[ok]
            outputs[key] = float(np.std(err))
    return outputs


def main(w, x, ref, out):
    rows = {}
    for d in KEYS:
        m, _, t, _, y, sim, _ = get_input(d, w, x)
        r = by_phase(t, sim, y)
        if d < "11-02":
            r["stress"] = {s: stress(sim["TRNz"], sim[s + "z"], y["TRN", 1], y[s, 1]) for s in PEERS}
        r.update(water=m["water"], issue=m["issue"])
        rows[d] = r
        print(d, "phase", *(round(r["panel"][k], 1) for k in ("field", "model")))
        print(
            [
                (
                    s,
                    *[
                        round(r["station"][s].get(k, {}).get("relative", 999), 1)
                        for k in ("field", "model")
                    ],
                )
                for s in ("TRNz", "TRNq", "TRNv", "RRIz", "HOLz", "OH4z", "OBIz", "MDMz")
            ]
        )
        if "stress" in r:
            print("TRN-RRI", *[round(100 * z, 1) for z in list(r["stress"]["RRI"].values())[1:]])
    record(rows, out / "offset.json")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
