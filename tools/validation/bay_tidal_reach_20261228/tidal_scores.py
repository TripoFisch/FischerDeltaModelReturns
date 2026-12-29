"""Pair all gauges and apply every registered veto, including shorter leads."""

import json
import sys

import numpy as np
from compare_west import BANDS, broad, measure, median, pairs, relative
from diagnosis import tidal

from drivers import cycle
from replay_tide import CASES, CH, HERE, PRIOR, TARGET, WEST, save


def get(case, arm):
    folder, name = (WEST, "bounded") if arm == "prior" else (HERE, arm)
    return np.load(folder / (case + "-" + name + ".npz"))


def evaluate(case, arms):
    issue = json.loads((HERE / (case + "-control.json")).read_bytes())["issue"]
    with np.load(PRIOR / (case + "-observed.npz")) as p:
        t, obs, hold, names = p["t"], p["actual"], p["hold"], p["names"].tolist()
    assert len(names) == len(set(names)) == 43 and np.all(np.diff(t) == 900)
    hours = (t - issue) / 3600.0
    assert hours[0] == 0.25 and hours[-1] == (332 if case == "nov19" else 336)
    data = {}
    for a in ["prior", *arms]:
        with get(case, a) as p:
            np.testing.assert_array_equal(p["t"], t)
            data[a] = p["y"]
            assert np.isfinite(data[a]).all() and data[a].shape == obs.shape
    out = {}
    for band, (lo, hi) in BANDS.items():
        rows = out[band] = {}
        for j, name in enumerate(names):
            ok = (hours > lo) & (hours <= hi) & np.isfinite(obs[:, j])
            n = int(ok.sum())
            r = rows[name] = {"n": n, "eligible": n >= 24, "withheld": 2 <= j < 10}
            o = obs[ok, j]
            r["hold"] = measure(hold[j] - o) if n and np.isfinite(hold[j]) else None
            for a, y in data.items():
                r[a] = measure(y[ok, j] - o) if n else None
    tide = {
        s: {
            a: tidal(t, obs[:, names.index(s)], y[:, names.index(s)])
            for a, y in data.items()
        }
        for s in TARGET.values()
    }
    return out, tide


def check(report, tides, arm):
    d = broad(report, arm)
    d["safe"] = all(
        not x["losses"]
        and x["new"] >= x["control"]
        and (
            not k.startswith(("whole-", "week2-"))
            or max(x["mean"], x["median"]) <= 1e-10
        )
        for k, x in d["bands"].items()
    )
    d["targets"] = {}
    for c, s in TARGET.items():
        item = d["targets"][c] = {}
        for band in ("whole", "week2"):
            row = [(date, r) for date, site, r in pairs(report, band) if site == s]
            item[band] = {
                date: [relative(r, arm, m) for m in ("rmse", "mae")] for date, r in row
            }
        item["tide"] = {
            date: [v[s]["prior"], v[s][arm]]
            for date, v in tides.items()
            if v[s]["prior"]
        }
    return d


def hydraulics(arm):
    original = json.loads((HERE / "timing.json").read_bytes())
    positions = json.loads((HERE / "public-flow.json").read_bytes())
    flow = {}
    for case in CASES:
        with get(case, arm) as p, np.load(HERE / (case + "-usgs.npz")) as obs:
            flow[case] = {}
            t = obs["t"]
            np.testing.assert_array_equal(t, p["t"])
            for ch, q in zip(obs["keys"].tolist(), obs["flow"].T, strict=True):
                frac = positions[str(ch)]["fraction"]
                step = p["ends"][:, CH.index(ch)] @ np.array([1 - frac, frac])
                model = np.interp(
                    t, t[-1] - 150 + np.arange(1 - len(step), 1) * 300, step
                )
                flow[case][ch] = [original[case]["flow"][str(ch)], cycle(t, q, model)]
    save(arm + "-flow.json", flow)
    for ch in (106, 144, 310, 430):
        r = [v[ch] for v in flow.values()]
        print(
            ch,
            "timing/amp",
            [
                [
                    round(median(x[i]["absolute_minutes"] for x in r), 3),
                    round(median(abs(x[i]["m2"]["amplitude_error"]) for x in r), 3),
                ]
                for i in (0, 1)
            ],
            "max%",
            round(
                100 * max(x[1]["error"]["rmse"] / x[0]["error"]["rmse"] - 1 for x in r),
                3,
            ),
        )


def run(label, arms):
    scores = {}
    tide = {}
    for c in CASES:
        scores[c], tide[c] = evaluate(c, arms)
    original = json.loads((WEST / "joint-scores.json").read_bytes())
    for c, d in scores.items():
        for b, sites in d.items():
            for s, r in sites.items():
                p = original[c][b][s]
                assert r["prior"] == p["bounded"] and r["hold"] == p["hold"]
    summary = {a: check(scores, tide, a) for a in arms}
    save(label + "-scores.json", scores)
    save(label + "-effects.json", summary)
    for a, d in summary.items():
        b = d["bands"]["whole-all"]
        print(
            a,
            d["safe"],
            b["better"],
            b["worse"],
            b["new"],
            "avg/worst %",
            round(b["mean"] * 100, 4),
            b["worst"][:2],
            round(b["worst"][2] * 100, 3),
            "losses",
            sum(len(v["losses"]) for k, v in d["bands"].items() if k.endswith("-all")),
        )
        print(
            "targets",
            [
                (
                    c,
                    round(median(100 * x[0] for x in t["whole"].values()), 3),
                    sum(x[0] < 0 for x in t["whole"].values()),
                )
                for c, t in d["targets"].items()
            ],
        )
        if a in ("axes", "slough", "mainstem"):
            hydraulics(a)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2:])
