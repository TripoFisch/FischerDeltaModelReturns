"""Match the earlier control and gauge set, including adverse and missing cases."""

import json
import sys

import numpy as np
from bay_franks_20261228.score import BANDS, PRIMARY, measure

from common_west import CASES, DSJ, EMM, HERE, PRIOR, series
from diagnosis import tidal


def read(case, arm):
    with np.load(HERE / (case + "-" + arm + ".npz")) as p:
        return dict(p)


def sample(case, arm, t, prior, names):
    if arm == "prior":
        return prior
    if arm in ("arm", "lower_x", "higher_x"):
        s = read(case, "arm")
        j = names.index(EMM)
        assert j == s["index"]
        np.testing.assert_allclose(s["old"], prior[:, j], rtol=0, atol=1e-5)
        y = prior.copy()
        y[:, j] = s["samples"][:, ("arm", "lower_x", "higher_x").index(arm)]
    else:
        s = read(case, arm)
        y = s["y"]
    np.testing.assert_array_equal(s["t"], t)
    assert np.isfinite(y).all() and y.shape == prior.shape
    return y


def evaluate(case, arms):
    issue = series(case, "west")[0]["issue"]
    prior = series(case, "prior")[1]
    with np.load(PRIOR / (case + "-observed.npz")) as p:
        t, obs, hold, names = p["t"], p["actual"], p["hold"], p["names"].tolist()
    assert len(names) == len(set(names)) == 43 and np.all(np.diff(t) == 900)
    np.testing.assert_array_equal(t, prior["t"])
    hours = (t - issue) / 3600
    assert hours[0] == 0.25 and hours[-1] == (332 if case == "nov19" else 336)
    data = {a: sample(case, a, t, prior["y"], names) for a in arms}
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
        for s in (EMM, DSJ)
    }
    return out, tide


def relative(row, arm, metric="rmse"):
    x = row[arm][metric]
    p = row["prior"][metric]
    return (x - p) / max(abs(p), 1e-10)


def pairs(scores, band, held=False):
    return [
        (case, site, r)
        for case, d in scores.items()
        for site, r in d[band].items()
        if r["eligible"] and (not held or r["withheld"])
    ]


def median(values):
    return float(np.median(list(values)))


def wins(rows, arm):
    return sum(r[arm]["rmse"] < r["hold"]["rmse"] for c, s, r in rows if r["hold"])


def broad(scores, arm):
    result = {}
    safe = True
    for band in BANDS:
        for group in ("all", "held"):
            rows = pairs(scores, band, group == "held")
            rel = np.array([relative(r, arm) for c, s, r in rows])
            loss = [
                (c, s, v) for (c, s, r), v in zip(rows, rel, strict=True) if v > 0.05
            ]
            worst = rows[int(rel.argmax())]
            p, n = wins(rows, "prior"), wins(rows, arm)
            passed = not loss and n >= p and median(rel) <= 1e-10
            if band in ("whole", "week2"):
                safe &= passed
            result[band + "-" + group] = {
                "pairs": len(rows),
                "hold": sum(r["hold"] is not None for c, s, r in rows),
                "control": p,
                "new": n,
                "better": int((rel < -1e-9).sum()),
                "worse": int((rel > 1e-9).sum()),
                "median": median(rel),
                "mean": float(rel.mean()),
                "worst": [*worst[:2], float(rel.max())],
                "losses": loss,
                "safe": passed,
            }
    return {"broad": safe, "bands": result}


def objective(report, tides, arm):
    targets = {}
    for s in [DSJ, EMM, *PRIMARY]:
        d = targets[s] = {}
        for b in ("whole", "week2"):
            rs = [r for c, site, r in pairs(report, b) if s == site]
            d[b] = {
                "better": sum(relative(r, arm) < 0 for r in rs),
                "n": len(rs),
                "median": median(relative(r, arm) for r in rs),
                "mae": median(relative(r, arm, "mae") for r in rs),
                "bias": median(
                    abs(r[arm]["bias"]) - abs(r["prior"]["bias"]) for r in rs
                ),
            }
        changes = [v[s] for v in tides.values() if s in v and v[s]["prior"]]
        if changes:
            d["m2"] = {
                k: {a: median(abs(v[a][k]) for v in changes) for a in ["prior", arm]}
                for k in ("delay", "amplitude_error")
            }
            d["m2"]["n"] = len(changes)
    ok = False
    if arm == "graph":
        ok = all(
            relative(report["aug19"][b][s], arm, m) < 0
            for s in PRIMARY
            for b, m in [("whole", "rmse"), ("whole", "mae"), ("week2", "rmse")]
        )
        ok &= (
            median(
                relative(r, arm)
                for c, s, r in pairs(report, "whole", True)
                if c == "aug19"
            )
            < 0
        )
    if arm == "arm":
        d = targets[EMM]
        ok = all(d[b]["better"] > d[b]["n"] / 2 for b in ("whole", "week2"))
        ok &= d["m2"]["n"] >= 4 and all(
            d["m2"][k][arm] < d["m2"][k]["prior"] for k in ["delay", "amplitude_error"]
        )
    if arm == "both":
        ok = all(
            targets[s][b]["median"] < 0
            for b in ["whole", "week2"]
            for s in [DSJ, *PRIMARY]
        )
        ok &= all(
            targets[DSJ][b]["better"] > targets[DSJ][b]["n"] / 2
            for b in ("whole", "week2")
        )
        ok &= all(targets[DSJ]["whole"][k] <= 0 for k in ("mae", "bias"))
    return {"targets": targets, "objective": ok}


def save(name, content, check):
    src = json.dumps(content, indent=1, allow_nan=False) + "\n"
    path = HERE / name
    if check:
        assert src == path.read_text(), name
    else:
        path.write_text(src)


def evaluate_all(tag, others, check=False):
    report = {}
    tides = {}
    for c in CASES:
        report[c], tides[c] = evaluate(c, ["prior", *others])
    decision = {}
    for a in others if tag != "joint" else []:
        d = decision[a] = {**broad(report, a), **objective(report, tides, a)}
        d["pass"] = d["broad"] and d["objective"]
        r = d["bands"]
        print(
            a,
            d["broad"],
            d["objective"],
            [
                (
                    r[k]["new"],
                    r[k]["hold"],
                    len(r[k]["losses"]),
                    round(r[k]["median"] * 100, 2),
                )
                for k in ("whole-all", "whole-held", "week2-all", "week2-held")
            ],
        )
    for part, z in zip(
        ("scores", "tide", "decision"), (report, tides, decision), strict=True
    ):
        if z:
            save(tag + "-" + part + ".json", z, check)
    return report, tides, decision


if __name__ == "__main__":
    for s, arms in [
        ("emmaton", ["arm", "lower_x", "higher_x"]),
        ("dutch", ["both", "broad"]),
        ("start", ["graph", "flat"]),
    ]:
        if len(sys.argv) == 1 or s in sys.argv or "--check" in sys.argv:
            evaluate_all(s, arms, "--check" in sys.argv)
