"""Forecast a distribution of contact ages and stress whole CTD logger blocks."""

import itertools, sys
from transit import integrate
from lyon_bands import D, collapse, here
from lyon_score import compare
from sorting import test, cols
import numpy as np, pandas as pd


def play(n, method):
    rows = []
    for m, shear, u in [
        ("mars", 0.833 - 0.555, 0.601),
        ("mai", 0.893 - 0.520, 0.627),
        ("octobre", 0.106 - 0.105, 0.096),
    ]:
        from lyon import INFO

        u = INFO[m][2]
        scale = 0.5 if method == "half" else np.hypot(0.5, shear / u)
        rows.extend(integrate(m, n, scale))
    df = pd.DataFrame(rows)
    assert df.err.max() < 1.0e-8
    df["tag"] = (
        str(n)
        + "-"
        + method
        + "-"
        + df[["sigma", "pts"]].astype(str).agg("-".join, axis=1)
    )
    df.to_csv(here / f"age-{n}-{method}.csv", index=False)


def cases(d):
    yield "asread", d
    probes = sorted(d.probe.unique())
    for side in sorted(d.side.unique()):
        yield "side" + str(side), d[d.side == side]
    for n in probes:
        yield "omit" + str(n), d[d.probe != n]
    for s in itertools.product((-1, 1), repeat=len(probes)):
        yield (
            "gain" + "".join("P" if q > 0 else "M" for q in s),
            d.assign(ec=d.ec / (1.0 + 0.05 * d.probe.map(dict(zip(probes, s))))),
        )


def study():
    tables = [
        pd.read_csv(here / f"age-{n}-{k}.csv")
        for n in [12, 24]
        for k in ["half", "combined"]
    ]
    t = pd.concat(tables).pivot(index=cols, columns="tag", values="source")
    test(t, pd.read_csv(here / "lyon-depth.csv"), "age")
    keep = [
        w
        for w in t.columns
        if w.startswith("24-") and (w.endswith("-243") or w.endswith("-0-1"))
    ]
    t = t[keep].copy()
    for a in ("primary", "half", "combined"):
        src = pd.read_csv(here / f"stabilityriver-24-{a}.csv")
        t[a] = src.set_index(cols).source
    for k in ("uniform", "depth"):
        t[k] = (
            pd.read_csv(here / "lyon-control.csv")
            .query("tag==@k")
            .set_index(cols)
            .source
        )
    assert t.notna().all().all()
    y = pd.read_csv(D / "survey.csv")
    rows = []
    for name, y0 in cases(y[y["shift"] == 0]):
        tier = collapse(y0)[1]
        for driver in ["paper", "scripts"]:
            rows.extend(compare(tier, t, driver, name))
    a = pd.DataFrame(rows)
    a.to_csv(here / "age-probes.csv", index=False)
    b = a.groupby(["driver", "op", "day", "method"], as_index=False).agg(
        sections=("section", "size"),
        bins=("n", "sum"),
        rms=("rms", "mean"),
        vertical=("profile", "mean"),
        lateral=("lateral", "mean"),
    )
    b["rank"] = b.groupby(["driver", "op", "day"]).rms.rank()
    b.to_csv(here / "age-robust.csv", index=False)


if __name__ == "__main__":
    if sys.argv[1] == "review":
        study()
    else:
        play(int(sys.argv[1]), sys.argv[2])
