"""Limiting cases for density sorting in a river junction.

The flux fraction, not the cross-sectional area, is conserved in these bins.
The vertical exchange is a limiting model. It is not a prediction of velocity.
"""

from lyon_score import INFO, DIST, labels, here, law, compare
from pathlib import Path
import pandas as pd, numpy as np


def equilibrate(y, frac, dense, prob):
    # Top row is surface. Limit of minimum potential energy for a
    # rectangular channel with horizontally adjacent, uniform inflows.
    assert 0 <= prob <= 1
    stack = np.clip(3 * frac - np.arange(3), 0.0, 1.0)
    if dense:
        stack = stack[::-1]
    out = y[None, :] * (1.0 - prob) + stack[:, None] * prob
    assert out.shape == (3, 20)
    assert (
        abs(out.mean() - frac) < 1e-9 and out.min() >= -1e-8 and out.max() <= 1.000001
    )
    return out


def rates(m, dist):
    w, h, u, _, _, _, _, _, _, rho = INFO[m]
    du = dict(mars=0.833 - 0.555, mai=0.893 - 0.520, octobre=0.106 - 0.105)[m]
    c = np.sqrt(9.81 * h * abs(rho))
    relax = np.pi**2 * 0.4 * 0.05 * u / (6 * h)
    t = dist / u
    for s, scale in [("slow", 0.5), ("half", 1.0), ("quick", 2.0)]:
        advance = 0.5 * scale * c / w
        yield "slide_" + s, min(1.0, advance * t)
        yield "damped_" + s, -np.expm1(-advance * t)
        # Reversible two-state probability (horizontal to vertical, and
        # back again) is a simplified orientation model, not a salt sink.
        for how, gate in [
            ("free", 1.0),
            ("shear", c / (c + du)),
            ("energy", c * c / (c * c + du * du)),
        ]:
            rate = advance * gate
            total = rate + relax
            yield how + "_" + s, rate / total * (-np.expm1(-total * t))


cols = ["month", "section", "bin", "tier"]


def predict(d):
    p = []
    for (m, j), g in d.groupby(["month", "section"]):
        q1, q2 = INFO[m][3:5]
        f = q2 / (q1 + q2)
        heavier = INFO[m][-1] < 0
        y = law(m, DIST[j], 0.15)
        for name, b in rates(m, DIST[j]):
            model = equilibrate(y, f, heavier, b)
            rev = equilibrate(y[::-1], f, not heavier, b)
            np.testing.assert_allclose(rev[::-1, ::-1], model, atol=1.0e-12)
            for k in range(3):
                for i in range(20):
                    p.append(
                        dict(
                            month=m,
                            section=j,
                            bin=i,
                            tier=k,
                            tag=name,
                            source=model[k, i],
                            vertical_fraction=b,
                        )
                    )
    r = pd.DataFrame(p)
    r.to_csv(here / "sorted-limits.csv", index=False)
    return r.pivot(index=cols, columns="tag", values="source")


def test(table, d, label):
    parts = []
    for shift, g in d.groupby("shift"):
        for op in (
            ["nominal", "complete"]
            if shift == 0
            else ["early" if shift < 0 else "late"]
        ):
            for k in ["paper", "scripts"]:
                parts.extend(compare(g, table, k, op))
    r = pd.DataFrame(parts)
    r.to_csv(here / (label + "-comparison.csv"), index=False)
    a = r.groupby(["driver", "op", "day", "method"], as_index=False)[
        ["rms", "average", "signed", "profile", "lateral", "envelope"]
    ].mean()
    a.to_csv(here / (label + "-performance.csv"), index=False)
    print(
        a[(a.driver == "paper") & (a.op == "nominal")]
        .pivot(index="method", columns="day", values="rms")
        .round(1)
        .to_string()
    )


if __name__ == "__main__":
    d = pd.read_csv(here / "lyon-depth.csv")
    test(predict(d), d, "sorted")
    files = list(sorted(here.glob("dispersed-[12]*.csv")))
    if files:
        assert len(files) == 4
        r = pd.concat([pd.read_csv(k) for k in files], ignore_index=True)
        r["tag"] = r[["n", "k", "sigma", "pts"]].astype(str).agg("_".join, axis=1)
        test(r.pivot(index=cols, columns="tag", values="source"), d, "transit")
