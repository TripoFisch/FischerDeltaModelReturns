"""Compare across and within launches, avoiding any cross-basin sum."""

import pandas as pd
import numpy as np
from pathlib import Path

HERE = Path(__file__).resolve().parent


def write(d, key):
    d.to_csv(HERE / ("slough-" + key + ".csv"), index=False)


def pearson(x, y):
    ok = np.isfinite(x + y)
    if ok.sum() < 3 or x[ok].std() < 1.0e-9 or y[ok].std() < 1.0e-9:
        return np.nan
    return x[ok].corr(y[ok])


def panel(v, cols, sections):
    rows = []
    for subset, mask in [
        ("previous", v.phase == "prior"),
        ("all", v.phase == "scored"),
        ("late", v["first"] >= 48),
    ]:
        for key, b in v.loc[mask].groupby(sections):
            for col in cols:
                z = b[[col, "bias", "case"]].dropna()
                means = z.groupby("case").mean(numeric_only=True)
                cor = []
                for c, m in z.groupby("case"):
                    cor.append(pearson(m[col], m.bias))
                within = z[[col, "bias"]] - z.groupby("case")[[col, "bias"]].transform(
                    "mean"
                )
                omit = []
                for c in z.case.unique():
                    selection = z.case != c
                    omit.append(pearson(within[col][selection], within.bias[selection]))
                clean = np.array(cor)
                usable = np.array(omit)[np.isfinite(omit)]
                rows.append(
                    dict(
                        **dict(zip(sections, key, strict=True)),
                        period=subset,
                        quantity=col,
                        n=len(z),
                        dates=len(means),
                        mean=z[col].mean(),
                        bias=z.bias.mean(),
                        pooled=pearson(z[col], z.bias),
                        between=pearson(means[col], means.bias),
                        within=pearson(within[col], within.bias),
                        negative=(clean < 0).sum(),
                        available=np.isfinite(clean).sum(),
                        low=usable.min() if len(usable) else None,
                        high=usable.max() if len(usable) else None,
                    )
                )
    return pd.DataFrame(rows)


def main():
    v = pd.read_csv(HERE / "slough-flow.csv")
    z = panel(
        v,
        [
            "net",
            "gross",
            "pos",
            "neg",
            "pos_part",
            "neg_part",
            "center_pos",
            "center_neg",
            "delay",
            "sign",
        ],
        ["site", "channel"],
    )
    write(z, "link")
    avg = (
        v.groupby(["case", "phase", "site", "channel"])
        .mean(numeric_only=True)
        .reset_index()
    )
    write(avg, "fingerprint")
    print(
        avg.query("phase=='scored' and site=='SNC'")
        .groupby("channel")[
            [
                "net",
                "gross",
                "pos",
                "neg",
                "center_pos",
                "center_neg",
                "delay",
                "sign",
                "agree",
            ]
        ]
        .mean()
        .round(2)
    )
    print(
        z.query("period=='all' and quantity=='net'")[
            ["site", "channel", "mean", "between", "within", "negative", "low", "high"]
        ]
        .round(3)
        .to_string(index=False)
    )
    p = pd.read_csv(HERE / "slough-sign.csv")
    p.loc[(p.npos < 10) | (p.nneg < 10), ["onpos", "onneg"]] = np.nan
    p["phase_difference"] = p.onpos - p.onneg
    u = panel(
        p,
        ["flow", "abs_flow", "pos", "neg", "phase_difference", "q_tide"],
        ["site", "channel", "side"],
    )
    write(u, "portal")
    for site, ch in [("CYG", 474), ("SNC", 476)]:
        print(
            u[
                (u.site == site)
                & (u.channel == ch)
                & u.quantity.isin(["flow", "phase_difference"])
            ][
                [
                    "site",
                    "side",
                    "period",
                    "quantity",
                    "n",
                    "mean",
                    "bias",
                    "within",
                    "negative",
                ]
            ]
            .round(3)
            .to_string(index=False)
        )


if __name__ == "__main__":
    main()
