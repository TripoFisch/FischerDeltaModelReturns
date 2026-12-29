"""Station and time uncertainty after fixing the predictions. No wrapping."""

from region_review import CASES, assembly, SHORT, EMM, BANDS, csv_rows, HERE
import json
import numpy as np
import pandas as pd
from sherman import save


def evaluate():
    methods = ["inverse", "penhalf", "levelmean", "mudjoint"]
    allscores = []
    for c in CASES:
        t, b, h, names, series = assembly(c, methods)
        for name, factor, shift in [
            ("as_read", 1, 0),
            ("down", 0.97, 0),
            ("up", 1.03, 0),
            ("early", 1, -1),
            ("late", 1, 1),
        ]:
            x = factor * np.roll(b, shift, axis=0)
            if shift > 0:
                x[0] = np.nan
            if shift < 0:
                x[-1] = np.nan
            for band, (lo, hi) in BANDS.items():
                for j, k in enumerate(names):
                    ok = np.isfinite(x[:, j]) & (t > lo) & (t <= hi)
                    if shift:
                        ok &= (t - 0.25 * shift > lo) & (t - 0.25 * shift <= hi)
                    if ok.sum() < 24:
                        continue
                    y = x[ok, j]
                    errs = {
                        a: np.mean((v[ok, j] - y) ** 2) ** 0.5
                        for a, v in series.items()
                    }
                    allscores.append(
                        dict(
                            case=c,
                            band=band,
                            site=k,
                            verification=name,
                            n=int(ok.sum()),
                            **errs,
                        )
                    )
    p = pd.DataFrame(allscores)
    summary = []
    bydelete = []
    for name, z in p.groupby("verification"):
        for a in methods:
            whole = z[z.band == "whole"]
            for where in ["case", "site"]:
                for code in sorted(whole[where].unique()):
                    b = whole[whole[where] != code]
                    bydelete.append(
                        dict(
                            family=where,
                            exclude=code,
                            verify=name,
                            arm=a,
                            n=len(b),
                            wins=(b[a] < b.prior).sum(),
                            rmse_delta=(b[a] - b.prior).mean(),
                            mean_pct=100 * (b[a] / b.prior - 1).mean(),
                        )
                    )
            for key, t in z.groupby("band"):
                ratio = 100 * (t[a] / t.prior - 1)
                summary.append(
                    dict(
                        verify=name,
                        arm=a,
                        band=key,
                        n=len(t),
                        wins=int(sum(ratio < 0)),
                        rmse_delta=(t[a] - t.prior).mean(),
                        mean_pct=ratio.mean(),
                        median_pct=ratio.median(),
                        veto=int(sum(ratio > 5)),
                        worst_pct=ratio.max(),
                        location=t.site[ratio.idxmax()],
                    )
                )
    q = pd.DataFrame(summary)
    leave = pd.DataFrame(bydelete)
    q.to_csv(HERE / "cloud-checks.csv", index=False)
    leave.to_csv(HERE / "cloud-omit.csv", index=False)
    print(
        q.query("band=='whole'")
        .groupby("arm")
        .agg({"mean_pct": ["min", "max"], "wins": "min", "veto": "max"})
    )
    print("deletion extremes", leave.groupby("arm").mean_pct.agg(["min", "max"]))
    print("worst counts", q.groupby(["arm", "verify"]).veto.sum().unstack())


def margins():
    rows = []
    for f, methods in [
        ("transpose", ["prior", "inverse"]),
        ("strength", ["penhalf"]),
        ("removetide", ["levelmean"]),
        ("westmud", ["mudjoint"]),
    ]:
        z = json.loads((HERE / (f + "-qual.json")).read_bytes())
        for c, record in z["pairs"].items():
            for band in ["whole", "five", "week2"]:
                for k, r in record[band].items():
                    if k == EMM:
                        continue
                    strict = SHORT[k] not in ("Port Chicago", "Prisoners Point")
                    for a in methods:
                        orig = r["qual"]["rmse"]
                        y = r[a]["rmse"]
                        rows.append(
                            dict(
                                case=c,
                                site=SHORT[k],
                                band=band,
                                core=strict,
                                arm=a,
                                model=y,
                                QUAL=orig,
                                difference=y - orig,
                                margin_pct=100 * (y / orig - 1),
                                stable=r[a]["stable"],
                            )
                        )
    p = pd.DataFrame(rows)
    p.to_csv(HERE / "cloud-pairs.csv", index=False)
    for name, m in p.query("core and band=='whole'").groupby("arm"):
        print(
            name,
            len(m),
            round(m.model.mean(), 4),
            round(m.QUAL.mean(), 4),
            [
                round(x, 3)
                for x in [
                    m.loc[m.difference < 0, "difference"].median(),
                    m.loc[m.difference > 0, "difference"].median(),
                    m.difference.min(),
                    m.difference.max(),
                ]
            ],
        )


if __name__ == "__main__":
    evaluate()
    margins()
