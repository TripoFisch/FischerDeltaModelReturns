"""Reassess changing stage contrasts on identical support. No hydraulic forcing."""

import sys
from pathlib import Path

import numpy as np
from levels import centered, change, covary, error
from offset import shift
from timing import KEYS, LOCAL, comparison, get_input, masks, record


def trial(q, y, a, b, u, v, sel, steps):
    dm = a - b
    do = u - v
    sensitivity = shift(u, steps) - v
    common = np.isfinite(dm + do + sensitivity + q + y)
    results = {}
    c = common & sel
    dc = c & np.isfinite(change(dm) + change(do) + change(sensitivity))
    for k, delta in (("nominal", do), ("conditional", sensitivity)):
        x, z = centered(np.where(common, dm, np.nan), np.where(common, delta, np.nan))
        results[k] = {
            "contrast": error(x, z, c),
            "delta_h": error(change(dm), change(delta), dc),
            "current_correlation": covary(x - z, q - y, c),
        }
    results["flow"] = comparison(q, y, c)
    results["slots"] = int(sel.sum())
    return results


def main(w, x, ref, out):
    rows = {}
    for d in KEYS:
        meta, _, _t, tag, obs, sim, _ = get_input(d, w, x)
        steps = -4 if d < "11-02" else 0
        periods = {}
        for k, sel in masks(tag).items():
            sites = {}
            for s in LOCAL:
                if s == "TRN":
                    continue
                r = trial(
                    sim["TRNq"],
                    obs["TRN", 20],
                    sim["TRNz"],
                    sim[s + "z"],
                    obs["TRN", 1],
                    obs[s, 1],
                    sel,
                    steps,
                )
                sites[s] = r
                if s == "RRI":
                    print(
                        d,
                        k,
                        r["flow"]["n"],
                        r["flow"]["wrong"],
                        [
                            (
                                name,
                                *[round(a["contrast"][j], 4) for j in ("rmse", "measured", "modeled")],
                                round(a["delta_h"]["rmse"], 4),
                                round(a["current_correlation"]["r"], 4),
                            )
                            for name, a in list(r.items())[:2]
                        ],
                    )
            periods[k] = sites
        rows[d] = {
            "issue": meta["issue"],
            "water": meta["water"],
            "minutes": steps * 15,
            "periods": periods,
        }
    record(rows, out / "contrast.json")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
