"""Paired, magnitude-first review on common historical observations."""

from unittest.mock import patch
import sys
import numpy as np
import qual
import score_slough as old
import tidal_scores as ts
from replay_tide import EMM, CASES, HERE as REF
from score_slough import read
from breach import save, HERE

ROUTES = ("east", "north", "both")
FLOW = (*ROUTES, *(a + "slow" for a in ROUTES), "fill", "drain")
SWITCH = ("mean", "nodes", "edge", "flat", "ordered", "antioch")
ANH = "San Joaquin R at Antioch"
LIB = "Cache Slough at Liberty Island"
TARGET = {**old.TARGETS, 51: ANH}


def get(c, a):
    folder, s = (REF, "margin") if a == "prior" else (HERE, a)
    return np.load(folder / (c + "-" + s + ".npz"))


def metrics(x, o):
    e = x - o
    return dict(rmse=np.mean(e * e) ** 0.5, mae=np.mean(abs(e)), bias=e.mean())


def compare(x, d, o):
    b = metrics(d, o)
    a = metrics(x, o)
    delta = b["rmse"] - a["rmse"]

    def margin(j, k, y):
        return metrics(k, y)["rmse"] - metrics(j, y)["rmse"]

    keep = np.arange(len(o)) != np.argmax(abs((x - o) ** 2 - (d - o) ** 2))
    checks = [margin(x, d, o * s) for s in (0.97, 1.03)] + [
        margin(x[keep], d[keep], o[keep])
    ]
    return dict(
        **a,
        gain=delta,
        pct=100 * delta / b["rmse"],
        stress=checks,
        stable=bool(all(v * delta > 0 for v in checks)),
    )


def truth(arms):
    names, pairs, proof = qual.verify()
    assert len(proof) == 53
    values = {}
    for c, (t, obs, dsm, hold, ix) in pairs.items():
        hours = (t - t[0] + 900) / 3600.0
        series = {}
        for a in ("prior", *arms):
            with get(c, a) as z:
                np.testing.assert_array_equal(t, z["t"])
                series[a] = z["y"][:, ix]
        values[c] = {}
        for band, (lo, hi) in qual.BANDS.items():
            sites = values[c][band] = {}
            for j, n in enumerate(names):
                ok = (
                    (hours > lo)
                    & (hours <= hi)
                    & np.isfinite(obs[:, j])
                    & np.isfinite(dsm[:, j])
                )
                assert ok.sum() >= 24
                y = obs[ok, j]
                other = dsm[ok, j]
                row = sites[n] = dict(
                    n=int(ok.sum()),
                    observed_mean=y.mean(),
                    qual=metrics(other, y),
                    hold=metrics(hold[j], y),
                    aligned=n != EMM,
                )
                for a, x in series.items():
                    row[a] = compare(x[ok, j], other, y)
    stats = {}
    reference = read(qual.HERE / "qual-pairs.json")
    for c, byband in values.items():
        for k, block in byband.items():
            for site, row in block.items():
                for name in ("prior", "qual", "hold"):
                    assert np.isclose(
                        row[name]["rmse"],
                        reference["metrics"][c][k][site][name],
                        rtol=1e-12,
                    )
    for k in qual.BANDS:
        rows = [s for v in values.values() for n, s in v[k].items() if n != EMM]
        assert len(rows) == 21
        out = stats[k] = {}
        for a in ("prior", *arms):
            v = [s[a] for s in rows]
            gains = np.array([r["gain"] for r in v])
            out[a] = dict(
                wins=int((gains > 0).sum()),
                losses=int((gains < 0).sum()),
                stable_wins=sum(r["gain"] > 0 and r["stable"] for r in v),
                stable_losses=sum(r["gain"] < 0 and r["stable"] for r in v),
                mean_rmse={
                    p: np.mean([s[p]["rmse"] for s in rows])
                    for p in (a, "qual", "hold")
                },
                median_pct=np.median([r["pct"] for r in v]),
                hold=sum(int(s[a]["rmse"] < s["hold"]["rmse"]) for s in rows),
                median_win=np.median([r["pct"] for r in v if r["gain"] > 0])
                if (gains > 0).any()
                else None,
                median_loss=np.median([r["pct"] for r in v if r["gain"] < 0])
                if (gains < 0).any()
                else None,
            )
    return dict(stats=stats, pairs=values, archive=qual.DIGEST, inputs=proof)


def broad(arms):
    scores, tides = {}, {}
    for c in CASES:
        scores[c], tides[c] = ts.evaluate(c, arms)
    original = read(REF / "safestart-scores.json")
    for c in CASES:
        for b, sites in scores[c].items():
            for n, s in sites.items():
                ref = original[c][b][n]
                assert s["prior"] == ref["margin"] and s["hold"] == ref["hold"]
    checks = {a: ts.check(scores, tides, a) for a in arms}
    return scores, checks


def run(label, arms):
    result = truth(arms)
    save(label + "-paired.json", result)
    stats = result["stats"]
    if not arms:
        return
    with (
        patch.object(ts, "get", get),
        patch.object(ts, "TARGET", TARGET),
        patch.object(old, "save", save),
        patch.object(old, "HERE", HERE),
    ):
        scores, checks = broad(arms)
        for a, r in checks.items():
            focus = 404 if a in FLOW else 51
            p = r["targets"][focus]
            whole = np.array(list(p["whole"].values()))
            r["wins"] = int((whole[:, 0] < 0).sum())
            r["rmse"], r["mae"] = np.median(whole, axis=0)
            r["week2"] = np.median([v[0] for v in p["week2"].values()])
            good = r["wins"] > len(whole) / 2 and max(r["rmse"], r["mae"]) < 0
            matched = (
                stats["whole"][a]["mean_rmse"][a]
                - stats["whole"]["prior"]["mean_rmse"]["prior"]
            )
            r["qual_mean_change"] = matched
            comp = all(
                stats[k][a]["wins"] >= stats[k]["prior"]["wins"]
                for k in ("whole", "five")
            )
            if a in FLOW:
                good = good and r["week2"] < 0
                if a.endswith("slow"):
                    ref = a.removesuffix("slow")
                    good = (
                        good
                        and r["rmse"] < checks[ref]["rmse"]
                        and r["week2"] < checks[ref]["week2"]
                    )
            else:
                comp = comp and matched < 0
                if a in ("ordered", "antioch"):
                    good = good and r["rmse"] < checks["flat"]["rmse"]
            water = True
            if a in ROUTES:
                r["flow"] = old.hydraulics(a)
                water = all(f["safe"] for f in r["flow"].values())
            elif a.endswith("slow"):
                water = checks[a.removesuffix("slow")]["water"]
            r.update(
                water=water,
                site=bool(good),
                competitor=bool(comp),
                passed=bool(water and comp and good and r["safe"]),
            )
            b = r["bands"]["whole-all"]
            print(
                a,
                r["passed"],
                r["wins"],
                round(100 * r["rmse"], 4),
                round(100 * b["mean"], 4),
                b["new"],
                stats["whole"][a]["wins"],
                round(matched, 4),
                b["worst"][:2],
                round(b["worst"][2] * 100, 3),
            )
    save(label + "-effects.json", checks)
    save(label + "-scores.json", scores)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2:])
