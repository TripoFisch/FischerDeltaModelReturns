"""Separate salt timing from concentration and common transport from branch errors."""

import csv
import gzip
import io
import json
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
W = HERE.parent / "watershed_flow_20261227"
S = HERE.parent / "scorecard_20261225" / "thirtyfirst"
PERIOD = 24.8412
EC = "381142122015801"


def rms(x):
    return float(np.sqrt(np.mean(x * x)))


def harmonic(t, ys):
    """Peak lag of the second column relative to the first, wrapped at a half period."""
    a = 2 * np.pi * (t - t[0]) / 3600 / PERIOD
    mat = np.column_stack(
        [np.ones_like(a), np.sin(a), np.cos(a), np.sin(2 * a), np.cos(2 * a)]
    )
    coef, _, rank, _ = np.linalg.lstsq(mat, ys, rcond=None)
    assert rank == 5
    residual = ys - mat @ coef
    result = {
        "n": len(t),
        "means": ys.mean(axis=0).tolist(),
        "residual_rms": np.mean(residual**2, axis=0) ** 0.5,
    }
    result["residual_rms"] = result["residual_rms"].tolist()
    for k, order in ((1, 1), (3, 2)):
        z = coef[k + 1, :] + 1j * coef[k, :]
        lag = np.angle(z * np.conj(z[0])) * PERIOD / (order * 2 * np.pi)
        result["daily" if order == 1 else "twice_daily"] = {
            "amplitude": np.abs(z).tolist(),
            "lag_h": lag.tolist(),
        }
    return result


def mismatch(obs, y):
    err = y - obs
    mse = np.mean(err * err)
    return {
        "rmse": rms(err),
        "bias": float(err.mean()),
        "mean_share": float(err.mean() ** 2 / mse) if mse else 0.0,
        "variable_rmse": rms(err - err.mean()),
        "sd": float(np.std(y)),
    }


def salinity():
    data = defaultdict(list)
    for r in csv.DictReader(
        io.StringIO(gzip.decompress((S / "matched.csv.gz").read_bytes()).decode())
    ):
        if r["station"] not in (EC, "FFFC1", "RYEC1"):
            continue
        data[(r["start"], r["station"])].append(
            [
                int(r["issue"]),
                int(r["lead"]),
                int(r["reading"]),
                *[
                    float(r[k] or "nan")
                    for k in ("observed", "promoted", "dsm2", "last")
                ],
            ]
        )
    out = {}
    for (g, s), series in data.items():
        a = np.array(series)
        assert np.all(np.isfinite(a[:, :6]))
        record = out[g + "/" + s] = {"pairs": len(a), "models": {}, "fits": {}}
        for j, k in enumerate(("retained", "DSM2", "hold"), 4):
            ok = np.isfinite(a[:, j])
            if ok.any():
                record["models"][k] = dict(
                    n=int(ok.sum()), **mismatch(a[ok, 3], a[ok, j])
                )
        # Require a complete day of coverage and observations at exact target times.
        for origin in np.unique(a[:, 0]):
            sub = a[(a[:, 0] == origin) & (a[:, 2] == a[:, 0] + 3600 * a[:, 1])]
            if len(sub) < 24 or np.ptp(sub[:, 1]) < 23:
                continue
            record["fits"][int(origin)] = harmonic(sub[:, 2], sub[:, 3:6])
        # Absolute lags are descriptive. Do not assign direction from small fitted amplitudes.
        for band in ("twice_daily", "daily"):
            fits = [d[band] for d in record["fits"].values()]
            if fits:
                record[band] = {
                    "median_amplitude": np.median(
                        [v["amplitude"] for v in fits], axis=0
                    ).tolist(),
                    "median_abs_lag_h": np.median(
                        np.abs([v["lag_h"] for v in fits]), axis=0
                    ).tolist(),
                }
        ix = {(r[0], r[1]): i for i, r in enumerate(a)}
        diffs = [
            r - a[ix[r[0], r[1] - 6]]
            for r in a
            if (r[0], r[1] - 6) in ix and r[2] - a[ix[r[0], r[1] - 6], 2] == 21600
        ]
        if diffs:
            d = np.array(diffs)
            record["six_h"] = [rms(d[:, j] - d[:, 3]) for j in [4, 5]]
    return out


