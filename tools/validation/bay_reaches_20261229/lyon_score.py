"""Fixed inflow controls and mechanism comparison, Lyon (no fitting)."""

from lyon import (
    DIST,
    INFO,
    here,
    labels,
    np,
    pd,
)
from lyon_plane import binning
from scipy.fft import dct, idct


def law(m, dist, gain, cells=640, reverse=False):
    # Transverse diffusion in discharge fraction. Exact Neumann heat
    # semigroup for a uniform rectangular channel, finite volume bins.
    w, h, u, qr, qs, c, d, c2, d2, drho = INFO[m]
    f = qs / (qr + qs)
    x = np.arange(cells)
    start = np.clip(f * cells - x, 0, 1)
    if reverse:
        start = start[::-1]
    if gain is None:
        y = np.full(cells, f)
    elif gain == 0:
        y = start
    else:
        elapsed = dist / u
        eig = 4 * np.sin(0.5 * np.pi * x / cells) ** 2 * (cells / w) ** 2
        y = idct(
            dct(start, norm="ortho") * np.exp(-elapsed * gain * h * u * 0.05 * eig),
            norm="ortho",
        )
    assert abs(y.mean() - f) < 1e-10 and np.min(y) > -1e-9 and np.max(y) < 1.0 + 1.0e-9
    return binning(20, cells) @ y


def physics(m, x):
    w, h, u, qr, qs, c, d, c2, d2, drho = INFO[m]
    shear = dict(mars=0.833 - 0.555, mai=0.893 - 0.520, octobre=0.106 - 0.105)[m]
    speed = np.sqrt(abs(drho) * 9.81 * h)
    t = x / w / u * speed
    ratio = speed / shear
    return dict(
        hard=float(t > 0.5 and ratio > 1.0),
        soft=t / (t + 0.5) * ratio**2 / (1.0 + ratio**2),
    )


def simulate():
    rows = []
    for m in labels:
        for j, dist in DIST.items():
            if (j == 1 and m != "mars") or (j == 45 and m != "octobre"):
                continue
            for name, k in [
                ("uniform", None),
                ("lane", 0.0),
                ("depth", 0.15),
                ("quiet", 0.05),
                ("irregular", 0.6),
            ]:
                x = law(m, dist, k)
                check = law(m, dist, k, 1280)
                error = max(abs(x - check))
                np.testing.assert_allclose(
                    law(m, dist, k, reverse=True)[::-1], x, atol=1e-10
                )
                for b, q in enumerate(x):
                    for h in range(3):
                        rows.append(
                            dict(
                                month=m,
                                section=j,
                                bin=b,
                                tier=h,
                                tag=name,
                                source=q,
                                refinement=error,
                            )
                        )
    base = pd.DataFrame(rows)
    base.to_csv(here / "lyon-control.csv", index=False)
    cols = ["month", "section", "bin", "tier"]
    table = base.pivot(index=cols, columns="tag", values="source")
    for file in sorted(here.glob("lyon-roll-*.csv")):
        y = pd.read_csv(file).set_index(cols)
        assert y.index.is_unique and len(y) == len(table)
        table[file.stem[10:]] = y.source
    if "24-primary" in table:
        for name in ["hard", "soft"]:
            weights = np.array(
                [physics(m, DIST[j])[name] for m, j, b, k in table.index]
            )
            table[name] = table.depth + weights * (table["24-primary"] - table.depth)
    assert table.notna().all().all()
    for (m, j), g in table.groupby(level=[0, 1]):
        qr, qs = INFO[m][3:5]
        np.testing.assert_allclose(g.mean(), qs / (qr + qs), atol=1e-8, rtol=0.0)
    return table


def compare(frame, table, origin, flag):
    result = []
    for (m, j), d in frame.groupby(["month", "section"]):
        a = table.loc[(m, j)]
        d = d.set_index(["bin", "tier"]).sort_index()
        counts = d.groupby(level=0).ec.count()
        if flag == "complete":
            d = d[d.index.get_level_values(0).isin(counts[counts == 3].index)]
        c, d2 = INFO[m][5:7] if origin == "paper" else INFO[m][7:9]
        v = c + (d2 - c) * a.loc[d.index]
        y = d.ec
        bias = v.sub(y, axis=0)
        mean = bias.groupby(level=0).mean()
        rms = lambda u: np.sqrt((u * u).mean())
        vertical = bias.sub(mean, level=0, axis=0)
        all3 = counts[counts == 3].index
        for k in v:
            result.append(
                dict(
                    day=m,
                    x=DIST[j],
                    section=j,
                    driver=origin,
                    op=flag,
                    method=k,
                    n=len(d),
                    bins=len(mean),
                    full=len(all3),
                    rms=rms(bias[k]),
                    average=rms(mean[k]),
                    signed=mean[k].mean(),
                    profile=rms(vertical[k]),
                    lateral=rms(mean[k] - mean[k].mean()),
                    envelope=rms(np.maximum(abs(bias[k]) - 0.05 * abs(y), 0)),
                )
            )
    return result


def score():
    table = simulate()
    d = pd.read_csv(here / "lyon-depth.csv")
    cases = []
    for shift, g in d.groupby("shift"):
        for label in (
            ["nominal", "complete"]
            if shift == 0
            else ["early" if shift < 0 else "late"]
        ):
            for k in ["paper", "scripts"]:
                cases.extend(compare(g, table, k, label))
    r = pd.DataFrame(cases)
    r.to_csv(here / "lyon-comparison.csv", index=False)
    a = r.groupby(["driver", "op", "day", "method"], as_index=False)[
        ["rms", "average", "signed", "profile", "lateral", "envelope"]
    ].mean()
    a.to_csv(here / "lyon-performance.csv", index=False)
    print(
        a[(a.driver == "paper") & (a.op == "nominal")]
        .pivot(index="method", columns="day", values="rms")
        .round(1)
        .to_string()
    )


if __name__ == "__main__":
    score()
