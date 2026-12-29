"""Field contact width and vertical structure, independent of the model fits."""

from lyon import (
    D,
    DIST,
    INFO,
    frames,
    here,
    np,
    pd,
)


def observed():
    rows = []
    for m, s, j, t, q, h, side, data in frames():
        x = s["metres"]
        a = s["section"]
        for shift in [-5, 0, 5]:
            for n, v in data.items():
                if m == "mai" and n == 91:
                    continue
                p = v.iloc[t + shift]
                ec, depth, T = [
                    p[k].to_numpy(dtype=float) for k in ["ec", "depth", "temperature"]
                ]
                water = (depth > 0.25) & (depth < h + 0.25) & (h > 1.0)
                # Diagnose a conservative envelope rather than clipping to
                # concentration end points or changing miscalibrated readings.
                clean = (ec > 250) & (ec < 1300) & np.isfinite(T) & (T > 0) & (T < 30)
                good = water & clean & np.isfinite(q) & (q >= 0) & (q <= 1.0)
                if good.sum() == 0:
                    continue
                rows.append(
                    pd.DataFrame(
                        dict(
                            month=m,
                            section=a,
                            x=x,
                            span=x / INFO[m][0],
                            leg=j,
                            probe=n,
                            side=side,
                            shift=shift,
                            q=q[good],
                            time=t[good],
                            depth=depth[good],
                            rel=depth[good] / h[good],
                            ec=ec[good],
                            temp=T[good],
                        )
                    )
                )
    df = pd.concat(rows, ignore_index=True)
    df["tier"] = np.minimum((df.rel * 3).astype(int), 2)
    df["bin"] = np.minimum((df.q * 20).astype(int), 19)
    file = D / "survey.csv"
    df.to_csv(file, index=False)
    return df


def collapse(d):
    # Same 5% discharge bins at each section. Give each depth band and leg
    # equal weight, so a slow surface crossing does not swamp the bottom.
    by = ["month", "section", "x", "span", "shift", "bin"]
    first = d.groupby(by + ["tier", "leg", "side"], as_index=False).agg(
        ec=("ec", "mean"), temp=("temp", "mean"), n=("ec", "size")
    )
    two = first.groupby(by + ["tier"], as_index=False).agg(
        ec=("ec", "mean"),
        temp=("temp", "mean"),
        legs=("leg", "nunique"),
        n=("n", "sum"),
    )
    cell = two.groupby(by, as_index=False).agg(
        ec=("ec", "mean"),
        temp=("temp", "mean"),
        tiers=("tier", "nunique"),
        n=("n", "sum"),
        low=("ec", "min"),
        high=("ec", "max"),
    )
    cell["q"] = (cell.bin + 0.5) / 20.0
    return first, two, cell


def describe(d):
    legs, depth, a = collapse(d)
    legs.to_csv(here / "lyon-legs.csv", index=False)
    depth.to_csv(here / "lyon-depth.csv", index=False)
    a.to_csv(here / "lyon-measured.csv", index=False)
    rows = []
    for (m, k, lag), part in a.groupby(["month", "section", "shift"]):

        def sel(q):
            return q[(q.month == m) & (q.section == k) & (q["shift"] == lag)]

        dep = (
            sel(depth)
            .pivot(index="bin", columns="tier", values="ec")
            .reindex(columns=[0, 1, 2])
        )
        both = (dep[2] - dep[0]).dropna()
        side = (
            sel(legs)
            .groupby(["bin", "tier", "side"])
            .ec.mean()
            .unstack("side")
            .reindex(columns=[-1, 1])
        )
        diff = (side[1] - side[-1]).dropna()
        west = part[part.q < 0.25]
        east = part[part.q > 0.75]
        w, h, u, q1, q2, c1, c2, z1, z2, rho = INFO[m]
        fraction = q2 / (q1 + q2)
        speed = (9.81 * h * abs(rho)) ** 0.5
        widthtime = w / speed
        s = part.ec
        rows.append(
            dict(
                month=m,
                section=k,
                metres=DIST[k],
                widths=DIST[k] / w,
                lag=lag,
                bins=len(part),
                full=(part.tiers == 3).sum(),
                pairs=int(part.n.sum()),
                total=s.mean(),
                mix=c1 + (c2 - c1) * fraction,
                spread=s.max() - s.min(),
                robust=s.quantile(0.9) - s.quantile(0.1),
                across=west.ec.mean() - east.ec.mean(),
                fraction=(west.ec.mean() - east.ec.mean()) / (c2 - c1),
                acrossK=west.temp.mean() - east.temp.mean(),
                centre=s.std(ddof=0),
                flat=both.size,
                vertical=both.mean(),
                vertical_abs=both.abs().mean(),
                different=diff.size,
                out_back=diff.abs().median(),
                gravity=speed,
                crossing=widthtime,
                advective=DIST[k] / u,
                turns=DIST[k] / u / widthtime,
                sign=np.sign(rho),
            )
        )
    s = pd.DataFrame(rows).sort_values(["month", "lag", "metres"])
    s.to_csv(here / "lyon-spread.csv", index=False)
    print(
        s.query("lag==0")[
            [
                "month",
                "metres",
                "bins",
                "full",
                "pairs",
                "total",
                "mix",
                "across",
                "fraction",
                "vertical",
                "vertical_abs",
                "out_back",
                "turns",
            ]
        ]
        .round(2)
        .to_string(index=False)
    )
    print(
        d.query("shift==0").groupby(["month", "probe"]).ec.agg(["size", "min", "max"])
    )


if __name__ == "__main__":
    describe(observed())
