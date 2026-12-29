"""Marginal effects on common support. Keep the additional replay separate."""

import numpy as np, pandas as pd
from sherman import HERE

keys = "onlymud onlycyg onlysnc widesnc widecyg".split()


def original():
    idx = ["case", "band", "site"]

    def read(name):
        x = pd.read_csv(HERE / (name + "-ec.csv")).set_index(idx).sort_index()
        return x[x.n >= 24]

    v = read("leaststress")
    t = read("transpose")
    a = read("ablate")
    for z in [t, a]:
        pd.testing.assert_frame_equal(
            z[["prior", "n", "excluded", "hold"]], v[["prior", "n", "excluded", "hold"]]
        )
    h = v[["prior", "n", "excluded", "hold", "leastref"]].rename(
        columns={"prior": "base", "n": "count"}
    )
    h["inverse"] = t["inverse"]
    h[keys] = a[keys]
    h["scope"] = "original"
    return h.reset_index()


def extra():
    idx = ["case", "band", "site", "loc", "n"]
    r = pd.read_csv(HERE / "ablate-slough.csv")
    v = pd.read_csv(HERE / "leaststress-slough.csv")
    sel = lambda f: f[(f.rate == "E") & (f.method == "ec") & (f.n >= 24)]
    m = sel(r).pivot(index=idx, columns="arm", values="rmse")
    t = sel(v).pivot(index=idx, columns="arm", values="rmse")
    np.testing.assert_allclose(m.cloudzero, t.cloudzero)
    m["leastref"] = t["leastref"]
    z = m.reset_index().rename(
        columns={"loc": "scope", "n": "count", "cloudzero": "base"}
    )
    z["band"] = z.band.replace({"day14": "d14"})
    z["excluded"] = False
    return z[z.band != "week1"]


def main():
    old = original()
    ext = extra()
    new = pd.read_csv(HERE / "september-stress.csv")
    red = new[
        (new["check"] == "original") & new.scope.isin(["original", "agency", "card"])
    ]
    cols = [
        "case",
        "band",
        "scope",
        "site",
        "count",
        "excluded",
        "base",
        "hold",
        "inverse",
        "leastref",
    ] + keys
    merged = pd.concat([v[cols] for v in [old, ext, red]], ignore_index=True)
    assert not merged.duplicated(["case", "scope", "site", "band"]).any()
    assert merged.drop(columns=["hold"]).notna().all().all()
    merged["calendar"] = np.where(merged.case == "sep18", "separate", "earlier")
    groups = [
        ("whole", merged),
        ("withheld", merged[merged.excluded]),
        ("prior sites", merged[(~merged.excluded) & (merged.scope == "original")]),
    ]
    rows = []
    for group, frame in groups:
        for (cal, op, b), v in frame.groupby(["calendar", "scope", "band"]):
            for p, k in [
                ("inverse", "leastref"),
                ("base", "leastref"),
                ("base", "onlymud"),
                ("onlymud", "leastref"),
                ("widecyg", "leastref"),
                ("widesnc", "leastref"),
                ("base", "onlysnc"),
                ("base", "onlycyg"),
            ]:
                d = v[k] - v[p]
                r = 100 * d / v[p]
                i = d.abs().idxmax()
                rows.append(
                    dict(
                        group=group,
                        calendar=cal,
                        scope=op,
                        band=b,
                        control=p,
                        candidate=k,
                        n=len(d),
                        before=v[p].mean(),
                        after=v[k].mean(),
                        mean=d.mean(),
                        pct=r.mean(),
                        improved=(d < -1.0e-7).sum(),
                        worse=(d > 1.0e-7).sum(),
                        worst_pct=r.max(),
                        largest=d[i],
                        site=v.site[i],
                        case=v.case[i],
                        paired=v.hold.notna().sum(),
                        wins=(v[k] < v.hold).sum(),
                        reference=(v[p] < v.hold).sum(),
                    )
                )
    merged.to_csv(HERE / "marginal-stations.csv", index=False)
    a = pd.DataFrame(rows)
    a.to_csv(HERE / "marginal-contrast.csv", index=False)
    print(
        a.query("band=='whole' and control=='inverse' and scope!='card'")
        .round(4)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
