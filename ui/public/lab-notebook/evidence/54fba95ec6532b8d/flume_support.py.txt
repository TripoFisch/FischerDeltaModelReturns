"""Read-only verification of Li et al.'s ADV profiles. No imputed high values."""

from rounded import file, D, here, bed
import numpy as np, pandas as pd, json
from io import BytesIO
from openpyxl import load_workbook
from scipy.spatial import cKDTree
from scipy.interpolate import RegularGridInterpolator


def sheets(name, values=True):
    return load_workbook(
        BytesIO(file(name)), read_only=True, data_only=values, keep_links=False
    )


def records():
    w = sheets("all.xlsx")
    expressions = sheets("all.xlsx", False)
    secondary = sheets("Rozovskii.xlsx")
    index = {label: float(y) for y, label in list(w["LOCATION"].values)[1:]}
    assert len(index) == 28
    topo = np.loadtxt(BytesIO(file("topo.dat")), skiprows=8)
    near = cKDTree(topo[:, :2])
    summary = []
    profiles = []
    for number in range(1, 12):
        name = "S" + str(number)
        rows = list(w[name].values)
        actual = list(expressions[name].values)
        assert rows[0][7:11] == ("z", "X", "Y", "Z") and rows[0][39:42] == (
            "meanxfilt",
            "meanyfilt",
            "meanzfilt",
        )
        x0 = -0.54 + 0.30 * (number - 1)
        loc = {r[0]: (r[1], r[2], r[3]) for r in rows[1:] if r[0]}
        assert len(loc) == len([r for r in rows[1:] if r[0]])
        for k, (x, y, z) in loc.items():
            assert np.isclose(x, x0, atol=1.0e-7) and np.isclose(index[k], y)
        mapped = 0
        jsec = []
        for j, row in enumerate(rows[1:], 2):
            k = row[5]
            x, y, b = loc[k]
            assert np.allclose([x, y, row[7] + b], row[8:11], atol=1.0e-8, rtol=0.0)
            assert all("VLOOKUP" in str(q) for q in actual[j - 1][8:11])
            mapped += 1
            rh = row[7] / (0.13 - b)
            dist, i = near.query([x, y])
            jsec.append(
                dict(
                    section=number,
                    label=k,
                    source_row=j,
                    x=x,
                    y=y,
                    bed=b,
                    adjacent=topo[i, 2],
                    separation=dist,
                    z=row[7],
                    fraction=rh,
                    u=row[39],
                    v=row[40],
                    vertical=row[41],
                    untreated=row[11],
                    despiked=row[24],
                )
            )
        df = pd.DataFrame(jsec)
        disagreement = 0
        evaluated = 0
        if name in secondary.sheetnames:
            rsec = list(secondary[name].values)[1:]
            # The second workbook reports the original six columns as well
            # as rotated components. Require a complete positional match.
            for a, b in zip(rows[1:], rsec):
                if not all(isinstance(n, (float, int)) for n in b[:6]):
                    continue
                evaluated += 1
                disagreement += int(
                    not np.allclose([*a[8:11], *a[39:42]], b[:6], atol=1e-8, rtol=0)
                )
        for k, g in df.groupby("label"):
            q = g.iloc[0]
            u = g[(g.fraction >= 0.35) & (g.fraction <= 0.47)]
            v = g[g.fraction > 0]
            row = dict(
                section=number,
                label=k,
                x=q.x,
                y=q.y,
                bed=q.bed,
                bed_error=q.bed - q.adjacent,
                nearest=q.separation,
                count=len(g),
                high=g.fraction.max(),
                low=g.fraction.min(),
                dup=g.z.duplicated().sum(),
                samples=len(u),
                u=u.u.mean(),
                v=u.v.mean(),
                raw=u.untreated.mean(),
                despiked=u.despiked.mean(),
                energy=(u.vertical**2).mean(),
                umean=v.u.mean(),
                vmean=v.v.mean(),
            )
            for a in [6, 7, 10]:
                row["profile" + str(a)] = (
                    (1.0 + 1.0 / a) * v.fraction ** (1.0 / a)
                ).mean()
            profiles.append(row)
        summary.append(
            dict(
                section=number,
                instrument=len(loc),
                profiles=df.label.nunique(),
                mapped=mapped,
                crosschecked=evaluated,
                conflicts=disagreement,
                lowest=df.fraction.min(),
                highest=df.fraction.max(),
                offbottom=int((df.fraction <= 0).sum()),
                above=int((df.fraction >= 1).sum()),
            )
        )
    a = pd.DataFrame(profiles)
    b = pd.DataFrame(summary)
    print(b.to_string(index=False))
    print(
        a.shape,
        a.high.median(),
        a.high.max(),
        a.samples.gt(0).sum(),
        a.dup.sum(),
        a.bed_error.abs().mean(),
        a.nearest.max(),
    )
    print(
        "differences",
        a.eval("u-raw").abs().median(),
        a.eval("u-despiked").abs().median(),
    )
    return a, b


if __name__ == "__main__":
    a, b = records()
    a.to_csv(here / "flume-observation.csv", index=False)
    b.to_csv(here / "flume-support.csv", index=False)
