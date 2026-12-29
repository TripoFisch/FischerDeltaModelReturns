"""Meter response and conservative candidate currents. No test reading enters a fit."""

import sys, json
from pathlib import Path
import numpy as np
from coupled import history
from meter_tides import DAY, PERIODS
import meter_tides as mt
from region_review import SCR, HERE, TR, read, csv_rows, save, CASES
from meter_ec import digest
from freeport import center


def mean(q, n=300):
    k = np.arange(len(q))
    u, v = np.maximum(k - n // 2, 0), np.minimum(k + (n + 1) // 2, len(q))
    s = np.r_[0.0, np.cumsum(q)]
    return (s[v] - s[u]) / (v - u)


def pivot(x, n=None):
    y = x.copy()
    n = n or len(x)
    for i in range(0, len(x), n):
        y[i : i + n] -= y[i : i + n].mean()
    return y


def prism(q, gain, n=None):
    b = q.copy()
    n = n or len(q)
    for i in range(0, len(q), n):
        a = q[i : i + n]
        up = a[a > 0].sum()
        down = -a[a < 0].sum()
        if min(up, down) <= 0 or len(a) < 144:
            continue
        change = min(up, down) * (gain - 1)
        v = a + np.where(a > 0, change / up, change / down) * a
        assert np.array_equal(np.sign(v), np.sign(a))
        assert abs((v - a).sum()) < 1e-10 * max(up, down)
        b[i : i + n] = v
    return b


def response(past, observed, forecast):
    # Fit angle and amplitude only on the seven-day prior clock. Keep all
    # increments zero-integral on the forecast interval.
    omega = 2 * np.pi / 12.4206012
    anomaly = past - center(past)
    target = observed - center(observed)
    d = np.gradient(anomaly) * 4 / omega
    wave = forecast - mean(forecast)
    acc = np.gradient(wave) * 12 / omega
    result = {}
    notes = {}
    for name, n, skip, mode in [
        ("amp", 7, 0, 0),
        ("phase", 7, 0, 1),
        ("shortphase", 3, 0, 1),
        ("divide", 7, 0, 2),
        ("checked", 7, 1, 1),
    ]:
        cutoff = len(past) - skip * 96
        fitq = past[-96 * n : cutoff]
        fitted = fitq - center(fitq)
        vel = np.gradient(fitted) * 4 / omega
        o = observed[-96 * n : cutoff]
        y = o - center(o)
        X = np.c_[fitted, vel]
        ii = np.arange(len(y))
        good = np.isfinite(y + fitted + vel)
        stats = []
        adjust = np.zeros(len(wave))
        for s in [-1, 1] if mode == 2 else [0]:
            use = good & (fitq * s >= 0)
            degrees = 1 if mode == 0 else 2
            if use.sum() < 24:
                stats.append(dict(s=s, n=int(use.sum())))
                continue
            coef = np.linalg.lstsq(X[use, :degrees], y[use], rcond=None)[0]
            gain = coef[0]
            turn = coef[1] if mode else 0.0
            ok = gain > 0
            if skip:
                valid = (np.arange(len(past)) >= cutoff) & np.isfinite(
                    target + d + anomaly
                )
                # Only trust the old relationship if it beats the identity
                # at held pre-issue points, using identical filtering there.
                if valid.sum() < 24:
                    ok = False
                else:
                    ok = ok and np.mean(
                        ((gain * anomaly + turn * d - target)[valid]) ** 2
                    ) < np.mean(((anomaly - target)[valid]) ** 2)
            stats.append(
                dict(
                    s=s, n=int(use.sum()), gain=gain, quadrature=turn, accepted=bool(ok)
                )
            )
            if ok:
                t = s * forecast >= 0
                adjust[t] = (gain - 1) * wave[t] + turn * acc[t]
        notes[name] = stats
        result[name] = forecast + pivot(adjust)
    return result, notes


def data():
    source = json.loads((HERE / "discharge-archive-2026.json").read_text())
    return {ch: mt.read(source[site]["sources"])[0] for ch, site in mt.CHANNEL.items()}


def generate(c, db):
    st, _ = history(c)
    w, _, g, i, end, _, clock = st[:7]
    assert (
        i == 7 * DAY * 3 + (48 if c == "nov19" else 0) and (np.diff(clock) == 300).all()
    )
    regs = json.loads((TR / "public-flow.json").read_text())
    t = clock[i + 1 :] - 150
    origin = clock[i]
    targets = clock[i + 3 :: 3]
    info = {}
    for ch, site in mt.CHANNEL.items():
        j = g.channel_ids.index(ch)
        r = regs[str(ch)]["fraction"]
        q = w.flow[:, j].astype(float) @ np.array([1 - r, r])
        raw = q[i + 1 :]
        obs = db[ch]
        tp = np.arange(origin - 60 * 86400 + 900, origin + 1, 900)
        historyq = np.array([obs.get(int(x), [np.nan])[0] for x in tp])
        # This interpolation may not read the first future water sample.
        p = tp[-7 * DAY :]
        model = np.interp(p, clock[1 : i + 1] - 150, q[1 : i + 1])
        meter = historyq[-7 * DAY :]
        harmonic, _ = mt.estimates(historyq, (t - origin) / 3600)
        wave = harmonic["astro28"] - harmonic["mean"]
        low = mean(raw)
        amplitude = float(wave.std() / (raw - low).std())
        assert np.isfinite(amplitude) and amplitude > 0
        choices = dict(
            solver=raw,
            astro=harmonic["astro28"],
            slow=low + (raw - low) * amplitude,
            holdlow=harmonic["mean"] + (raw - low) * amplitude,
            sign=raw * amplitude,
            equal=prism(raw, amplitude),
            half=prism(raw, 0.5 * (1 + amplitude)),
            equalday=prism(raw, amplitude, 300),
        )
        np.testing.assert_array_equal(prism(raw, 1), raw)
        a, aux = response(model, meter, raw)
        choices.update(a)
        choices["dayphase"] = raw + pivot(choices["phase"] - raw, 300)
        choices["astrohalf"] = raw + pivot(0.5 * (choices["astro"] - raw))
        scale = np.sqrt(np.nanmean(meter**2))
        drift = {k: float(300 * np.sum(x - raw)) for k, x in choices.items()}
        assert (
            max(
                abs(v)
                for k, v in drift.items()
                if k not in ("astro", "slow", "holdlow", "sign")
            )
            < 1e-4
        )
        info[ch] = dict(
            site=site,
            origin=int(origin),
            amplitude=amplitude,
            reference_rms=scale,
            motion=aux,
            change_m3=drift,
            sha256={k: digest(v) for k, v in choices.items()},
        )
        assert np.isfinite(list(choices.values())).all()
        np.savez_compressed(
            SCR / f"{c}-current{ch}.npz", t=t, targets=targets, **choices
        )
    save(c + "-current-check.json", info)
    print(c, [round(v["amplitude"], 2) for v in info.values()], flush=True)


def verify(db):
    old = {}
    import csv

    for r in csv.DictReader((HERE / "meter-score-2026.csv").open()):
        if r["method"] == "solver" and r["challenge"] == "stable":
            old[(r["date"], r["site"], r["period"])] = float(r["rmse"])
    reports = []
    for c in CASES:
        info = json.loads((HERE / (c + "-current-check.json")).read_text())
        for ch, site in mt.CHANNEL.items():
            rec = info[str(ch)]
            with np.load(SCR / f"{c}-current{ch}.npz") as p:
                t = p["targets"]
                clock = p["t"]
                forecasts = {k: np.interp(t, clock, p[k]) for k in rec["sha256"]}
            auxiliary(c, site, t, rec, db[ch], forecasts, reports)
    for r in reports:
        if r["method"] == "solver" and r["challenge"] == "stable":
            assert abs(r["rmse"] - old[(r["date"], r["site"], r["period"])]) < 1.0e-3
    csv_rows("meter-score-prism", reports)


def auxiliary(c, site, t, rec, db, forecasts, reports):
    scale = rec["reference_rms"]
    h = (t - rec["origin"]) / 3600
    for key, lag, ratio in [
        ("stable", 0, 1),
        ("clean", 0, 1),
        ("early", -900, 1),
        ("late", 900, 1),
        ("high", 0, 1.03),
        ("low", 0, 0.97),
    ]:
        v = np.array([db.get(int(a + lag), (np.nan, False)) for a in t])
        y = v[:, 0] * ratio
        if key == "clean":
            y[v[:, 1] == 0] = np.nan
        for period, (lo, hi) in PERIODS.items():
            if key != "stable" and period not in ("whole", "d14"):
                continue
            band = (h > lo) & (h <= hi)
            mask = np.isfinite(y) & band
            if mask.sum() < 0.8 * band.sum():
                continue
            for name, q in forecasts.items():
                e = (q - y)[mask]
                d = np.sign(q[mask] * y[mask]) > 0
                near1 = abs(y[mask]) > 0.01 * scale
                near5 = abs(y[mask]) > 0.05 * scale
                row = dict(
                    site=site,
                    date=c,
                    challenge=key,
                    period=period,
                    n=int(mask.sum()),
                    method=name,
                    bias=e.mean(),
                    rmse=np.mean(e**2) ** 0.5,
                    direction=d.mean(),
                    opposite1=int((~d & near1).sum()),
                    n1=int(near1.sum()),
                    opposite5=int((~d & near5).sum()),
                    n5=int(near5.sum()),
                    wrong_mean=np.mean(abs(q[mask] - y[mask])),
                )
                row.update(
                    mt.parts(q, y, mask)
                    if period == "whole" and key == "stable"
                    else dict(slow=None, swing=None, cross=None, full=None)
                )
                reports.append(row)


if __name__ == "__main__":
    db = data()
    if sys.argv[1] == "score":
        verify(db)
    else:
        for c in sys.argv[1:]:
            generate(c, db)
