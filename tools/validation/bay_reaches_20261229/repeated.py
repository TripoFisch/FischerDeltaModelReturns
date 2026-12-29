"""Consistent meter perturbations and their opposite on the same raw readings."""

from compound_audit import build, HERE
import pandas as pd
import numpy as np
import sys


def check(keys, out):
    rows = []
    names = ["ref", "up", "low", "swap", "anti", "fast", "slow", "map"]
    lookup = dict(
        ref="original",
        up="upper",
        low="lower",
        fast="early",
        slow="late",
        map="original",
    )
    rev = dict(
        original="original", early="late", late="early", upper="lower", lower="upper"
    )
    allkeys = keys + ["joinmed"]
    raw = build([k + p for k in allkeys for p in names if k != "joinmed"] + ["joinmed"])
    for key in keys:
        for mode in ["same", "reverse", "fixed", "unbiased"]:
            for name in names:
                loc = "card" if name == "map" else "agency"
                z = raw[(raw.scope == loc)]
                test = z.site.map(
                    lambda k: (
                        lookup[name]
                        if name in lookup
                        else (
                            "upper" if ((k == "CYG") == (name == "swap")) else "lower"
                        )
                    )
                )
                z = z[
                    z.check
                    == (
                        "original"
                        if mode == "fixed"
                        else test.map(rev)
                        if mode == "reverse"
                        else test
                    )
                ]
                for band, a in z.groupby("band"):
                    assert (
                        len(a) == 12 and len(a.drop_duplicates(["site", "case"])) == 12
                    )
                    trial = key + ("ref" if mode == "unbiased" else name)
                    r = (a[trial] / a.base - 1) * 100
                    j = r.idxmax()

                    def omit(q):
                        return max(r[a[q] != v].mean() for v in a[q].unique())

                    rows.append(
                        dict(
                            arm=key,
                            test=name,
                            mode=mode,
                            band=band,
                            original=a.base.mean(),
                            forecast=a[trial].mean(),
                            control=a.joinmed.mean(),
                            worst=r.max(),
                            site=a.site[j],
                            case=a.case[j],
                            losses=(r > 5).sum(),
                            mean=r.mean(),
                            median=r.median(),
                            omit_start=omit("case"),
                            omit_gauge=omit("site"),
                            better=(r < 0).sum(),
                        )
                    )
    x = pd.DataFrame(rows)
    x.to_csv(HERE / (out + "-repeated.csv"), index=False)
    for (key, mode), d in x.groupby(["arm", "mode"]):
        a = d.loc[d.worst.idxmax()]
        b = d[d.band == "whole"]
        print(
            key,
            mode,
            round(a.worst, 3),
            a.test,
            a.band,
            a.site,
            a.case,
            "bad",
            d.losses.sum(),
            "mean range",
            int(b.forecast.min()),
            int(b.forecast.max()),
            "omit",
            round(b.omit_start.max(), 2),
            round(b.omit_gauge.max(), 2),
        )


if __name__ == "__main__":
    check(sys.argv[2:], sys.argv[1])
