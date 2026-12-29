"""Single physical setting weighting, with explicit reduced and repeated-report sensitivities."""

from rigter import HERE, np, pd
from scipy.stats import spearmanr


def main():
    rows = []
    signals = []
    f = pd.read_csv(HERE / "rigter-settings.csv")
    for dx in (500, 250, 125):
        p = pd.read_csv(HERE / f"rigter-depth{dx}.csv")
        amp = p.amp - p.theory
        print(
            "hydro",
            dx,
            p.periods.max(),
            p.limit_hit.sum(),
            p.mis.max(),
            p.drift.max(),
            p.q_mean_error.max(),
            amp.abs().mean(),
            amp.abs().max(),
        )
        systems = {}
        for opt in ["salt", "brackish", "lower", "upper"] if dx == 250 else ["salt"]:
            for variant, a in pd.read_csv(HERE / f"rigter-{opt}{dx}.csv").groupby(
                "law"
            ):
                systems[opt + str(variant)] = a
        if dx != 125:
            for arm in [0, 1, 2, 4, 8, 9]:
                path = (
                    f"cross-{dx}-8-{arm}-1.csv" if arm else f"momentum-{dx}-8-6-1.csv"
                )
                systems["column" + str(arm)] = pd.read_csv(HERE / path)
        for name, data in systems.items():
            assert len(data) == 35 and data.case.is_unique and data.case.notna().all()
            a = f.merge(data, on="case", validate="many_to_one")
            assert len(a) == 40
            for series, v in a.groupby("series"):
                for col, other in [("Lmax", "xmax"), ("Lmin", "xmin")]:
                    v2 = v.dropna(subset=[col, other])
                    x, y = v2[col].values, v2[other].values
                    z = np.sign(np.diff(x)) * np.sign(np.diff(y))
                    signals.append(
                        dict(
                            dx=dx,
                            name=name,
                            series=series,
                            limit=col,
                            steps=len(z),
                            matches=(z > 0).sum(),
                            flat=(z == 0).sum(),
                            rho=spearmanr(x, y).statistic if np.ptp(y) > 0 else np.nan,
                            mae=abs(x - y).mean(),
                        )
                    )
            for weighting, sub in (
                ("unique", a.drop_duplicates("case")),
                ("printed", a),
            ):
                for mask, section in (("all", sub), ("reduced", sub[sub.Q < 2845])):
                    m = section
                    y = m[["Lmin", "Lmax"]].to_numpy().ravel()
                    pred = m[["xmin", "xmax"]].to_numpy().ravel()
                    ok = np.isfinite(y + pred)
                    delta = (pred[ok] - y[ok]) / y[ok]
                    rows.append(
                        dict(
                            dx=dx,
                            name=name,
                            weight=weighting,
                            panel=mask,
                            n=len(m),
                            settled=int(m.stable.sum()),
                            pairs=len(delta),
                            r2=float(np.corrcoef(y[ok], pred[ok])[0, 1] ** 2),
                            rrms=np.sqrt(np.mean(delta**2)),
                            rsd=delta.std(ddof=1),
                            maxerr=m.dmax.abs().mean(),
                            minerr=m.dmin.abs().mean(),
                            swing=m.swing.abs().mean(),
                            center=m.center.abs().mean(),
                            pooled=np.sqrt(np.mean((pred[ok] - y[ok]) ** 2)),
                            residual=m.residual.max(),
                            minimum=m.lowest.min(),
                            maximum=m.highest.max(),
                            drift=m.step_delta.max(),
                            periods=m.cycles.max(),
                        )
                    )
    q = pd.DataFrame(rows)
    q.to_csv(HERE / "flat-comparisons.csv", index=False)
    b = pd.DataFrame(signals)
    b.to_csv(HERE / "flat-order.csv", index=False)
    print(
        q.query(
            "dx==250 and weight=='unique' and panel=='all' and (name.str.startswith('salt') or name.str.startswith('column'))"
        )[
            [
                "name",
                "settled",
                "pairs",
                "rrms",
                "r2",
                "maxerr",
                "minerr",
                "swing",
                "residual",
                "drift",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )
    print(
        q.query("name=='column0' and dx==250")[
            ["weight", "panel", "rrms", "r2", "rsd", "pairs"]
        ].round(3)
    )


if __name__ == "__main__":
    main()
