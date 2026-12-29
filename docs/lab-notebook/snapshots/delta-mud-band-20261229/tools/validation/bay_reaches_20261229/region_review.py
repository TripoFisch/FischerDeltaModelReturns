"""Compare full-network trial predictions on common observations and clocks.

Every row is one station, issue and period, regardless of reporting density.
Forecast validation and historical reconstruction remain separate.
"""

import csv
from pathlib import Path
import os, sys, json
from unittest.mock import patch
import numpy as np
import paired_review as pr
from margin_tables import SHORT, EMM
from sherman import HERE, SCR, save
from replay_tide import CASES, PRIOR, HERE as TR
from tidal_scores import BANDS
from drivers import cycle

ANTIOCH = "San Joaquin R at Antioch"


def read(c, a):
    return (
        np.load(TR / (c + "-margin.npz"))
        if a == "prior"
        else np.load(SCR / (c + "-" + a + ".npz"))
    )


def assembly(c, arms):
    with np.load(PRIOR / (c + "-observed.npz")) as p:
        t, obs, held, names = p["t"], p["actual"], p["hold"], p["names"].tolist()
    i = json.loads((TR / (c + "-control.json")).read_text())["issue"]
    assert len(set(names)) == len(names) == 43 and np.all(np.diff(t) == 900)
    h = (t - i) / 3600
    assert h[0] == 0.25 and h[-1] == (332 if c == "nov19" else 336)
    series = {}
    for a in ["prior", *arms]:
        with read(c, a) as p:
            np.testing.assert_array_equal(t, p["t"])
            y = series[a] = p["y"]
            assert y.shape == obs.shape and np.isfinite(y).all()
    return h, obs, held, names, series


def csv_rows(name, rows):
    with (HERE / (name + ".csv")).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def observed(arms):
    rows = []
    for c in CASES:
        h, obs, held, names, models = assembly(c, arms)
        for band, (lo, hi) in BANDS.items():
            for j, n in enumerate(names):
                ok = (h > lo) & (h <= hi) & np.isfinite(obs[:, j])
                m = int(ok.sum())
                r = dict(case=c, band=band, site=n, n=m, excluded=2 <= j < 10)
                y = obs[ok, j]
                r["hold"] = (
                    pr.metrics(held[j], y)["rmse"]
                    if m and np.isfinite(held[j])
                    else None
                )
                for a, series in models.items():
                    v = (
                        pr.metrics(series[ok, j], y)
                        if m
                        else {"rmse": None, "mae": None, "bias": None}
                    )
                    for k, b in v.items():
                        r[a if k == "rmse" else a + "_" + k] = b
                rows.append(r)
    return rows


def compare(rows, a, prior="prior", hold=True):
    v = np.array([s[a] for s in rows])
    base = np.array([s[prior] for s in rows])
    assert (base > 0).all()
    d = 100 * (v / base - 1)
    j = int(np.argmax(d))
    r = dict(
        eligible=len(rows),
        before=base.mean(),
        after=v.mean(),
        mean_pct=d.mean(),
        median_pct=np.median(d),
        better=int((v < base).sum()),
        worse=int((v > base).sum()),
        above5=int((d > 5).sum()),
        worst_pct=d[j],
        worst=[rows[j][k] for k in ("case", "site", "band")],
    )
    if hold:
        r["hold"] = {}
        for label, sel in (("all", False), ("excluded", True)):
            h = [
                s for s in rows if s["hold"] is not None and (not sel or s["excluded"])
            ]
            r["hold"][label] = dict(
                n=len(h),
                before=sum(int(s[prior] < s["hold"]) for s in h),
                after=sum(int(s[a] < s["hold"]) for s in h),
                rmse=np.mean([s["hold"] for s in h]) if h else None,
            )
    return r


def qual(arms):
    with patch.object(pr, "get", read):
        d = pr.truth(arms)
    results = {}
    for band in ("whole", "five", "week2"):
        for number in (5, 7):
            rows = [
                v
                for b in d["pairs"].values()
                for n, v in b[band].items()
                if n != EMM
                and (number == 7 or SHORT[n] not in ("Port Chicago", "Prisoners Point"))
            ]
            assert len(rows) == 3 * number
            overall = results[band + str(number)] = {}
            reference = np.array([s["qual"]["rmse"] for s in rows])
            for a in ["prior", *arms]:
                x = np.array([s[a]["rmse"] for s in rows])
                gain = 100 * (1 - x / reference)
                overall[a] = dict(
                    n=len(x),
                    wins=int((gain > 0).sum()),
                    mean=x.mean(),
                    other=reference.mean(),
                    win_pct=np.median(gain[gain > 0]) if (gain > 0).any() else None,
                    loss_pct=-np.median(gain[gain < 0]) if (gain < 0).any() else None,
                    stable_wins=sum(
                        int(s[a]["gain"] > 0 and s[a]["stable"]) for s in rows
                    ),
                )
    return d, results


