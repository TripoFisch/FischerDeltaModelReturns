"""Stress only the verifying readings on identical station, time and issue support."""

from mud_error import observations, FOLDER, SCR, HERE, CASES, sha
from region_review import assembly, BANDS
import sys, json
import numpy as np
import pandas as pd


def pair(name, h, b, pred, control, scope, items, rows):
    for check, factor, offset in [
        ("original", 1.0, 0),
        ("early", 1.0, -1),
        ("late", 1.0, 1),
        ("lower", 0.97, 0),
        ("upper", 1.03, 0),
    ]:
        obs = np.roll(b * factor, offset, axis=0)
        if offset:
            obs[0 if offset == 1 else -1, :] = np.nan
        for band, (l, r) in BANDS.items():
            eligible = (
                (h > l) & (h <= r) & (h - 0.25 * offset > l) & (h - 0.25 * offset <= r)
            )
            ok = np.isfinite(obs) & eligible[:, None]
            n = ok.sum(axis=0)
            error = {
                k: np.sqrt(
                    np.where(ok, (z - obs) ** 2, 0.0).sum(axis=0) / np.maximum(n, 1)
                )
                for k, z in pred.items()
            }
            for j in np.flatnonzero(n >= 24):
                rows.append(
                    dict(
                        case=name,
                        band=band,
                        site=items[j],
                        scope=scope,
                        check=check,
                        count=n[j],
                        base=error[control][j],
                        **{k: v[j] for k, v in error.items() if k != control},
                    )
                )


def build(arms):
    western = json.loads((FOLDER / "verification.json").read_text())
    rows = []
    for c in CASES:
        h, y, held, names, series = assembly(c, arms)
        pair(c, h, y, series, "prior", "original", names, rows)
        loc = json.loads((HERE / (c + "-blind-map.json")).read_text())
        file = SCR / "extra" / (c + "-frozen.npz")
        assert sha(file) == loc["series"]
        with np.load(file) as a:
            t = a["t"]
            pred = {"cloudzero": a["cloudzero"]}
        for k in arms:
            with np.load(SCR / (c + "-" + k + ".npz")) as a:
                np.testing.assert_array_equal(a["t"], t)
                pred[k] = a["western"]
        data = {i: observations(c, i, t, western)[0]["E"] for i in ("SNC", "CYG")}
        for op in ("card", "agency"):
            keys = [i + "-" + op for i in data]
            js = [[v[0] for v in loc["points"]].index(k) for k in keys]
            y = np.column_stack([data[i]["ec"] for i in data])
            pair(
                c,
                h,
                y,
                {k: a[:, js] for k, a in pred.items()},
                "cloudzero",
                op,
                list(data),
                rows,
            )
    return pd.DataFrame(rows)


def review(label, arms):
    p = build(arms)
    rows = []
    for (scope, check, band), a in p.groupby(["scope", "check", "band"]):
        for k in arms:
            r = 100 * (a[k] / a.base - 1)
            j = r.idxmax()

            def deleted(group):
                d = r.groupby(a[group]).agg(["sum", "count"])
                return ((r.sum() - d["sum"]) / (len(r) - d["count"])).max()

            rows.append(
                dict(
                    scope=scope,
                    check=check,
                    band=band,
                    method=k,
                    n=len(r),
                    before=a.base.mean(),
                    after=a[k].mean(),
                    mean=r.mean(),
                    median=r.median(),
                    wins=(r < 0).sum(),
                    veto=(r > 5).sum(),
                    largest=r.max(),
                    case=a.case[j],
                    site=a.site[j],
                    delete_date=deleted("case"),
                    delete_station=deleted("site"),
                )
            )
    d = pd.DataFrame(rows)
    d.to_csv(HERE / (label + "-verification.csv"), index=False)
    print(
        d.pivot_table(
            index="method", columns="scope", values="largest", aggfunc="max"
        ).round(2)
    )


if __name__ == "__main__":
    review(sys.argv[1], sys.argv[2:])
