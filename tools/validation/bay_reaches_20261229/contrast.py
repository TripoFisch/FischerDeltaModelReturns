"""Absolute vs percentage error by lead on genuine station clocks."""

import numpy as np, pandas as pd, json
from region_review import CASES, BANDS, assembly, TR, HERE


def main():
    rows = []
    # The large, disqualified graph; conservative weekly; moving alternatives.
    arms = ["anchormed", "leastref", "floathalf", "floatmedhalf", "mixest", "echofrac"]
    bands = {**BANDS, **{f"day{i}": (24 * (i - 1), 24 * i) for i in range(1, 15)}}
    for c in CASES:
        h, obs, held, names, models = assembly(c, arms)
        meta = json.loads((TR / (c + "-flags.json")).read_bytes())
        for check, lag, scale in [
            ("standard", 0, 1.0),
            ("early", -1, 1.0),
            ("late", 1, 1.0),
            ("upper", 0, 1.03),
            ("lower", 0, 0.97),
        ]:
            y = np.roll(obs, lag, axis=0) * scale
            if lag:
                y[0 if lag == 1 else -1] = np.nan
            for band, (lo, hi) in bands.items():
                good = (
                    (h > lo)
                    & (h <= hi)
                    & (h - 0.25 * lag > lo)
                    & (h - 0.25 * lag <= hi)
                )
                valid = good[:, None] & np.isfinite(y)
                num = valid.sum(0)
                div = np.maximum(num, 1)
                errs = {
                    k: np.sqrt(np.where(valid, (v - y) ** 2, 0.0).sum(0) / div)
                    for k, v in models.items()
                }
                magnitude = np.sqrt(np.where(valid, y * y, 0.0).sum(0) / div)
                for j in np.flatnonzero(num >= 24):
                    name = names[j]
                    flag = meta[
                        {
                            "OH4": "Old R at Highway 4",
                            "VCU": "Victoria Canal near Byron",
                        }.get(name, name)
                    ]
                    rows.append(
                        dict(
                            case=c,
                            check=check,
                            site=name,
                            agency=flag["site"],
                            channel=flag["channel"],
                            held=2 <= j < 10,
                            n=num[j],
                            band=band,
                            stress=0.03 * magnitude[j],
                            **{k: v[j] for k, v in errs.items()},
                        )
                    )
    x = pd.DataFrame(rows)
    x.to_csv(HERE / "network-errors.csv", index=False)
    tally = []
    for region in ["all", "held", "given"]:
        for group in ["all", *CASES]:
            a = x[(x.held == (region == "held")) if region != "all" else x.held.notna()]
            if group != "all":
                a = a[a.case == group]
            for (check, b), q in a.groupby(["check", "band"]):
                for k in arms:
                    e = q[k] - q.prior
                    v = e > 0.05 * q.prior
                    j = e.idxmax()
                    tally.append(
                        dict(
                            region=region,
                            launch=group,
                            stress=check,
                            band=b,
                            arm=k,
                            pairs=len(q),
                            n=q.n.sum(),
                            before=q.prior.mean(),
                            after=q[k].mean(),
                            wins=(e < 0).sum(),
                            fail=v.sum(),
                            above=(v & (e > q.stress)).sum(),
                            peak=e.max(),
                            risk=q.loc[j, "site"],
                            date=q.loc[j, "case"],
                        )
                    )
    pd.DataFrame(tally).to_csv(HERE / "network-summary.csv", index=False)
    base = x[(x.check == "standard") & x.band.isin(BANDS)]
    for k in arms:
        v = base[k] - base.prior
        alarm = v > 0.05 * base.prior
        print(
            k,
            len(base),
            alarm.sum(),
            (alarm & (v > base.stress)).sum(),
            v.max(),
            base.loc[v.idxmax(), ["site", "case", "band"]].tolist(),
        )
    print(
        x[
            (x.site.str.startswith("Doughty Cut"))
            & (x.band == "d1-2")
            & (x.case == "aug19")
        ]
        .round(2)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
