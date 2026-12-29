"""Prelaunch conductivity histories and local forecasts. No model inputs are changed."""

import csv
import hashlib
import json
import sqlite3

import numpy as np
from coupled import package
from region_review import BANDS as BANDS, CASES, HERE, SCR, TR, read, csv_rows as csv_rows, save
from warm import driver

BASE = (24, 25.81934, 12, 12.4206)
LONG = (23.93447, 25.81934, 12, 12.4206, 12.65835, 26.86835, 6.2103, 6.10334)
METER = "recent seven lunar fortnight".split()
TIDE = "tide tide7 extended tidefade".split()
CARRY = "shift halfshift anchored relax".split()
WEIGHT = "switch attenuate twice".split()
CURVE = "root logmeter rootmean logmean".split()
GROUPS = dict(meter=METER, waves=TIDE, carry=CARRY, weights=WEIGHT, curves=CURVE)
ARMS = sum(GROUPS.values(), [])
N = 96
DAY = 24 + 50 / 60


def digest(x):
    return hashlib.sha256(np.asarray(x, "<f8").tobytes()).hexdigest()


def design(t, periods):
    a = 2 * np.pi * np.outer(t, 1 / np.array(periods))
    return np.c_[np.cos(a), np.sin(a)]


def timeseries(reader, site, issued, lag=0):
    # The source includes stations sampled hourly and every quarter hour.
    # The forecast uses the exact observation timestamps, with no fills.
    end = issued - 900 * lag
    start = end - (60 * N - 1) * 900
    rows = reader.values("cdec", site, "specific_conductance", start, end + 1)
    y = np.full(60 * N, np.nan)
    for r in rows:
        assert start <= r.t <= end and r.t % 900 == 0
        i = (r.t - start) // 900
        assert not np.isfinite(y[i])
        y[i] = r.value
    idx = np.flatnonzero(np.isfinite(y))
    if len(idx):
        assert np.min(y[idx]) >= 0
    return y


