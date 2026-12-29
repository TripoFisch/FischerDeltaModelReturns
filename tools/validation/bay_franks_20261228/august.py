"""Separate constant offset from changes in timing and amplitude."""

import sys

import numpy as np
from exchange import CASES

from audit import series
from ledger import HERE
from score import PRIMARY, save
from validate import EXTRA


def difference(before, after):
    first = before.mean()
    last = after.mean()
    net = np.mean(after**2) - np.mean(before**2)
    mean = last**2 - first**2
    variance = after.var() - before.var()
    np.testing.assert_allclose(mean + variance, net, atol=1e-9, rtol=1e-8)
    return {
        "bias": first,
        "shift": last - first,
        "mse_change": net,
        "mean_component": mean,
        "variance_component": variance,
    }


def study(case):
    arms = {"separate": "reference", "west_split": "west"}
    d = {a: series(case, a) for a in (*arms, *arms.values())}
    result = {
        "initial_pool": d["reference"][0]["start"],
        "innovations": {
            s["site"]: s.get("difference") for s in d["west"][0]["western"]["gauges"]
        },
    }
    with np.load(HERE / (case + "-observed.npz")) as f:
        t = f["t"]
        actual = f["actual"]
        names = f["names"].tolist()
    for trial, base in arms.items():
        for k in (base, trial):
            np.testing.assert_array_equal(t, d[k][1]["t"])
        trace = d[trial][1]["trace"]
        hours = (t - d[base][0]["issue"]) / 3600
        bands = result[trial] = {}
        for name, use in [
            ("all", hours > 0),
            ("first", hours <= 168),
            ("second", hours > 168),
        ]:
            z = trace[np.repeat(use, 3)]
            row = bands[name] = {
                "west_minus_east": float((z[:, 0] - z[:, 1]).mean()),
                "net_east_m3s": float(z[:, 2].mean() / 300),
            }
            for site in PRIMARY:
                j = names.index(site)
                subset = use & np.isfinite(actual[:, j])
                err = [
                    d[a][1]["y"][subset, j] - actual[subset, j] for a in (base, trial)
                ]
                row[site] = {"n": int(subset.sum())}
                if subset.sum() >= 24:
                    row[site].update(difference(*err))
    return result


if __name__ == "__main__":
    rows = {k: study(k) for k in (*CASES, *EXTRA)}
    save("august.json", rows, "--check" in sys.argv)
    for case, d in rows.items():
        print(case, round(d["initial_pool"]), d["innovations"])
        for k in ("separate", "west_split"):
            a = d[k]["all"]
            print(
                k,
                round(a["west_minus_east"], 1),
                round(a["net_east_m3s"], 1),
                [
                    [
                        round(a[s][x], 2)
                        for x in ("bias", "shift", "mse_change", "mean_component")
                    ]
                    for s in PRIMARY
                ],
            )
