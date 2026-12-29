"""Independent support for measured bank and depth contrasts."""

from lyon_bands import D, here, collapse, DIST, INFO
import numpy as np, pandas as pd
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import lyon, lyon_bands


def contrasts(d, name):
    _, two, cell = collapse(d)
    for (m, j), ss in cell.groupby(["month", "section"]):
        a = two[(two.month == m) & (two.section == j)]
        w, h, u, q1, q2, c1, c2, *_ = INFO[m]
        for full in [False, True]:
            v = ss[ss.tiers == 3] if full else ss
            both = (
                a.pivot(index="bin", columns="tier", values="ec")
                .reindex(columns=[0, 2])
                .dropna()
            )
            wv = v[v.q < 0.25].ec
            ev = v[v.q > 0.75].ec
            x, y = wv.mean(), ev.mean()
            z, r = both[0].mean(), both[2].mean()

            # Allow opposite persistent errors on the two sides. Divide
            # by 1+error for true concentration given the reported value.
            def span(a, b):
                return a / 1.05 - b / 0.95, a / 0.95 - b / 1.05

            lo, hi = span(x, y)
            bot, top = span(r, z)
            yield dict(
                month=m,
                section=j,
                metres=DIST[j],
                support=name,
                all3=full,
                n=len(v),
                across=x - y,
                west=len(wv),
                east=len(ev),
                lo=lo,
                hi=hi,
                vertical=r - z,
                pairs=len(both),
                bottom_min=bot,
                bottom_max=top,
                mean=v.ec.mean(),
                mean0=c1 + (c2 - c1) * q2 / (q1 + q2),
            )


def alternate():
    # The reference has one more position than cumulative-flow samples.
    # Try a missing final record instead of a missing start. Keep raw bytes.
    # Bypass the zero prepend in the reference code using an equivalent
    # transformation after the extra record has been inserted by that code.
    def replace(a):
        return np.r_[a[1:], a[-1]]

    calls = []

    class Adj:
        def __getitem__(self, idx):
            out = np.r_[idx]
            if (
                len(idx) == 2
                and np.isscalar(idx[0])
                and idx[0] == 0
                and len(idx[1]) > 10
            ):
                calls.append(len(out))
                return replace(out)
            return out

    class Proxy:
        r_ = Adj()

        def __getattr__(self, name):
            return getattr(np, name)

    with TemporaryDirectory(dir=D) as temp:
        with (
            patch.object(lyon, "here", Path(temp)),
            patch.object(lyon_bands, "D", Path(temp)),
            patch.object(lyon, "np", Proxy()),
        ):
            (Path(temp) / "junction-source.json").write_bytes(
                (here / "junction-source.json").read_bytes()
            )
            alt = lyon_bands.observed()
    assert len(calls) == 1
    return alt.query("month=='mars' and section==5 and shift==0")


def review():
    d = pd.read_csv(D / "survey.csv").query("shift==0")
    main = dict(all=d, west=d[d.side == -1], east=d[d.side == 1], last=alternate())
    for n in [81, 82, 84, 91]:
        main["omit" + str(n)] = d[d.probe != n]
    rows = [r for name, w in main.items() for r in contrasts(w, name)]
    a = pd.DataFrame(rows)
    a.to_csv(here / "lyon-check.csv", index=False)
    g = pd.read_csv(here / "lyon-crossings.csv").drop_duplicates(["month", "section"])
    g["sumq"] = g.month.map({m: q[3] + q[4] for m, q in INFO.items()})
    g["miss"] = 100 * (g.discharge / g.sumq - 1)
    g[
        ["month", "section", "discharge", "sumq", "miss", "span", "range_q", "dQ"]
    ].to_csv(here / "lyon-water.csv", index=False)
    # Separate contrasts measured by one probe on successive legs.
    x = d.groupby(
        ["month", "section", "leg", "side", "probe", "bin", "tier"], as_index=False
    ).ec.mean()
    sides = (
        x.groupby(["month", "section", "side", "probe", "bin", "tier"])
        .ec.mean()
        .unstack("side")
        .dropna()
    )
    sides["difference"] = sides[1] - sides[-1]
    sides.to_csv(here / "lyon-outback.csv")
    print(g.groupby("month").miss.agg(["min", "max"]).round(2))
    z = a[(a.metres == 3000) & (~a.all3)]
    print(
        z.groupby("month")
        .agg(
            {
                "across": ["count", "min", "max"],
                "lo": "min",
                "vertical": ["min", "max"],
                "bottom_min": "min",
            }
        )
        .round(2)
    )


if __name__ == "__main__":
    review()