def basis(y, clock, days, periods=BASE):
    """Regress departures from *supported* centered 25 h means on known tides."""
    y, clock = y[-days * N :], clock[-days * N :]
    assert clock[-1] <= 0 and len(y) == len(clock)
    m = np.isfinite(y)
    # Demand at least one reading in 80% of hours, even at hourly sites.
    hours = m.reshape(-1, 4).any(axis=1)
    if hours.mean() < 0.8:
        return None
    num = np.convolve(np.nan_to_num(y), np.ones(100), "valid")
    den = np.convolve(m, np.ones(100), "valid")
    hourly = np.convolve(hours, np.ones(25), "valid")
    k = np.arange(0, len(num))
    keep = m[50:-49] & (hourly[k // 4] >= 20) & (den >= 20)
    if keep.sum() < 0.65 * 24 * (days - 1):
        return None
    z = y[50:-49][keep] - num[keep] / den[keep]
    x = design(clock[50:-49][keep], periods)
    if np.linalg.cond(x) > 20:
        return None
    return np.linalg.lstsq(x, z, rcond=None)[0], x, z


def agreement(y, t, earlier):
    start = -earlier * N
    old = basis(y[:start], t[:start], 21)
    end = len(y) + start + 7 * N
    new = basis(y[:end], t[:end], 7)
    if old is None or new is None:
        return 0.0
    _, x, z = new
    return float(
        np.clip(1 - np.sum((x @ old[0] - z) ** 2) / max(1e-8, z @ z), 0.0, 1.0)
    )


def forecast(y, h, control, lag=0):
    t = (np.arange(1 - len(y), 1) - lag) / 4
    assert t[-1] <= 0 and h[0] > 0 and len(y) == 60 * N
    m = np.isfinite(y)
    j = np.flatnonzero(m[-25:])
    meta = dict(n=int(m.sum()), recent=int(m[-100:].sum()), stamp=digest(y))
    if not len(j):
        return {a: control for a in ARMS}, dict(meta, status="no start"), np.nan
    last = y[-25:][j[-1]]
    eligible = m[-100:].reshape(25, 4).any(axis=1).sum() >= 20
    level = float(np.nanmean(y[-100:])) if eligible else last
    values = dict(recent=np.full_like(h, level))
    fits = {}
    if not eligible:
        return {a: values["recent"] for a in ARMS}, dict(meta, status="hold only"), last
    if m[-7 * N :].reshape(-1, 4).any(axis=1).mean() >= 0.8:
        seven = np.nanmean(y[-7 * N :])
    else:
        seven = level
    values["seven"] = np.full_like(h, seven)
    # Repeat by phase with a circular mean of samples within half an hour.
    # Many stations do not provide quarter-hourly readings.
    for days, a in [(DAY, "lunar"), (14 * 24, "fortnight")]:
        select = m & (t > t[-1] - days)
        age = (t[select] % DAY) * 4
        keep = np.bincount(np.rint(age).astype(int) % 99, minlength=99)
        amount = np.bincount(np.rint(age).astype(int) % 99, y[select], minlength=99)

        def around(q):
            return sum(np.roll(q, j) for j in range(-2, 3))

        total, count = around(amount), around(keep)
        hour = np.rint((h % DAY) * 4).astype(int) % 99
        values[a] = np.divide(
            total[hour], count[hour], out=values["recent"].copy(), where=count[hour] > 0
        )
    for period, days, tag in [
        (BASE, 7, "tide7"),
        (LONG, 60, "extended"),
        (BASE, 21, "tide"),
    ]:
        b = basis(y, t, days, period)
        fits[tag] = b is not None
        wave = design(h, period) @ b[0] if b else np.zeros_like(h)
        values[tag] = level + wave
    values["tidefade"] = level + wave * np.exp(-h / 168)
    s1, s2 = (agreement(y, t, k) for k in (7, 14))
    values["switch"] = level + (s1 > 0) * wave
    values["attenuate"] = level + s1 * wave
    values["twice"] = level + (min(s1, s2) > 0) * wave
    # Use only forecast model output. The hydraulic replay has its own forcing caveats.
    tot = np.convolve(control, np.ones(100), "same")
    cnt = np.convolve(np.ones_like(control), np.ones(100), "same")
    anomaly = tot / cnt - control[:N].mean()
    values["shift"] = values["tide"] + anomaly
    values["halfshift"] = values["tide"] + 0.5 * anomaly
    values["anchored"] = level + control - control[:N].mean()
    values["relax"] = control + (values["shift"] - control) * np.exp(-h / 168)
    for key, fn, inv in [
        ("root", np.sqrt, lambda x: np.maximum(x, 0) ** 2),
        ("log", np.log1p, np.expm1),
    ]:
        transformed = fn(y)
        fit = basis(transformed, t, 21)
        base = np.nanmean(transformed[-100:])
        add = design(h, BASE) @ fit[0] if fit else np.zeros_like(h)
        z = inv(base + add)
        values["logmeter" if key == "log" else key] = z
        mean_z = np.maximum(0, z).mean()
        values[key + "mean"] = z * level / mean_z if mean_z > 0 else np.zeros_like(h)
    assert set(values) == set(ARMS)
    meta.update(
        status="meter",
        fits=fits,
        skill=[s1, s2],
        clips={k: int((v < 0).sum()) for k, v in values.items() if v.min() < 0},
    )
    return {a: np.maximum(0, z) for a, z in values.items()}, meta, last


def get_sites(c):
    return [
        r
        for r in csv.DictReader((HERE / "station-clocks.csv").open())
        if r["case"] == c
    ]


def histories(c, lag=0):
    i = json.loads((TR / (c + "-control.json")).read_text())["issue"]
    with read(c, "prior") as p:
        t, control = p["t"], p["y"]
    h = (t - i) / 3600
    loc = get_sites(c)
    data = {a: control.copy().astype(float) for a in ARMS}
    assert len(loc) == control.shape[1] and h[0] == 0.25
    info = {}
    conn = sqlite3.connect(
        (package(c) / "gauges.sqlite").as_uri() + "?mode=ro&immutable=1", uri=True
    )
    reader = driver.Readings(conn)
    for j, r in enumerate(loc):
        y = timeseries(reader, r["site"], i, lag)
        f, metadata, last = forecast(y, h, control[:, j], lag)
        if not lag:
            np.testing.assert_equal(last, float(r["hold"] or "nan"))
        info[r["site"]] = metadata
        for a in ARMS:
            data[a][:, j] = f[a]
    conn.close()
    return i, t, info, data


def build():
    stats = {}
    for c in CASES:
        i, t, info, data = histories(c)
        print(c, len(info), sum(d["status"] == "meter" for d in info.values()))
        receipt = {}
        for a, z in data.items():
            assert np.isfinite(z).all()
            receipt[a] = digest(z)
            np.savez(SCR / (c + "-" + a + ".npz"), t=t, y=z)
        stats[c] = dict(through=i, sites=info, forecast=receipt)
    save("meter-ec-receipts.json", stats)


if __name__ == "__main__":
    build()
