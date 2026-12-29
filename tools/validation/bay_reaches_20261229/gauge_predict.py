"""Forecast point EC without any observations later than the stated cutoff."""

from gauge_source import (
    HERE as HERE,
    SCR as SCR,
    folder,
    hashlib,
    json,
    ledger,
    save,
    sites,
    starts,
)
from meter_ec import digest
from meter_tides import DETAILED, BASIC, basis
import numpy as np
import pandas as pd
from collections import Counter

period = 24.8412
tags = ["current", "delay", "miss", "pulse", "gain", "loss"]
N = 96 * 29
H = 96 * 14


def records(d):
    rows = json.loads(ledger.read_bytes())
    data = np.full((len(sites), N + H), np.nan)
    good = np.zeros_like(data, dtype=bool)
    flags = Counter()
    origin = pd.Timestamp(d)
    for r in rows.values():
        if r["start"] != d or "skip" in r:
            continue
        b = (folder / r["file"]).read_bytes()
        assert hashlib.sha256(b).hexdigest() == r["sha256"]
        a = pd.DataFrame.from_records(json.loads(b))
        if a.empty:
            continue
        assert a.SENSOR_NUM.eq(100).all() and a.durCode.eq("E").all()
        assert a.units.isin(["uS/cm", "µS/cm"]).all()
        t = pd.to_datetime(a.obsDate, format="%Y-%m-%d %H:%M")
        u = (t - origin).dt.total_seconds().to_numpy() / 900
        y = pd.to_numeric(a.value, errors="coerce").to_numpy(float)
        j = a.stationId.map(sites.index).to_numpy(int)
        g = a.dataFlag.fillna("").str.strip()
        flags.update(g)
        ok = (u > -N) & (u <= H) & (u % 1 == 0) & np.isfinite(y) & (y > 0)
        r = np.flatnonzero(ok)
        pairs = list(zip(j[r], u[r]))
        assert len(pairs) == len(set(pairs))
        idx = (j[r], N - 1 + u[r].astype(int))
        data[idx] = y[r]
        good[idx] = g.eq("").to_numpy()[r]
        flags["nonpositive_or_missing"] += int((~np.isfinite(y) | (y <= 0)).sum())
    return data, good, dict(flags)


def harmonics(v, h, periods=BASIC):
    x = np.arange(1 - len(v), 1) / 4.0
    j = np.isfinite(v)
    X = basis(x[j], periods)
    m = X.mean(axis=0)
    A = X - m
    b = np.linalg.lstsq(A, v[j] - v[j].mean(), rcond=None)[0]
    fit = A @ b + v[j].mean()
    offsets = basis(h, periods) @ b
    old = basis(x[-100:], periods) @ b
    z = v[-100:]
    level = np.nanmean(z)
    tide = np.nanmean(z - old) + offsets
    return level + offsets, tide, fit, np.std(fit), np.std(v[j] - fit), offsets


def enabled(v):
    return np.isfinite(v).sum() >= 0.9 * len(v) and np.isfinite(v[-100:]).sum() >= 90