def discharge(arms, water):
    meta = json.loads((TR / "public-flow.json").read_text())
    report = []
    for c in CASES:
        with np.load(TR / (c + "-usgs.npz")) as r:
            t, q, keys = r["t"], r["flow"], r["keys"].tolist()
        data = {}
        for a in ["prior", *arms]:
            name = "original" if a == "prior" else a
            with np.load(SCR / (c + "-" + name + "-water.npz")) as z:
                np.testing.assert_array_equal(t, z["time"][2::3])
                samples = {}
                for key in keys:
                    j = z["keys"].tolist().index(key)
                    f = meta[str(key)]["fraction"]
                    # Compare to a point reading at the same UTC. Use
                    # the native five-minute volume flux at its midpoint.
                    raw = z["flux"][:, j] @ np.array([1 - f, f])
                    samples[key] = np.interp(t, z["time"] - 150, raw)
            data[a] = samples
        for j, n in enumerate(keys):
            for band, (lo, hi) in dict(BANDS, five=(0, 120)).items():
                h = (t - t[0] + 900) / 3600
                ok = np.isfinite(q[:, j]) & (h > lo) & (h <= hi)
                if ok.sum() < 24:
                    continue
                r = dict(case=c, band=band, site=n, n=int(ok.sum()))
                for a, bykey in data.items():
                    e = pr.metrics(bykey[n][ok], q[ok, j])
                    r[a] = e["rmse"]
                    r[a + "_bias"] = e["bias"]
                    r[a + "_agree"] = np.mean(bykey[n][ok] * q[ok, j] > 0)
                report.append(r)
    return report


def summarize(label, arms, water=False, prior="prior"):
    data = observed(arms)
    csv_rows(label + "-ec", data)
    common, ratings = qual(arms)
    save(label + "-qual.json", common)
    flow = discharge(arms, water) if water else []
    if flow:
        csv_rows(label + "-q", flow)
    stats = dict(comparisons=ratings, control=prior, arms={})
    for a in arms:
        rows = [r for r in data if r["n"] >= 24]
        alerts = sum(r[a] > 1.05 * r[prior] for r in rows)
        d = stats["arms"][a] = dict(worse5=alerts)
        for band in BANDS:
            w = [r for r in rows if r["band"] == band]
            d[band] = compare(w, a, prior)
            target = [r for r in w if r["site"] == ANTIOCH]
            if target:
                d["antioch_" + band] = compare(target, a, prior, False)
        if flow:
            d["flow"] = compare(
                [r for r in flow if r["band"] == "whole"], a, prior, False
            )
            d["flow_all_bands"] = compare(flow, a, prior, False)
        clear = not alerts and (not flow or not d["flow_all_bands"]["above5"])
        for b in ("whole", "week2"):
            clear &= max(d[b]["mean_pct"], d[b]["median_pct"]) <= 1e-10
        for col in d["whole"]["hold"].values():
            clear &= col["after"] >= col["before"]
        for k in ["whole5", "whole7"]:
            clear &= ratings[k][a]["wins"] >= ratings[k][prior]["wins"]
        d["eligible_for_followup"] = bool(clear and d["whole"]["mean_pct"] < 0)
        print(
            a,
            "veto",
            alerts,
            "pct",
            *(round(d[b]["mean_pct"], 5) for b in ("whole", "week2", "antioch_whole")),
            "hold",
            d["whole"]["hold"]["all"]["after"],
            "vsQual",
            ratings["whole5"][a]["wins"],
            round(ratings["whole5"][a]["mean"], 3),
            "q",
            round(d["flow"]["mean_pct"], 6) if flow else "same",
            d["eligible_for_followup"],
        )
    save(label + "-review.json", stats)


if __name__ == "__main__":
    summarize(
        sys.argv[1],
        sys.argv[3:],
        sys.argv[2] == "water",
        os.environ.get("COMPARE", "prior"),
    )