def hydraulics():
    r = np.genfromtxt(W / "hydraulics.csv", delimiter=",", names=True)
    results = {}
    for lo, hi in ((5, 10), (11, 14), (20, 22), (23, 25)):
        a = r[(r["day"] >= lo) & (r["day"] <= hi)]
        t = a["time"]
        measured = a["observed_q"]
        q = (a["up_q"] + a["down_q"]) / 2
        ec = a["observed_ec"]
        results[str(lo)] = {
            "signed_corr": float(np.corrcoef(q, measured)[0, 1]),
            "absolute_corr": float(np.corrcoef(abs(q), abs(measured))[0, 1]),
            "fit": harmonic(t, np.column_stack((measured, q, ec, a["volume"]))),
        }
    return results


def smoothed(t, v):
    # Integrate piecewise-linear samples over exactly one lunar day. Only
    # interior points with continuous quarter hours are eligible.
    radius = PERIOD * 2
    m = int(np.ceil(radius))
    p = radius - (m - 1)
    weights = np.ones(2 * m + 1)
    weights[[0, -1]] = p * p / 2
    weights[[1, -2]] = 0.5 + p - p * p / 2
    assert abs(weights.sum() - 2 * radius) < 1e-9
    ok = (t[2 * m :] - t[: -2 * m]) == 2 * m * 900
    filtered = np.stack(
        [np.convolve(c, weights / weights.sum(), "valid") for c in v.T], axis=1
    )
    return filtered[ok]


def fork():
    out = {}
    with zipfile.ZipFile(S / "water-trials.zip") as archive:
        for key in ("dec02", "dec20"):
            series = defaultdict(dict)
            for r in csv.DictReader(io.StringIO(archive.read(key + ".csv").decode())):
                series[r["field"], r["site"]][int(r["time"])] = [
                    float(r[k]) for k in ("observation", "base", "dsm2")
                ]
            g = [series["flow", s] for s in ["SUT", "SSS", "SDC"]]
            t = np.array(sorted(set.intersection(*(set(a) for a in g))))
            z = np.stack([[a[u] for u in t] for a in g])
            totals = z.sum(axis=0)
            r = out[key] = {
                "n": len(t),
                "sum_fit": harmonic(t, totals),
                "models": {},
                "levels": {},
            }
            smooth = smoothed(t, totals)
            r["smooth_n"] = len(smooth)
            for k, s in enumerate(("base", "dsm2"), 1):
                errors = z[:, :, k] - z[:, :, 0]
                common = errors.mean(axis=0)
                differ = errors - common
                assert np.isclose(
                    np.sum(errors**2), np.sum(differ**2) + 3 * np.sum(common**2)
                )
                r["models"][s] = {
                    "sum": mismatch(totals[:, 0], totals[:, k]),
                    "filtered": mismatch(smooth[:, 0], smooth[:, k]),
                    "common_mse_fraction": float(
                        3 * np.sum(common**2) / np.sum(errors**2)
                    ),
                    "branch_means": errors.mean(axis=1).tolist(),
                    "branch_rms": [rms(err) for err in errors],
                    "difference_rms": [rms(err) for err in differ],
                    "correlations": np.corrcoef(errors).tolist(),
                }
            for site in ("FPT", "SDC", "GES", "RVB"):
                data = series["level", site]
                if not data:
                    continue
                clock = np.array(sorted(data))
                vals = np.array([data[u] for u in clock])
                r["levels"][site] = harmonic(clock, vals - vals.mean(axis=0))
    return out


def evaluate():
    return {"marsh": salinity(), "hydraulics": hydraulics(), "fork": fork()}


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, allow_nan=False))
