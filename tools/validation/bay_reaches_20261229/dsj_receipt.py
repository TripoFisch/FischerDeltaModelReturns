"""Check what the meter operator can explain before changing a shoreline."""

import numpy as np
import csv, json
from region_review import assembly, save, csv_rows, SCR, HERE, CASES, BANDS
from split_error import separate
from meter_tides import read


def report(obs, x, t):
    good = np.isfinite(obs + x)
    y = obs[good]
    a = x[good]
    e = a - y
    if len(e) < 24:
        return {}
    bg, wave = separate(e, t[good])
    return dict(
        n=int(len(e)),
        bias=e.mean(),
        rmse=np.sqrt((e**2).mean()),
        mae=np.abs(e).mean(),
        mean2=bg / len(e),
        wave2=wave / len(e),
        reference_sd=y.std(),
        predicted_sd=a.std(),
        correlation=np.corrcoef(a, y)[0, 1] if min(a.std(), y.std()) > 0 else None,
    )


def analyze():
    z = list(csv.DictReader((HERE / "aligned-locations.csv").open()))
    names = [x["site"] for x in z]
    centers = np.array([[float(v["easting"]), float(v["northing"])] for v in z])
    j = names.index("DSJ")
    near = np.argsort(np.linalg.norm(centers - centers[j], axis=1))[:6]
    source = json.loads((HERE / "discharge-archive-2026.json").read_text())["11313433"]
    db, info = read(source["sources"])
    rows = []
    sites = []
    _digests = {}
    curves = []
    for c in CASES:
        h, y, held, places, forecasts = assembly(c, ["narrowcut", "typicalcut"])
        assert "Dutch Slough" in places[j]
        with np.load(SCR / (c + "-dutch-prof.npz")) as p:
            t, q, ec, axis = p["t"], p["q"], p["ec"], p["names"].tolist()
        with np.load(SCR / (c + "-dutch-stage.npz")) as p:
            assert p["names"].tolist()[:5] == axis
            qpoint = p["q"][2::3]
            np.testing.assert_array_equal(p["clock"][2::3], t)
            zpoint = p["z"][2::3]
        np.testing.assert_array_equal(forecasts["prior"][:, j], ec[:, 0])
        actual = np.array([db.get(v, [np.nan])[0] for v in t])
        panels = {"original": y}
        if c == "nov19":
            with np.load(SCR / "extended-obs.npz") as p:
                np.testing.assert_array_equal(t, p["t"])
                panels.update(
                    merged=p["merged"], later=np.where(np.isfinite(y), y, p["archive"])
                )
        for band, (lo, hi) in BANDS.items():
            m = (h > lo) & (h <= hi)
            for k, point in enumerate(axis):
                for typ, obs, x in [
                    ("flow", actual, q[:, k]),
                    ("native", actual, qpoint[:, k]),
                    ("ec", y[:, j], ec[:, k]),
                ]:
                    data = report(obs[m], x[m], h[m])
                    if data:
                        g = m & np.isfinite(obs)
                        sites.append(
                            dict(
                                case=c,
                                band=band,
                                location=point,
                                quantity=typ,
                                **data,
                                mean_level_m=zpoint[m, k].mean(),
                                sign=(x[g] * obs[g] > 0).mean()
                                if typ != "ec"
                                else None,
                            )
                        )
            for key, v in panels.items():
                for u in near:
                    for scenario, x in forecasts.items():
                        data = report(v[m, u], x[m, u], h[m])
                        if not data:
                            continue
                        rows.append(
                            dict(
                                case=c,
                                screen=key,
                                band=band,
                                station=names[u],
                                arm=scenario,
                                **data,
                            )
                        )
                        if u == j and band in ("whole", "d11-14", "d14"):
                            for direction, condition in [
                                ("positive", q[:, 2] > 0),
                                ("negative", q[:, 2] < 0),
                            ]:
                                use = m & condition
                                a = report(v[use, u], x[use, u], h[use])
                                if a:
                                    curves.append(
                                        dict(
                                            case=c,
                                            screen=key,
                                            band=band,
                                            direction=direction,
                                            arm=scenario,
                                            **a,
                                        )
                                    )
    save("slough-meter.json", dict(metadata=info, stations=[names[x] for x in near]))
    csv_rows("slough-sample", sites)
    csv_rows("slough-late", rows)
    csv_rows("slough-direction", curves)
    for typ in ("flow", "native", "ec"):
        for point in axis:
            sample = [
                d
                for d in sites
                if d["location"] == point
                and d["band"] == "whole"
                and d["quantity"] == typ
            ]
            print(
                typ,
                point,
                len(sample),
                *[
                    round(np.mean([u[k] for u in sample]), 3)
                    for k in ("rmse", "bias", "correlation")
                ],
            )
    for u in rows:
        if (
            u["station"] == "DSJ"
            and u["case"] == "nov19"
            and u["band"] == "d11-14"
            and u["screen"] != "later"
        ):
            print(
                u["screen"],
                u["arm"],
                u["n"],
                *[round(u[k], 1) for k in ("bias", "rmse", "mean2", "wave2")],
            )


if __name__ == "__main__":
    analyze()