def project(v, h):
    last = v[np.isfinite(v)][-1]
    now = np.nanmean(v[-100:])
    a = v[-21 * 96 :]
    if not enabled(a):
        a = v[-7 * 96 :]
    raw, tide, fit, signal, noise, off = harmonics(a, h)
    r = {
        "hold": h * 0 + last,
        "mean": h * 0 + now,
        "half": h * 0 + np.nanmedian(v[-50:]),
        "week": h * 0 + np.nanmean(v[-696:]),
        "clock": raw,
        "harmonic": tide,
        "lunar": h * 0 + np.nanmean(v[-99:]),
    }
    if enabled(v[-28 * 96 :]):
        high, clean, *_ = harmonics(v[-28 * 96 :], h, DETAILED)
    else:
        high = raw
        clean = tide
    r["full"] = high
    r["quarter"] = raw + 0.25 * (high - raw)
    r["clean"] = tide + 0.25 * (clean - tide)
    for k, g, f in [
        ("log", np.log1p, lambda b: np.expm1(np.minimum(15, b))),
        ("root", np.sqrt, lambda b: np.maximum(0.0, b) ** 2),
    ]:
        z = harmonics(g(a), h)[1]
        w = f(z)
        r[k] = w
        r[k + "mean"] = w + now - np.mean(w[:100])
    q = np.searchsorted(np.sort(fit), np.mean(fit) + off) / len(fit)
    r["quantile"] = np.quantile(a[np.isfinite(a)], q)
    # Analog lags always wrap backward, never borrow from future measurements.
    for k, lag in [
        ("25h", 100),
        ("repeat", round(4 * 14.7653 * 24)),
        ("month", round(4 * 29.5306 * 24)),
        ("two", 1344),
    ]:
        lead = np.rint(4 * h).astype(int)
        back = (lead - 1) % lag - lag + 1
        y = np.full(len(h), now)
        ok = back > -len(v)
        y[ok] = v[(back[ok] - 1)]
        y[~np.isfinite(y)] = now
        r[k] = y
        if k == "repeat":
            r["fade"] = now + (y - now) * np.exp(-h / (7 * 24))
    # Similarity in diurnal, semidiurnal and spring-neap phase, using prior
    # observations only. One-hour historical samples bound the work.
    hp = np.arange(1 - len(v), 1)[3::4] / 4.0
    past = v[3::4]
    use = np.isfinite(past)
    k = [period, period / 2, 14.7653 * 24]
    C = basis(h, k) @ basis(hp[use], k).T
    w = np.exp(6 * (C - 3))
    r["match"] = w @ past[use] / w.sum(1)
    wt = 0.0
    if enabled(v[-28 * 96 : -7 * 96]):
        t = np.arange(1, 673) / 4
        b = v[-28 * 96 : -7 * 96]
        z = v[-7 * 96 :]
        y = b[np.isfinite(b)][-1]
        forecast = harmonics(b, t)[1]
        good = np.isfinite(z)
        dx = (forecast - y)[good]
        wt = np.clip((z[good] - y) @ dx / max(dx @ dx, 1.0e-9), 0.0, 1.0)
    for k, w in dict(
        weak=0.25,
        middle=0.5,
        choose=wt,
        binary=float(wt > 0.5),
        ratio=signal**2 / max(signal**2 + noise**2, 1.0e-9),
    ).items():
        r[k] = last + w * (tide - last)
    return {k: np.maximum(0.0, x) for k, x in r.items()}, wt


def predict():
    seals = {}
    for d in starts:
        v, g, flags = records(d)
        for j, site in enumerate(sites):
            for trial in tags:
                name = d + "-" + site + "-" + trial
                end = N - 96 * (trial == "delay")
                x = v[j, :end].copy()
                if trial == "miss":
                    a = np.flatnonzero(np.isfinite(x))
                    if len(a):
                        x[a[-1]] = np.nan
                row = dict(
                    date=d,
                    site=site,
                    trial=trial,
                    end=end,
                    missing=int(np.isnan(x).sum()),
                )
                seals[name] = row
                if not enabled(x[-7 * 96 :]) or not np.isfinite(x[-12:]).any():
                    continue
                if trial == "pulse":
                    x[np.flatnonzero(np.isfinite(x))[-1]] *= 1.30
                x *= dict(gain=1.03, loss=0.97).get(trial, 1.0)
                h = np.arange(1, H + 1) / 4.0 + (N - end) / 4
                p, weight = project(x, h)
                assert all(a.shape == (H,) and np.isfinite(a).all() for a in p.values())
                row.update(
                    weight=weight,
                    threshold=float(np.nanquantile(x[-672:], 0.75)),
                    hash={k: digest(a) for k, a in p.items()},
                    recent=enabled(x[-21 * 96 :]),
                    extended=enabled(x[-28 * 96 :]),
                )
                np.savez(folder / (name + ".npz"), **p)
    save("gauge-frozen.json", seals)


if __name__ == "__main__":
    predict()
