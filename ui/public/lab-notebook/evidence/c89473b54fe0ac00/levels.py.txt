"""Simultaneous station and datum-free stage comparisons."""

import sys
from pathlib import Path

import numpy as np
from timing import KEYS, LOCAL, comparison, get_input, masks, record


def change(z):
    return np.r_[np.full(4, np.nan), z[4:] - z[:-4]]


def centered(sim, seen):
    good = np.isfinite(sim + seen)
    if not good.any():
        return sim * np.nan, seen * np.nan
    return sim - sim[good].mean(), seen - seen[good].mean()


def error(x, y, k):
    ok = k & np.isfinite(x + y)
    n = int(ok.sum())
    r = {"n": n, "supported": n >= 48 and n >= 0.75 * int(k.sum())}
    if n:
        a = x[ok]
        b = y[ok]
        r.update(
            rmse=float(np.sqrt(np.mean((a - b) ** 2))),
            bias=float(np.mean(a - b)),
            modeled=float(np.std(a)),
            measured=float(np.std(b)),
            wrong=int((np.sign(a) != np.sign(b)).sum()),
        )
    return r


def covary(a, b, k):
    ok = k & np.isfinite(a + b)
    n = int(ok.sum())
    return {
        "n": n,
        "r": float(np.corrcoef(a[ok], b[ok])[0, 1])
        if n >= 48 and min(a[ok].std(), b[ok].std()) > 0
        else None,
    }


def station(obs, sim, s, sel):
    z = sim[s + "z"]
    g = obs[s, 1]
    flow = comparison(sim[s + "q"], obs[s, 20], sel)
    flow["supported"] = flow["n"] >= 48 and flow["n"] >= 0.75 * int(sel.sum())
    return {"flow": flow, "stage": error(*centered(z, g), sel), "delta_h": error(change(z), change(g), sel)}


def pair(obs, sim, sel):
    dm = sim["TRNz"] - sim["RRIz"]
    do = obs["TRN", 1] - obs["RRI", 1]
    a, b = centered(dm, do)
    err = sim["TRNq"] - obs["TRN", 20]
    return {
        "contrast": error(a, b, sel),
        "change": error(change(dm), change(do), sel),
        "contrast_q": covary(a - b, err, sel),
        "change_q": covary(change(dm) - change(do), err, sel),
    }


def main(w, x, ref, out):
    rows = {}
    for d in KEYS:
        m, _, _t, tag, obs, sim, _ = get_input(d, w, x)
        periods = {}
        for k, sel in masks(tag).items():
            # Use paired Turner flow times for every neighboring series.
            keep = sel & np.isfinite(obs["TRN", 20])
            stations = {s: station(obs, sim, s, keep) for s in LOCAL}
            periods[k] = {
                "reference_slots": int(keep.sum()),
                "sites": stations,
                "trn_rri": pair(obs, sim, keep),
            }
            if k in ("rising", "retreat"):
                print(k, periods[k]["trn_rri"])
                for s, r in stations.items():
                    f = r["flow"]
                    z = r["stage"]
                    j = r["delta_h"]
                    print(
                        s,
                        f.get("n"),
                        f.get("wrong"),
                        f.get("moving"),
                        f.get("opposed"),
                        z["n"],
                        round(z.get("rmse", 0.0), 4),
                        j["n"],
                        j.get("wrong"),
                        round(j.get("rmse", 0.0), 4),
                    )
        rows[d] = {"issue": m["issue"], "water": m["water"], "periods": periods}
    record(rows, out / "neighbours.json")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
