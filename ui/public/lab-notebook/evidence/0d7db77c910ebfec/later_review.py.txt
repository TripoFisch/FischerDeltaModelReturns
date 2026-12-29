"""Equal-estuary and matched-duration audit of the frozen prismatic trials."""

from pathlib import Path
import pandas as pd, numpy as np

here = Path(__file__).resolve().parent


def audit(g):
    def load(k):
        return pd.read_csv(here / f"lateral-{g}-{k}.csv").set_index("case")

    ref = load("identity")
    both = []
    for law in ("srange", "trange", "energetic", "mixed"):
        d = pd.concat(
            [pd.read_csv(f) for f in sorted(here.glob(f"later-{g}-{law}-*.csv"))]
        ).set_index("case")
        assert d.index.is_unique and set(d.index) == set(ref.index)
        both.append((law, d))
    base_late = pd.concat(
        [pd.read_csv(f) for f in sorted(here.glob(f"settling-{g}-6-*.csv"))]
    ).set_index("case")
    initial = ref
    assert base_late.index.is_unique
    common = set.intersection(*(set(x.dropna(subset=["error"]).index) for _, x in both))
    for k, x in both + [
        ("steady", load("steady")),
        ("t160", load("trange")),
        ("s160", load("srange")),
    ]:
        ref = base_late if k in ("srange", "trange") else initial
        for group in ("all", "common", "settled", "tsettled", "away"):
            ids = x.error.dropna().index.intersection(ref.error.dropna().index)
            if group == "common":
                ids = ids[ids.isin(common)]
            if group == "settled":
                ids = ids[(x.stable.loc[ids] == True) & (ref.stable.loc[ids] == True)]
            if group == "tsettled":
                t = both[1][1]
                ids = ids[
                    (x.stable.loc[ids] == True)
                    & (t.stable.loc[ids] == True)
                    & (ref.stable.loc[ids] == True)
                ]
            if group == "away":
                ids = ids[(x.edge.loc[ids] == False) & (ref.edge.loc[ids] == False)]
            d = x.loc[ids]
            y = ref.loc[ids]
            assert np.all(abs(d.expected - y.expected) < 1.0e-6)
            a, b = d.error.abs() / 1000, y.error.abs() / 1000
            prior = load(k) if k in ("srange", "trange") else x
            change = (d.predicted - prior.predicted.loc[ids]).abs() / 1000
            e = (a - b).groupby(d.site).mean()
            yield dict(
                grid=g,
                model=k,
                group=group,
                n=len(d),
                systems=len(e),
                settled=d.stable.sum(),
                mean=a.mean(),
                control=b.mean(),
                rms=np.sqrt((a * a).mean()),
                bias=d.error.mean() / 1000,
                wins=(a < b).sum(),
                sites=a.groupby(d.site).mean().mean(),
                sitecontrol=b.groupby(d.site).mean().mean(),
                worstdelete=((e.sum() - e) / (len(e) - 1)).max(),
                edge=d.edge.sum(),
                error=d.residual.max(),
                longest=d.cycles.max(),
                shift=change.mean(),
                maximum=change.max(),
            )


if __name__ == "__main__":
    a = pd.DataFrame(row for g in (250, 500) for row in audit(g))
    a.to_csv(here / "later-matched.csv", index=False)
    print(
        a.query('model in ["srange","trange"] and group in ["all","settled","common"]')[
            [
                "grid",
                "model",
                "group",
                "n",
                "settled",
                "mean",
                "control",
                "wins",
                "sites",
                "worstdelete",
                "edge",
                "shift",
                "maximum",
            ]
        ]
        .round(2)
        .to_string(index=False)
    )
