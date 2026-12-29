"""Fixed physical support. Never fill the three missing minimum reaches."""

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
WITNESS = [1, 4, 7, 13, 17, 25, 30, 31, 35]


def summary():
    rows = []
    delta = []
    for grid in (500, 250, 125):
        m = pd.read_csv(HERE / f"departure-{grid}-full.csv")
        previous = pd.read_csv(HERE / f"momentum-{grid}-8-6-1.csv").set_index("case")
        ref = m[m.arm == 6].set_index("case")
        cols = ["xmin", "xmax", "incoming", "outgoing", "steps"]
        np.testing.assert_allclose(
            ref[cols], previous.loc[ref.index, cols], atol=1e-7, rtol=1e-10
        )
        if grid != 125:
            m = pd.concat(
                [m, pd.read_csv(HERE / f"surface-{grid}.csv")], ignore_index=True
            )
        options = {"all": m}
        if grid in (125, 250):
            options["nine"] = m[m.case.isin(WITNESS) & m.arm.isin([6, 10])]
        if grid == 250:
            options["half"] = pd.read_csv(HERE / "departure-250-half.csv")
        for name, df in options.items():
            if grid == 125 and name == "all":
                continue
            for arm, a in df.groupby("arm"):
                a = a.set_index("case")
                b = ref.loc[a.index]
                assert a.index.is_unique and len(a) == (35 if name == "all" else 9)
                ok = a.failure.isna() & b.failure.isna()
                both = ok & (a.stable == True) & (b.stable == True)
                for tag, mask in [("complete", ok), ("settled", both)]:
                    p = a.loc[mask]
                    q = b.loc[mask]
                    row = dict(
                        grid=grid,
                        subset=name,
                        arm=arm,
                        support=tag,
                        tested=len(a),
                        failed=(~ok).sum(),
                        settled=both.sum(),
                        n=len(p),
                        pairs=p.dmin.count(),
                        mass=p.residual.max(),
                        water=p.qerr.max(),
                        min_c=p.lowest.min(),
                        max_c=p.highest.max(),
                        cfl=p.cfl.max(),
                    )
                    for k in ("dmin", "dmax", "swing"):
                        x = p[k] / 1000
                        y = q[k] / 1000
                        row[k] = x.abs().mean()
                        row[k + "_bias"] = x.mean()
                        row[k + "_base"] = y.abs().mean()
                        row[k + "_wins"] = (x.abs() + 1e-8 < y.abs()).sum()
                    rows.append(row)
        if grid == 250:
            for arm in [6, 10]:
                v = options["nine"].query("arm==@arm").set_index("case")
                w = pd.read_csv(HERE / "departure-125-full.csv")
                for label, challenge in [("half", options["half"]), ("fine", w)]:
                    a = challenge.query("arm==@arm").set_index("case")
                    diff = (v[["xmin", "xmax"]] - a[["xmin", "xmax"]]).abs() / 1000
                    delta.append(
                        dict(
                            arm=arm,
                            challenge=label,
                            pairs=diff.xmin.count(),
                            minimum=diff.xmin.mean(),
                            maximum=diff.xmax.mean(),
                            worst=diff.to_numpy().max(),
                        )
                    )
    pd.DataFrame(rows).to_csv(HERE / "departure-summary.csv", index=False)
    pd.DataFrame(delta).to_csv(HERE / "departure-sensitivity.csv", index=False)


if __name__ == "__main__":
    summary()
