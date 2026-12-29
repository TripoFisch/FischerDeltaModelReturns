"""Paired sensitivity on identical measurement dates, conflicts and clock cost."""

from branch_metrics import (
    HERE,
    pd,
    prep,
    read,
)


def trial():
    prep(
        "input-shifts",
        ["centralshift", "strongshift", "analyticshift", "marshrob", "alltimes"],
    )
    s = pd.read_csv(HERE / "marshrob-ec.csv")
    vals = []
    for a in ["central", "analytic", "strong"]:
        z = pd.read_csv(HERE / f"{a}shift-ec.csv")
        for key in ("site", "case", "prior", "n", "band", "excluded"):
            assert z[key].equals(s[key])
        for k in ("up", "low", "fast", "slow", "map", "swap", "anti"):
            q = z[a + k]
            b = s["robust" + k]
            for band, g in z[z.n >= 24].groupby("band"):
                for scope, ix in [
                    ("all", g.index),
                    ("excluded", g[g.excluded.astype(bool)].index),
                ]:
                    est = q.loc[ix]
                    null = b.loc[ix]
                    bias = (
                        z.loc[ix, a + k + "_bias"] ** 2
                        - s.loc[ix, "robust" + k + "_bias"] ** 2
                    )
                    vals.append(
                        dict(
                            scope=scope,
                            band=band,
                            method=a,
                            label=k,
                            n=len(ix),
                            rmse=est.mean(),
                            base=null.mean(),
                            wins=int((est < null).sum()),
                            worse5=int((est > 1.05 * null).sum()),
                            largest=(100 * (est / null - 1)).max(),
                            bias2=bias.mean(),
                            osc2=(est**2 - null**2 - bias).mean(),
                        )
                    )
    pd.DataFrame(vals).to_csv(HERE / "shift-pairs.csv", index=False)
    rows = []
    for pg in sorted(HERE.glob("*-restart*-trial.json")):
        a = read(pg.stem)
        v = a["warm_budget"]
        c, k, _ = pg.stem.split("-")
        er = abs(v["unaccounted"]) / v["mass_start"]
        assert er < 1.0e-6 and a["residual"] < 1.0e-6 and a["minimum"] >= 0
        rows.append(
            dict(
                case=c,
                method=k,
                warm=a["earlier"]["steps"],
                forecast=a["steps"]["steps"],
                warm_error=er,
                error=a["residual"],
                change=a["warm_change"],
                previous=a["earlier_gap"],
            )
        )
    assert len(rows) == 54
    pd.DataFrame(rows).to_csv(HERE / "restart-audit.csv", index=False)


if __name__ == "__main__":
    trial()
