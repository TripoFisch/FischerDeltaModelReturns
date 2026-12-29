"""Compare six starts on fixed support. Positive squared changes mean a loss."""

import pandas as pd, numpy as np, json, sys
from sherman import HERE
from collections import defaultdict


def read(tag):
    return json.loads((HERE / (tag + ".json")).read_bytes())


def review(group):
    frame = pd.read_csv(HERE / f"{group}-ec.csv")
    frame = frame[frame.n >= 24]
    ref = read(group + "-review")
    comp = ref["comparisons"]
    opt = pd.read_csv(HERE / f"{group}-verification.csv")
    rec = pd.read_csv(HERE / f"{group}-extended.csv")
    rows = []
    for arm, summary in ref["arms"].items():
        station = opt[(opt.method == arm) & (opt.scope == "original")]
        marginal = opt[(opt.method == arm) & (opt.scope != "original")]
        for band, x in frame.groupby("band"):
            growth = x[arm] ** 2 - x.prior**2
            trend = x[arm + "_bias"] ** 2 - x.prior_bias**2
            diff = x[arm] - x.prior
            worse = diff.idxmax()
            gap = x.prior_bias > 0.0
            q = rec[(rec.new == 1) & (rec.band == band) & (rec.agency == "merged")]
            z = summary[band]
            assert z["eligible"] == len(x) and abs(z["after"] - x[arm].mean()) < 1.0e-8

            def block(key):
                d = diff.groupby(x[key]).agg(["size", "sum"])
                return ((diff.sum() - d["sum"]) / (len(x) - d["size"])).max()

            rows.append(
                dict(
                    group=group,
                    arm=arm,
                    band=band,
                    n=len(x),
                    base=x.prior.mean(),
                    estimate=x[arm].mean(),
                    improve=(diff < 0).sum(),
                    bias2=trend.mean(),
                    osc2=(growth - trend).mean(),
                    high=diff[gap].mean(),
                    low=diff[~gap].mean(),
                    change=(x[arm + "_bias"] - x.prior_bias).mean(),
                    seen=diff[~x.excluded].mean(),
                    independent=diff[x.excluded].mean(),
                    omit=block("site"),
                    drop=block("case"),
                    worst=x.site.loc[worse],
                    date=x.case.loc[worse],
                    maximum=diff.loc[worse],
                    biasworst=trend.loc[worse],
                    shapeworst=(growth - trend).loc[worse],
                    hold=z["hold"]["all"]["after"],
                    veto=z["above5"],
                    stress=station[station.band == band].largest.max(),
                    west=marginal[marginal.band == band].largest.max(),
                    added=len(q),
                    restored=(q[arm] - q.prior).mean(),
                    newstress=(100 * (q[arm] / q.prior - 1.0)).max(),
                    **{k: comp[k][arm]["mean"] - comp[k][arm]["other"] for k in comp},
                    **{k + "n": comp[k][arm]["wins"] for k in comp},
                )
            )
    return rows


def prep(label, groups):
    grp = [r for g in groups for r in review(g)]
    t = pd.DataFrame(grp)
    t.to_csv(HERE / (label + "-rms.csv"), index=False)


def prior():
    rows = []
    for c in "aug19 sep03 oct03 oct18 nov02 nov19".split():
        x = pd.read_csv(HERE / (c + "-replacement.csv"))
        for g, b in [
            ("all", x),
            ("active", x[x.active]),
            ("width", x[x.supported]),
            ("simple", x[x.narrow]),
        ]:
            rows.append(
                dict(
                    case=c,
                    subset=g,
                    n=len(b),
                    configured=b.configured.median(),
                    prior=b.predicted.median(),
                    shear=b.shear.median(),
                    larger=(b.predicted > b.configured).sum(),
                    mean_ratio=b.ratio.mean(),
                    ratio=b.ratio.median(),
                )
            )
    pd.DataFrame(rows).to_csv(HERE / "delta-shear.csv", index=False)
    rows = []
    for g in ("bankturn", "lowturn", "basegrid"):
        for p in HERE.glob("*-" + g + "-join.json"):
            z = json.loads(p.read_bytes())
            a = z["island"]
            rows.append(
                dict(
                    case=p.name.split("-")[0],
                    arm=z["profile"],
                    low=a["min_m3"],
                    high=a["max_m3"],
                    exchange=a["gross_m3"],
                    error=a["gross_fraction"],
                    water=z["control"]["water_continuity"],
                    residual=z["control"]["residual"],
                    wet=a["ever_wet"],
                    geometry=z["identity"]["geometry"],
                )
            )
    assert len(rows) == 18
    pd.DataFrame(rows).to_csv(HERE / "island-metrics.csv", index=False)


if __name__ == "__main__":
    if sys.argv[1] == "first":
        prior()
        prep(
            "delta-cover",
            "riverdisp shelfdisp pocketsalt mixclock exposure reflood fixedtime twotime".split(),
        )
        prep("delta-shared", "bankturn basegrid lowturn".split())
    else:
        prep("delta-time", ["dualclock", "localclock"])
