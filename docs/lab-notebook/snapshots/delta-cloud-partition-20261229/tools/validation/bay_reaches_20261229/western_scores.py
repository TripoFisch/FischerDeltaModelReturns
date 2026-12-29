"""Report the matched western controls by instrument and lead without combining locations."""

import pandas as pd, numpy as np, json, sys
from sherman import HERE


def review(label, verification):
    s = pd.read_csv(HERE / (label + "-slough.csv"))
    v = pd.read_csv(HERE / (verification + "-verification.csv"))
    review = json.loads((HERE / (label + "-review.json")).read_text())
    rows = []
    for (loc, rate, method, band), p in s.query("n>=24").groupby(
        ["loc", "rate", "method", "band"]
    ):
        a = p.pivot(index=["case", "site"], columns="arm", values="rmse")
        for arm in review["arms"]:
            b = a[[arm, "cloudzero", "hold"]].dropna(subset=[arm, "cloudzero"])
            if len(b) == 0:
                continue
            r = 100 * (b[arm] / b.cloudzero - 1)
            gate = v[v.method == arm]
            stat = review["arms"][arm]
            rows.append(
                dict(
                    arm=arm,
                    loc=loc,
                    rate=rate,
                    method=method,
                    band=band,
                    n=len(b),
                    original=b.cloudzero.mean(),
                    mean=b[arm].mean(),
                    held=b.hold.mean(),
                    avg=r.mean(),
                    median=r.median(),
                    largest=r.max(),
                    better=(r < 0).sum(),
                    hold=int((b[arm] < b.hold).sum()),
                    nheld=b.hold.notna().sum(),
                    original_hold=int((b.cloudzero < b.hold).sum()),
                    original_max=gate[gate.check == "original"].largest.max(),
                    worst=gate.largest.max(),
                    vetoes=gate.veto.sum(),
                    d14=stat.get("d14", {})
                    .get("hold", {})
                    .get("all", {})
                    .get("after", None),
                )
            )
    data = pd.DataFrame(rows)
    data.to_csv(HERE / (label + "-western.csv"), index=False)
    q = data.query("loc=='agency' and rate=='E' and method=='ec'")
    print(
        q.query("band=='whole'")[
            [
                "arm",
                "mean",
                "avg",
                "median",
                "better",
                "hold",
                "original_max",
                "worst",
                "vetoes",
                "d14",
            ]
        ]
        .round(3)
        .to_string(index=False)
    )
    for k in ["week2", "day14"]:
        a = q[q.band == k]
        print(k, list(zip(a.avg.round(2), a["median"].round(2), a.hold)))
    print(
        data.query("band in ['week2','whole','day14']")
        .groupby("arm")
        .agg(dict(avg="max", median="max", largest="max"))
        .round(2)
        .to_string()
    )


if __name__ == "__main__":
    review(*sys.argv[1:])
