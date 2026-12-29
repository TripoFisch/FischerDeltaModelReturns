"""Separate issue, measurement and calendar sensitivities on the locked discharge cases."""

import pandas as pd
import numpy as np
from sherman import HERE


def assemble(label):
    years = (2019, 2021)
    frames = []
    for year in years:
        d = pd.read_csv(HERE / f"{label}-{year}.csv")
        d["year"] = year
        frames.append(d)
    x = pd.concat(frames, ignore_index=True)
    rows = []
    for (band, mode, delay, k), a in x.groupby(["band", "mode", "delay", "method"]):
        if label == "flow-score":
            null = a.base
        else:
            null = a.primary

        def drop(col):
            z = a.value - null
            q = z.groupby(a[col]).agg(["sum", "size"])
            return ((z.sum() - q["sum"]) / (len(a) - q["size"])).max()

        grouped = a.value - null
        delta = a.value / np.maximum(null, 1.0e-8) - 1
        rows.append(
            dict(
                band=band,
                mode=mode,
                delay=delay,
                method=k,
                n=len(a),
                targets=a.n.sum(),
                current=a.value.mean(),
                ref=null.mean(),
                hold=a.hold.mean(),
                avg=a["mean"].mean(),
                meddelta=grouped.median(),
                wins=(grouped < 0).sum(),
                vsheld=(a.value < a.hold).sum(),
                vscarry=(a.value < a["mean"]).sum(),
                excess=(delta > 0.05).sum(),
                peak=delta.max() * 100,
                omitted_year=drop("year"),
                omitted_site=drop("site"),
                march=grouped[a.start == 3].mean(),
                august=grouped[a.start == 8].mean(),
                bias=a.bias.mean(),
                direction=a.direction.mean(),
            )
        )
    s = pd.DataFrame(rows)
    s.to_csv(HERE / (label + "-full.csv"), index=False)
    f = x[(x["mode"] == "nominal") & (x.band == "whole") & (x.delay == 0)].copy()
    f["gain"] = f.base - f.value
    f["difference"] = f.primary - f.value
    b = f.groupby(["year", "start", "method"]).agg(
        n=("site", "size"),
        value=("value", "mean"),
        base=("base", "mean"),
        quarter=("primary", "mean"),
        hold=("hold", "mean"),
        reference=("mean", "mean"),
        wins=("gain", lambda a: (a > 0).sum()),
        vsmain=("difference", lambda a: (a > 0).sum()),
    )
    b.to_csv(HERE / (label + "-by-date.csv"))


def checkbands():
    r = pd.concat(
        [pd.read_csv(HERE / f"flow-range-{y}.csv").assign(year=y) for y in (2019, 2021)]
    )
    for name, keys in [
        ("day", ["delay", "day", "method", "kind"]),
        ("period", ["delay", "method", "kind", "year", "start", "phase"]),
    ]:
        t = r.groupby(keys).agg(
            n=("site", "size"),
            cover=("cover", "mean"),
            width=("width", "mean"),
            score=("score", "mean"),
        )
        t.to_csv(HERE / ("flow-bounds-" + name + ".csv"))


if __name__ == "__main__":
    assemble("flow-score")
    checkbands()
    if (HERE / "river-mode-skill-2021.csv").exists():
        assemble("river-mode-skill")
