"""Frozen 14-day station experiments. Reforecast air is retrospective throughout.

Data functions select the development year before unpacking any readings. All
estimators take training values only. No fitting step accepts a future water value.
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from fetch_gates import A8, ROOT, SL, lock, put, sha
from meter_support import (
    CLOCKS,
    TIME,
    N,
    files,
    noise,
    resolution,
    selected,
    sitekey,
    suspect,
    unpack,
)

DAY = 96
TIDE = (12.420601, 25.81934)
SUN = (24.0, 12.0)
COMBINED = SUN + TIDE
BASE = "mixed_relax"
TEMPERATURE, EC = "00010", "00095"
STRESS = (
    "primary",
    "exact",
    "raw",
    "cleaned",
    "inclusive",
    "earlier",
    "later",
    "stale",
    "nearest",
    "six_hours",
)
CONTROL = ("last", "day", "mean")
QUARTER = np.arange(N + 1) / 4.0
OUT = ROOT / "lab"


def r(x, n=6):
    return round(float(x), n)


def load_year(year):
    clock = json.loads(Path("clock.json").read_bytes())
    assert clock["identity"] == lock("clock.sha256")
    cases = {}
    for row in files():
        if row["year"] != year or row["parameter"] not in (TEMPERATURE, EC):
            continue
        key = sitekey(row)
        info = clock["records"][key][str(year)]
        if not info["eligible"]:
            continue
        h, meta = unpack(row, True)
        assert meta == info["clock"]
        assert key not in cases
        cases[key] = h
    return cases


@dataclass
class Window:
    train: np.ndarray
    obs: np.ndarray
    history: np.ndarray
    query: np.ndarray
    support: dict


def window(data, launch, case):
    j = launch * N
    split = j * TIME
    clock = data[:, 0]
    variant = case if case in CLOCKS else "primary"
    y = selected(data, variant)
    scale = noise(y, resolution(y[:N]))
    if case == "cleaned":
        y[suspect(y, scale)] = np.nan
    train = y[j - N : j].copy()
    obs = y[j : j + N].copy()
    a = clock[j - N : j] - split
    b = clock[j : j + N] - split
    train[~((a < 0) & (a >= -N * TIME))] = np.nan
    obs[~((b >= 0) & (b < N * TIME))] = np.nan
    if case == "stale":
        train[-3:] = np.nan
    n = int(np.isfinite(train).sum())
    m = int(np.isfinite(obs).sum())
    day = int(np.isfinite(train[-DAY:]).sum())
    age_s = -float(np.max(a[np.isfinite(train)])) if n else None
    ready = n >= 0.8 * N and day >= 0.8 * DAY and 0 < age_s <= 3600
    support = {
        "train_n": n,
        "last_day_n": day,
        "age_seconds": age_s,
        "test_n": m,
        "train_ok": ready,
        "test_ok": m >= 0.8 * N,
        "scale": scale,
    }
    history = QUARTER[:N] - 336
    query = QUARTER[:N].copy()
    if case in ("exact", "raw"):
        history = np.where(np.isfinite(a), a / 3600.0, history)
        query = np.where(np.isfinite(b), b / 3600.0, query)
    query += {"earlier": -0.25, "later": 0.25}.get(case, 0)
    return Window(train, obs, history, query, support)


def features(t, periods, derivative=False):
    w = 2 * np.pi / np.array(periods)
    phase = np.outer(t, w)
    if derivative:
        return np.column_stack(
            (np.zeros_like(t), -np.sin(phase) * w, np.cos(phase) * w)
        )
    return np.column_stack((np.ones_like(t), np.cos(phase), np.sin(phase)))


def fit(y, x):
    ok = np.isfinite(y) & np.isfinite(x).all(axis=1)
    assert ok.sum() > 0.5 * N
    beta, _, rank, singular = np.linalg.lstsq(x[ok], y[ok], rcond=None)
    assert rank == len(beta) and singular[0] / singular[-1] < 1.0e8
    return beta


def harmonic(train, history, query):
    means = np.nanmean(train)
    final = int(np.flatnonzero(np.isfinite(train))[-1])
    out = {
        "last": np.full(N, train[final]),
        "day": np.full(N, np.nanmean(train[-DAY:])),
        "mean": np.full(N, means),
    }
    for name, periods in (("sun", SUN), ("tide", TIDE), ("mixed", COMBINED)):
        x = features(history, periods)
        v = fit(train, x)
        projected = features(query, periods) @ v
        offset = np.nanmean((train - x @ v)[-DAY:])
        lead = np.clip(query, 0, 336)
        out[name] = projected
        out[name + "_relax"] = projected + offset * np.exp(-lead / 48)
        out[name + "_fade"] = means + (projected - means) * (1 - lead / 336)
    return out


def tidal(y, t):
    v = fit(y, features(t, COMBINED))
    return np.r_[0.0, v[3:5], v[7:9]]


def thermal_ec(y, temp, t, query):
    # The tendency is an independent predictor of a phase lag, not a flow meter.
    v = tidal(temp, t)

    def x(u):
        return np.column_stack(
            (np.ones_like(u), features(u, TIDE) @ v, features(u, TIDE, True) @ v)
        )

    train = x(t)
    forecast = x(query)
    y = np.where(np.isfinite(temp), y, np.nan)
    out = {}
    for name, c in (("thermal", [0, 1]), ("tendency", [0, 2]), ("both", [0, 1, 2])):
        out[name] = forecast[:, c] @ fit(y, train[:, c])
    return out


def air(source, site, stress):
    lead = np.array(source["lead_hours"])
    assert (
        source["supported"] and np.max(np.diff(np.r_[0, lead])) <= 6 and lead[-1] == 336
    )
    p = np.array(source["series"][site])[:, int(stress == "nearest")]
    if stress == "six_hours":
        p = p[lead % 6 == 0]
        lead = lead[lead % 6 == 0]
        assert list(lead) == list(range(6, 337, 6))
    # First forecast is held back to launch. Midpoints for each 15 minute interval.
    return np.interp(QUARTER[:-1] + 0.125, lead, p)


def grid_note(source, site):
    native = air(source, site, "primary")
    coarse = air(source, site, "six_hours")
    nearest = air(source, site, "nearest")
    x = np.array(source["series"][site])[:, 0]
    t = np.array(source["lead_hours"])
    delta = [r(x[t == h + 6][0] - x[t == h][0]) for h in range(24, 336, 24)]
    return {
        "six_hour_change_utc_00_to_06_days_2_to_14": delta,
        "after_10d": delta[9],
        "daily_mean_native": [r(q) for q in native.reshape(14, -1).mean(1)],
        "daily_mean_coarse": [r(q) for q in coarse.reshape(14, -1).mean(1)],
        "nearest_mae": [
            r(abs(nearest[j:k] - native[j:k]).mean())
            for j, k in ((0, 10 * DAY), (10 * DAY, N))
        ],
    }


def response(anomaly, tau):
    # Exact over each 15-minute interval, driven by its forecast air anomaly.
    out = np.zeros(N + 1)
    alpha = -np.expm1(-0.25 / np.broadcast_to(tau, (N,)))
    assert np.all((alpha > 0) & (alpha <= 1))
    for j in range(N):
        out[j + 1] = out[j] + alpha[j] * (anomaly[j] - out[j])
    return out


def reservoirs(raw_air, train, history, query, base):
    first = raw_air[:DAY].mean()
    initial = np.full(DAY - 1, first)
    anomaly = (
        np.convolve(np.r_[initial, raw_air], np.ones(DAY) / DAY, mode="valid") - first
    )
    tide = features(QUARTER[:-1] + 0.125, TIDE) @ tidal(train, history)
    tide /= max(abs(tide).max(), 1.0e-12)
    setpoints = {str(tau): response(anomaly, tau) for tau in (24, 72, 120)}
    setpoints["two"] = 0.5 * (setpoints["24"] + setpoints["120"])
    for sign in (1, -1):
        setpoints["fast" if sign > 0 else "slow"] = response(
            anomaly, 72 / (1 + sign * 0.5 * tide)
        )
    setpoints["delay"] = response(np.r_[np.zeros(DAY), anomaly[:-DAY]], 72)
    out = {}
    for name, val in setpoints.items():
        for gain in (0.25, 0.5, 1.0):
            out[f"h{name}_{gain:g}"] = base + gain * np.interp(query, QUARTER, val)
    warming = np.interp(query, QUARTER, np.r_[0, anomaly])
    return out, warming


def estimate(train, history, query, temp, source, site, stress):
    # This signature deliberately omits the observed target vector.
    out = harmonic(train, history, query)
    local = list(out)
    change = None
    if temp is not None:
        out.update(thermal_ec(train, temp, history, query))
    elif source["supported"]:
        forecasts, change = reservoirs(
            air(source, site, stress), train, history, query, out[BASE]
        )
        out.update(forecasts)
    for v in out.values():
        assert v.shape == (N,) and np.isfinite(v).all()
    return out, local, change


def error(y, p, mask=None):
    d = p - y
    if mask is not None:
        d = d[mask]
    d = d[np.isfinite(d)]
    return r(np.sqrt(np.mean(d * d))) if d.size else None


def measures(y, p, change=None):
    mask = np.isfinite(y)
    z = y[mask]
    u = p[mask]
    d = u - z
    lo, hi = np.quantile(z, [0.1, 0.9])
    out = {
        "rmse": error(z, u),
        "mae": r(abs(d).mean()),
        "bias": r(d.mean()),
        "low": error(z, u, z <= lo),
        "high": error(z, u, z >= hi),
        "stdev": r(u.std()),
        "rms_timing": r((d - d.mean()).std()),
    }
    if change is not None:
        out["degree_hours"] = r(0.25 * np.maximum(u - 24, 0).sum())
        for key, sign in (("warm", 1), ("cool", -1)):
            x = d[sign * change[mask] > 1.0e-8]
            out[key] = r(x.mean()) if x.size else None
    return out


def evaluation(y, p, change, detail):
    score = measures(y, p, change)
    if detail:
        score["daily"] = [
            error(y[j : j + DAY], p[j : j + DAY]) for j in range(0, N, DAY)
        ]
        score["groups"] = [
            error(y[a * DAY : b * DAY], p[a * DAY : b * DAY])
            for a, b in ((0, 3), (3, 7), (7, 14), (0, 10), (10, 14))
        ]
    return score


def full(year, weather):
    source = load_year(year)
    field = {}
    grid = {}
    local_models = None
    full_models = None
    for key, data in source.items():
        site, variable = key.split("-")
        for launch in (1, 2):
            issue = f"{year}07{1 + 14 * launch}00"
            name = key + "_" + issue
            climate = weather["cases"][issue]
            if variable == TEMPERATURE:
                grid[name] = grid_note(climate, site)
            field[name] = {}
            output = {}
            for v in STRESS:
                if variable == EC and v in ("nearest", "six_hours"):
                    continue
                x = window(data, launch, v)
                record = field[name][v] = {"support": x.support}
                temp = None
                if variable == EC:
                    w = window(source[site + "-" + TEMPERATURE], launch, v)
                    common = np.isfinite(w.train) & np.isfinite(x.train)
                    record["thermal_support"] = {
                        z: w.support[z] for z in ("train_n", "train_ok", "age_seconds")
                    }
                    record["common_training"] = int(common.sum())
                    if not (w.support["train_ok"] and common.sum() >= 0.8 * N):
                        continue
                    temp = w.train
                    if v in ("exact", "raw"):
                        assert np.allclose(w.history[common], x.history[common])
                if not (x.support["train_ok"] and x.support["test_ok"]):
                    continue
                predicted, local, change = estimate(
                    x.train, x.history, x.query, temp, climate, site, v
                )
                if variable == TEMPERATURE:
                    if local_models is None:
                        local_models = local
                    if full_models is None:
                        full_models = list(predicted)
                    assert local_models == local and full_models == list(predicted)
                    record["observed_deg_h"] = r(
                        0.25 * np.maximum(x.obs[np.isfinite(x.obs)] - 24.0, 0).sum()
                    )
                record["obs_std"] = r(np.nanstd(x.obs))
                record["n_daily"] = [
                    int(np.isfinite(z).sum()) for z in np.split(x.obs, 14)
                ]
                record["metrics"] = {}
                output[v + "_obs"] = x.obs
                output[v + "_query"] = x.query
                for method, a in predicted.items():
                    output[v + "_" + method] = a
                    if v == "primary":
                        record["metrics"][method] = evaluation(x.obs, a, change, True)
                    else:
                        record["metrics"][method] = {
                            "rmse": error(x.obs, a),
                            "late": error(x.obs[7 * DAY :], a[7 * DAY :]),
                        }
            if output:
                with (OUT / (name + ".npz")).open("xb") as target:
                    np.savez_compressed(target, **output)
    return field, grid, local_models, full_models


def pooled(records, models):
    n = sum(a["support"]["test_n"] for a in records)

    def rms(m):
        return r(
            np.sqrt(
                sum(
                    a["support"]["test_n"] * a["metrics"][m]["rmse"] ** 2
                    for a in records
                )
                / n
            )
        )

    return {m: rms(m) for m in models}


def choose(field, local, full_models):
    # Equal masks for every weather and local comparison within each issue.
    records = [
        values["primary"]
        for name, values in field.items()
        if name.startswith(SL + "-" + TEMPERATURE) and "metrics" in values["primary"]
    ]
    assert len(records) == 2
    pooled_rmse = pooled(records, full_models)

    def gate(allowed, comparators):
        ordered = sorted(allowed, key=pooled_rmse.__getitem__)

        def better(method):
            return all(
                case["metrics"][method]["rmse"] < case["metrics"][cmp]["rmse"]
                for case in records
                for cmp in comparators
            )

        eligible = [m for m in ordered if better(m)]
        return {
            "eligible": eligible,
            "comparators": comparators,
            "selected": eligible[0] if eligible else None,
            "contrast": eligible[0] if eligible else ordered[0],
        }

    return {
        "pooled": pooled_rmse,
        "local": gate([m for m in local if m not in CONTROL], ["last", "day"]),
        "atmosphere": gate([m for m in full_models if m not in local], [BASE]),
    }


def transfer(field, development, models):
    chosen = development["choices"]
    t = chosen["local"]["contrast"]
    w = chosen["atmosphere"]["contrast"]
    summary = {}
    for stress in STRESS:
        study = {
            k: x[stress]
            for k, x in field.items()
            if "-00010_" in k and "metrics" in x[stress]
        }
        record = summary[stress] = {"issues": list(study), "full": len(study) == 4}
        if not record["full"]:
            continue
        aggregate = pooled(list(study.values()), models)
        sites = {
            site: pooled(
                [x for k, x in study.items() if k.startswith(site + "-")], models
            )
            for site in (SL, A8)
        }
        record.update(pooled=aggregate, site=sites)
        for label, test, comparison in (
            ("local", t, ["last", "day"]),
            ("atmosphere", w, sorted({BASE, t})),
        ):
            result = record[label] = {"test": test, "against": {}}
            for cmp in comparison:
                worst = max(
                    x["metrics"][test]["rmse"] - x["metrics"][cmp]["rmse"]
                    for x in study.values()
                )
                pct = r(100 * (aggregate[cmp] - aggregate[test]) / aggregate[cmp])
                both = all(site[test] < site[cmp] for site in sites.values())
                result["against"][cmp] = {
                    "gain_percent": pct,
                    "both": both,
                    "worst_issue_increase": r(worst),
                    "passes": pct >= 5 and both and r(worst) <= 0.1,
                }
    return summary


def main(mode):
    assert mode in ("development", "transfer")
    identity = lock(mode + ".sha256")
    climate = json.loads(Path("forcing.json").read_bytes())
    assert climate["identity"] == lock("forcing.sha256")
    assert all(x["supported"] for x in climate["cases"].values())
    year = 2016 if mode == "development" else 2017
    d = None
    if mode == "transfer":
        d = json.loads(Path("development.json").read_bytes())
        assert d["identity"] == lock("development.sha256") and d["year"] == 2016
        assert d["choices"]["atmosphere"]["contrast"]
    OUT.mkdir(exist_ok=True)
    field, grid, local, all_names = full(year, climate)
    report = {
        "identity": identity,
        "year": year,
        "temperature_models": all_names,
        "fields": field,
        "weather": grid,
    }
    if d is None:
        report["choices"] = choose(field, local, all_names)
        print(report["choices"])
    else:
        assert d["temperature_models"] == all_names
        report["origin"] = sha(Path("development.json").read_bytes())
        report["comparison"] = transfer(field, d, all_names)
        test = report["comparison"]["primary"]
        for k in ("local", "atmosphere"):
            print(k, test.get(k))
    report["private"] = {
        p.name: sha(p.read_bytes()) for p in sorted(OUT.glob(f"*_{year}*.npz"))
    }
    put(Path(mode + ".json"), report)


if __name__ == "__main__":
    main(sys.argv[1])
