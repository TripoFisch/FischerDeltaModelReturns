"""One score per distinct Delft setting. Keep missing minima empty."""

from pathlib import Path
import pandas as pd, numpy as np, hashlib, json

here = Path(__file__).resolve().parent


def allcases():
    r = (
        pd.read_csv(here / "rigter-settings.csv")
        .drop_duplicates("case")
        .set_index("case")
    )
    assert len(r) == 35 and r.Lmin.count() == 32
    rows = []
    for family in ["streams", "momentum", "outer"]:
        for f in sorted(
            here.glob(family + ("-*-scores.csv" if family == "outer" else "-*.csv"))
        ):
            x = pd.read_csv(f).set_index("case")
            assert x.index.is_unique
            table = r.loc[x.index]
            if "fail" in x.columns:
                x = x[x.fail.isna() | (x.fail == 0)]
                table = r.loc[x.index]
            if not len(x):
                continue
            lo = x.dmin
            hi = x.dmax

            def record(tag, lo, hi):
                rows.append(
                    dict(
                        name=f.stem,
                        depth=tag,
                        nmin=lo.count(),
                        nmax=hi.count(),
                        settled=x.stable.sum(),
                        nrmin=np.sqrt(np.mean((lo / table.Lmin) ** 2)),
                        nrmax=np.sqrt(np.mean((hi / table.Lmax) ** 2)),
                        minimum=lo.abs().mean(),
                        maximum=hi.abs().mean(),
                        mean=(lo + hi).abs().mean() / 2,
                        tidal=(hi - lo).abs().mean(),
                        bias=hi.mean(),
                        bias_min=lo.mean(),
                        residual=x.residual.abs().max(),
                        averaged=(lo.abs() + hi.abs()).mean() / 2,
                    )
                )

            record("bulk", lo, hi)
            if family != "outer":
                np.testing.assert_allclose(hi, x.xmax - table.Lmax, atol=0.01)
                for d in ["lower", "upper"]:
                    record(d, x[d + "_min"] - table.Lmin, x[d + "_max"] - table.Lmax)
    pd.DataFrame(rows).to_csv(here / "delft-diagnostics.csv", index=False)


def outside():
    def inputs():
        for tag in ("settling", "world"):
            x = pd.concat(
                [pd.read_csv(f) for f in sorted(here.glob(tag + "-[25]??-*.csv"))]
            )
            x = x[x.extension == 0]
            for (grid, arm), v in x.groupby(["grid", "arm"]):
                yield grid, tag + str(arm), v
        for f in sorted(here.glob("lateral-*.csv")):
            _, grid, key = f.stem.split("-")
            yield int(grid), key, pd.read_csv(f)

    d = list(inputs())
    rows = []
    for grid, law, v in d:
        assert v.case.is_unique
        base = next(t for j, k, t in d if j == grid and k == "identity").set_index(
            "case"
        )
        x = v.set_index("case")
        for group in ("all", "stable", "both", "other"):
            e = x.error.dropna()
            if group == "stable":
                e = e[x.loc[e.index, "stable"] == True]
            if group in ("both", "other"):
                ids = e.index.intersection(base.error.dropna().index)
                if group == "other":
                    ids = ids[
                        (base.loc[ids, "stable"] == True)
                        & (x.loc[ids, "stable"] == True)
                    ]
                e = e[ids]
            equivalent = base.loc[e.index, "error"]
            km = e / 1000
            sites = km.abs().groupby(x.site).mean()
            rows.append(
                dict(
                    grid=grid,
                    law=law,
                    group=group,
                    n=len(km),
                    locations=len(sites),
                    settled=x.stable.sum(),
                    rms=np.sqrt(np.mean(km**2)),
                    absolute=km.abs().mean(),
                    signed=km.mean(),
                    median=km.abs().median(),
                    equal=sites.mean(),
                    control=equivalent.abs().mean() / 1000,
                    wins=(e.abs() < equivalent.abs() - 1.0e-6).sum(),
                    edge=x.loc[e.index, "edge"].sum(),
                    maxres=x.residual.max(),
                )
            )
    pd.DataFrame(rows).to_csv(here / "field-diagnostics.csv", index=False)


if __name__ == "__main__":
    allcases()
    outside()
