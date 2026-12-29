"""Equal station-start weight for errors. Count hours and events separately."""

import numpy as np
import pandas as pd

from mouth_seal import HERE, YEARS


def pool(kind):
    z = pd.concat(
        [
            pd.read_csv(HERE / f"mouth-{kind}-{year}.csv", dtype={"site": str})
            for year in YEARS
        ],
        ignore_index=True,
    )
    z["collection"] = np.where(z.year.isin([2016, 2020]), "transfer", "repeat")
    return z


def score(d, cols):
    x = d.copy()
    x["difference"] = x.value - x.ref
    x["change"] = 100 * x.difference / np.maximum(1e-8, x.ref)
    x["veto"] = x.change > 5
    x["wins"] = x.difference < 0
    x["better"] = x.value < x.hold
    return x.groupby(cols, as_index=False).agg(
        n=("value", "size"),
        value=("value", "mean"),
        reference=("ref", "mean"),
        hold=("hold", "mean"),
        better=("better", "sum"),
        wins=("wins", "sum"),
        median=("difference", "median"),
        loss=("veto", "sum"),
        peak=("change", "max"),
        wrong=("wrong", "mean"),
        bias=("bias", "mean"),
        slow=("slow", "mean"),
        swing=("swing", "mean"),
    )


def save(d, fn):
    d.to_csv(HERE / f"mouth-{fn}.csv", index=False, float_format="%.8g")


def main():
    z = pool("skill")
    save(score(z, ["collection", "band", "mode", "delay", "method"]), "comparison")
    x = z.query("band=='whole' and mode=='nominal' and delay==0")
    save(score(x, ["year", "label", "method"]), "calendar")
    save(score(x, ["collection", "site", "method"]), "site")
    keys = ["year", "site", "label"]
    hydro = x.query('method=="solver"')[keys]
    save(score(x.merge(hydro, on=keys, validate="m:1"), ["method"]), "hydraulic")
    e = pool("events")
    cols = ["collection", "delay", "rule", "method"]
    for label, t in [("events", e), ("river", e.merge(hydro, on=keys, validate="m:1"))]:
        g = t.groupby(cols, as_index=False)
        a = g[
            [
                "targets",
                "wrong",
                "missed_hours",
                "false_hours",
                "actual",
                "matched",
                "missed",
                "false",
                "minutes",
                "lag",
            ]
        ].sum()
        a["direction_error"] = a.wrong / a.targets
        a["mean_minutes"] = a.minutes / a.matched
        a["signed_lag"] = a.lag / a.matched
        save(a, "rollup-" + label)
    s = pool("support")
    save(
        s.groupby(["collection", "delay", "reason"]).size().reset_index(name="count"),
        "coverage",
    )


if __name__ == "__main__":
    main()
