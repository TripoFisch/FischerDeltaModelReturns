"""Frozen fork experiment. No future observations in the tidal predictor."""

import csv
import datetime as dt
import io
import json
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
S = HERE.parent / "scorecard_20261225" / "thirtyfirst"


def rows(file):
    return list(csv.DictReader(file.read_text("utf8").splitlines()))


def harmonic(t, issue):
    hours = (np.asarray(t) - issue) / 3600
    return np.column_stack(
        [
            np.ones_like(hours),
            *[
                fn(hours * 2 * np.pi / period)
                for period in (12.4206, 23.9345)
                for fn in (np.sin, np.cos)
            ],
        ]
    )


def rmse(diff):
    return float(np.mean(diff**2) ** 0.5)


def evaluate(main=False):
    loop = {379: 1, 380: 1, 381: 1, 382: 1, 384: -1, 383: -1, 419: -1}
    if main:
        loop = {c: 1 for c in [379, 380, 381, 382, 385, 386, 387]}
        loop.update({c: -1 for c in [419, 420, 421, 422, 423, 424, 426, 427, 428, 429]})
    nodes = defaultdict(int)
    for r in rows(HERE / "junctions.csv"):
        c = int(r["channel"])
        if c in loop:
            nodes[int(r["up"])] -= loop[c]
            nodes[int(r["down"])] += loop[c]
    assert len(nodes) == len(loop) and not any(nodes.values())
    prior = rows(HERE / "prior.csv")
    sensors = {
        (r["site"], int(r["time"]), int(r["sensor"])): float(r["value_si"])
        for r in rows(HERE / "indicators.csv")
    }
    report = {}
    reference = rows(S / "water-scores.csv")
    holds = rows(S / "sutter-hold.csv")
    with zipfile.ZipFile(S / "water-trials.zip") as z:
        for file, start, end in [("dec02.csv", 5, 10), ("dec20.csv", 15, 25)]:
            period = f"{start} to {end}"
            issue = int(dt.datetime(2026, 12, start, tzinfo=dt.UTC).timestamp()) - 900
            samples = [
                (int(r["time"]), float(r["discharge"]))
                for r in prior
                if int(r["issue"]) == issue and int(r["available"]) <= issue
            ]
            ts, q = np.array(samples).T
            assert issue - 25 * 3600 < ts.min() and issue - 10800 <= ts.max() <= issue
            assert len(ts) >= 80 and np.all(np.diff(ts) > 0) and np.all(ts % 900 == 0)
            coef, _, rank, _ = np.linalg.lstsq(harmonic(ts, issue), q, rcond=None)
            assert rank == 5
            # Fix the full series before reading the verification measurements.
            grid = issue + 900 * np.arange(1, 1 + 96 * (end - start + 1))
            forecast = harmonic(grid, issue) @ coef
            channels = {}
            obs = defaultdict(list)
            for r in csv.DictReader(io.StringIO(z.read(file).decode())):
                if r["field"] != "flow":
                    continue
                channels[r["site"]] = int(r["channel"])
                obs[r["site"]].append(
                    [float(r[k]) for k in ("time", "observation", "base", "dsm2")]
                )
            assert channels["SUT"] == 379 and channels["SSS"] == 383 and len(obs) == 6
            assert all(
                np.array_equal(np.array(obs[s])[:, 0], grid) for s in ("SUT", "SSS")
            )
            delta = forecast - np.array(obs["SUT"])[:, 2]
            assert all(np.max(np.abs(delta * n)) == 0 for n in nodes.values())
            info = report[period] = {
                "prior_pairs": len(ts),
                "age_minutes": (issue - ts.max()) / 60,
                "coefficients": coef.tolist(),
                "max_node_residual": 0,
                "sites": {},
                "lags": {},
            }
            for site, data in obs.items():
                t, y, b, d = np.array(data).T
                candidate = (
                    b + loop.get(channels[site], 0) * delta[np.searchsorted(grid, t)]
                )
                record = info["sites"][site] = {
                    "n": len(t),
                    "missing": len(grid) - len(t),
                    "observed_mean": y.mean(),
                    "observed_sd": y.std(),
                }
                for label, a in [("base", b), ("dsm2", d), ("trial", candidate)]:
                    zerr = a - y
                    rec = record[label] = {
                        "rmse": rmse(zerr),
                        "bias": zerr.mean(),
                        "sd": a.std(),
                        "sign_errors": int(((a < 0) != (y < 0)).sum()),
                        "false_upstream": int(((a < 0) & (y >= 0)).sum()),
                    }
                    if label != "trial":
                        row = next(
                            r
                            for r in reference
                            if (r["period"], r["field"], r["site"], r["model"])
                            == (period, "flow", site, label)
                        )
                        assert (
                            int(row["pairs"]) == len(t)
                            and abs(float(row["rmse"]) - rec["rmse"]) < 1e-8
                        )
                if site not in ("SUT", "SSS"):
                    continue
                readings = np.array(
                    [
                        [sensors.get((site, u, k), np.nan) for k in (1, 20, 21)]
                        for u in t
                    ]
                )
                ok = np.isfinite(readings).all(axis=1)
                level, flow, v = readings[ok].T
                record["telemetry"] = {
                    "n": len(v),
                    "level_sd_m": level.std(),
                    "velocity_range_m_s": [v.min(), v.max()],
                    "velocity_q_correlation": np.corrcoef(v, flow)[0, 1],
                    "opposite_sign": int(((v < 0) != (flow < 0)).sum()),
                    "q_difference_rmse": rmse(flow - y[ok]),
                }
                design = harmonic(t, issue)
                record["amplitudes_12h_24h"] = {}
                for label, a in [
                    ("observed", y),
                    ("base", b),
                    ("dsm2", d),
                    ("trial", candidate),
                ]:
                    fit = np.linalg.lstsq(design, a, rcond=None)[0]
                    record["amplitudes_12h_24h"][label] = [
                        np.hypot(*fit[1:3]),
                        np.hypot(*fit[3:5]),
                    ]
                if site == "SUT":
                    for h in (6, 24, 48):
                        i = 4 * h
                        scores = {
                            label: rmse(a - y[i:])
                            for label, a in [
                                ("base", b[i:]),
                                ("dsm2", d[i:]),
                                ("hold", y[:-i]),
                                ("trial", candidate[i:]),
                            ]
                        }
                        old = next(
                            r
                            for r in holds
                            if r["period"] == period and int(r["hours"]) == h
                        )
                        for k in ("sturgeon", "dsm2", "hold"):
                            assert (
                                abs(
                                    scores["base" if k == "sturgeon" else k]
                                    - float(old[k])
                                )
                                < 1e-8
                            )
                        info["lags"][h] = dict(n=len(y) - i, **scores)
            shared = [
                {r[0]: r[2] - r[1] for r in obs[s]} for s in ("SUT", "SSS", "SDC")
            ]
            common = sorted(set.intersection(*(set(m) for m in shared)))
            info["three_gauge_mean_error"] = float(
                np.mean([sum(col[t] for col in shared) for t in common])
            )
            info["three_gauge_n"] = len(common)
            fork = info["sites"]["SUT"]
            info["pass_screen"] = bool(
                fork["trial"]["rmse"] < fork["base"]["rmse"]
                and fork["trial"]["false_upstream"] < fork["base"]["false_upstream"]
                and abs(fork["trial"]["bias"]) <= abs(fork["base"]["bias"])
                and all(
                    r["trial"]["rmse"] <= 1.05 * r["base"]["rmse"]
                    for r in info["sites"].values()
                )
            )
    return report


if __name__ == "__main__":
    import sys

    print(json.dumps(evaluate(main="--main" in sys.argv), indent=2, allow_nan=False))
