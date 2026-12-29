"""Fit timing and bounded mainstem fractions only on daily gauges before 2023."""

import itertools
from datetime import datetime, timedelta

import numpy as np
from scipy.optimize import nnls

from route_gauges import CFS, days, observations
from route_inputs import GAUGES, HERE, digest, loc, save

SITES = ["11377100", "11389500", "11390500"]
GEOMETRY = HERE.parents[2] / "regions/sf-bay-delta/river.json"


def channel():
    import json

    m = json.loads(GEOMETRY.read_bytes())
    ks = m["gauges_m"]
    out = []
    for x, y in itertools.pairwise(SITES):
        selection = [i for i, s in enumerate(m["chainage_m"]) if ks[x] <= s <= ks[y]]
        a, b = np.radians(np.array(m["coords"])[[selection[0], selection[-1]]])
        direct = 6371000 * np.linalg.norm(
            (a - b) * np.array([np.cos((a[1] + b[1]) / 2), 1])
        )
        out.append({"length_m": ks[y] - ks[x], "sinuosity": (ks[y] - ks[x]) / direct})
    return out


def fit():
    rec, _ = observations("fit")
    days = sorted(rec)
    matrix = np.array(
        [
            [rec.get(d - timedelta(days=i), np.full(11, np.nan))[5:8] for i in range(5)]
            for d in days
        ]
    )
    geometry = channel()
    sites = {}
    for i in range(2):
        x = matrix[:, :, i]
        y = matrix[:, 0, i + 1]
        keep = np.isfinite(x).all(1) & np.isfinite(y)
        x, y = x[keep], y[keep]
        adjacent = np.diff(np.array([d.toordinal() for d in days])[keep]) == 1
        weights = nnls(np.diff(x, axis=0)[adjacent], np.diff(y)[adjacent])[0]
        weights /= weights.sum()
        conveyed = x @ weights
        base = np.median(y - conveyed)
        z = np.maximum(conveyed + base, 0)
        # A segmented response changes slope above a training-only high quantile.
        candidates = []
        for k in (0.70, 0.80, 0.90, 0.95):
            pivot = np.quantile(z, k)
            lost = np.maximum(z - pivot, 0)
            beta = np.clip(np.dot(lost, z - y) / np.dot(lost, lost), 0, 1)
            err = np.mean((z - beta * lost - y) ** 2)
            candidates.append((err, pivot, beta, k))
        err, pivot, beta, mark = min(candidates)
        d = geometry[i]
        lag = float(np.dot(np.arange(5), weights))
        d.update(
            support=len(z),
            days=lag,
            daily_velocity=d["length_m"] / 86400 / lag,
            ordinary=np.median(x[:, 0]),
            fitted_weights=weights.tolist(),
            offset=base,
            pivot=pivot,
            overflow_fraction=beta,
            knot=mark,
            cap=np.quantile(y, 0.995),
            recession=np.quantile(y, 0.1),
        )
        sites[GAUGES[6 + i]] = d
    return {
        "survey": digest(GEOMETRY),
        "routes": sites,
        "q95": np.nanquantile(matrix[:, 0, :], 0.95, 0).tolist(),
    }


def prior(group):
    from unittest.mock import patch

    import gauges_rain

    with patch.object(gauges_rain, "loc", loc):
        measured, _, _ = gauges_rain.series(group)
    raw, _ = observations(group)
    daily = days(raw)
    report = {}
    for j, site in enumerate(GAUGES[:6]):
        diff = np.array(
            [value[j] - measured[d][j] for d, value in daily.items() if d in measured]
        )
        report[site] = {
            "paired": int(np.isfinite(diff).sum()),
            "mae": np.nanmean(abs(diff)),
        }
    dates = sorted(raw)
    crest = {}
    start, end = (
        (datetime(2024, 11, 19), datetime(2024, 11, 30))
        if group == "dev"
        else (datetime(2023, 1, 1), datetime(2023, 1, 25))
    )
    for j, station in enumerate(GAUGES[5:]):
        times = [d for d in dates if start <= d < end and np.isfinite(raw[d][j + 5])]
        q = np.array([raw[d][j + 5] for d in times])
        if len(q):
            crest[station] = {
                "time_pst": times[q.argmax()].isoformat(),
                "peak": q.max(),
                "valid": len(q),
                "positive": int((q > 0).sum()),
                "days_with_18h": int(
                    np.isfinite(np.array(list(daily.values()))[:, j + 5]).sum()
                ),
            }
    stamps = {}
    if group == "dev":
        import json
        from zipfile import ZipFile

        source = HERE.parent / "bay_thermal_source_20261229" / "usgs-november.zip"
        with ZipFile(source) as z:
            for j, site in enumerate(GAUGES[:6]):
                name = list(gauges_rain.STATIONS)[j]
                e = []
                for f in json.loads(z.read(name + ".json"))["features"]:
                    row = f["properties"]
                    t = datetime.fromisoformat(row["time"]).replace(
                        tzinfo=None
                    ) - timedelta(hours=8)
                    if t in raw and row["value"] is not None:
                        e.append(raw[t][j] - float(row["value"]) * CFS)
                stamps[site] = {
                    "n": int(np.isfinite(e).sum()),
                    "mae": float(np.nanmean(np.abs(e))),
                }
    return {"peak": crest, "daily_pairing": report, "hourly_overlap": stamps}


if __name__ == "__main__":
    p = fit()
    print(p)
    save("lag-fit", p)
    metrics = {g: prior(g) for g in ("dev", "check")}
    save("prior-clocks", metrics)
    print(metrics["dev"]["hourly_overlap"])
    for g, t in metrics.items():
        print(g, {k: (e["time_pst"], round(e["peak"])) for k, e in t["peak"].items()})
