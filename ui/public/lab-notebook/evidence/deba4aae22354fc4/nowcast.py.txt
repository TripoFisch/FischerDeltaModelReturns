"""Forecast the tidal-filtered proxy strictly from its previously measured quarter-hours."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from unittest.mock import patch

import account as a
import numpy as np

import dto
import gauges as g
import issuance as u
import provisional

METHODS = ("hold", "godin", "last_raw", "dto", "lunar_day", "harmonic", "damped")
DELAYS = (0, 3, 12)
W = np.convolve(g.kernel(), np.ones(96) / 96.0)
CUTOFF_HOUR = 5 * 96
M2 = 1 / 12.4206
S2 = 1 / 12.0
FREQ = np.array([1 / 23.9345, 1 / 25.8193, M2, S2, 2 * M2, M2 + S2])
ZONE = a.CLOCKS["fixed_pst"]


def matrix(t):
    phase = t[:, None] * 2.0 * np.pi * FREQ
    return np.column_stack([np.ones(len(t)), t / 24.0, np.cos(phase), np.sin(phase)])


def simulate(past, delay, stored):
    assert past.shape == (CUTOFF_HOUR,) and np.isfinite(past).all()
    known = 36 * 4 - delay * 4
    start = 96 * np.arange(14)
    q = 96 * 13 + len(W) - known
    t = np.arange(1, q + 1) / 4.0
    samples = np.arange(-len(past) + 1, 1) / 4.0
    X = matrix(samples)
    v, _, rank, ev = np.linalg.lstsq(X, past, rcond=None)
    assert rank == X.shape[1] and ev[0] / ev[-1] < 100.0
    Y = matrix(t)
    Y[:, 1] = 0.0
    tide = Y @ v
    decay = tide + v[1] * (1.0 - np.exp(-t / 24.0))
    top = past[-known:]
    literal = np.resize(past[-99:], q)

    def complete(tail):
        return np.convolve(np.r_[top, tail], W, mode="valid")[start]

    # Compare absolute forecasts even when the baseline ignores known samples.
    fixed = [W @ past[-len(W) :], g.kernel() @ past[-290:], past[-1], stored]
    predictions = np.stack(
        [
            *[np.full(14, x) for x in fixed],
            complete(literal),
            complete(tide),
            complete(decay),
        ]
    )
    known_mass = complete(np.zeros(q))
    weight = np.array([W[: max(0, known - k)].sum() for k in start])
    assert weight[0] > 0 and not np.any(weight[2:])
    assert np.isfinite(predictions).all()
    return predictions, known_mass, weight, ev[0] / ev[-1]


def checks():
    reference = g.tests()
    assert len(W) == 385 and abs(sum(W) - 1.0) < 1.0e-12
    assert abs(np.arange(385) @ W - 192.0) < 1.0e-9
    assert np.allclose(W, W[::-1], atol=1.0e-15, rtol=0.0)
    y = np.arange(480) - 479
    signal = (
        70.0
        + 3000.0 * np.sin(2.0 * np.pi * M2 * y / 4.0)
        + 400.0 * np.cos(2.0 * np.pi * FREQ[1] * y / 4.0)
    )
    fit = {}
    for delay in DELAYS:
        p, z, weight, _ = simulate(np.full(480, -121.0), delay, -121.0)
        assert np.max(abs(p + 121.0)) < 1.0e-8
        assert np.max(abs(z + 121.0 * weight)) < 1.0e-8
        p, _, _, _ = simulate(signal, delay, 70.0)
        first = 1 + 4 * delay - 144
        clock = first + np.arange(385)[None, :] + 96 * np.arange(14)[:, None]
        actual = (
            70.0
            + 3000.0 * np.sin(2.0 * np.pi * M2 * clock / 4.0)
            + 400.0 * np.cos(2.0 * np.pi * FREQ[1] * clock / 4.0)
        ) @ W
        error = np.max(abs(p[-2:] - actual))
        assert error < 1.0e-8
        fit[delay] = {"weights": weight.tolist(), "tide_error_m3s": error}
    return {"base": reference, "length": len(W), "total": W.sum(), "forecast": fit}


def proxy():
    # Freeze support and use exactly the provisional sensitivity's day definition.
    data, info = provisional.channel_stack()
    assert info == dto.read(Path("sensitivity.json"))["provisional"]
    trace = data[:, 1].sum(axis=0)
    accounts = g.daily_controls()
    records = g.profiles(trace, ZONE, *accounts)
    previous = dto.read(Path("sensitivity.json"))["results"]["clean"]["fixed_pst"][
        "all_four"
    ]
    assert [str(k) for k in sorted(records)] == previous["dates"]
    largest = 0.0
    for d, v in records.items():
        offset = (a.midnight(d, ZONE) - g.FROM) // 900
        clip = trace[offset - 144 : offset + 241]
        assert np.isfinite(clip).all()
        assert g.STAMP[offset + 240] == a.midnight(d + a.DAY, ZONE) + 129600
        assert g.STAMP[offset - 144] == a.midnight(d, ZONE) - 129600
        error = abs(clip @ W - v[0])
        assert error < 1.0e-8
        largest = max(largest, error)
    return trace, accounts, records, largest


def outputs(trace, accounts, records, delay):
    dayflow, public = accounts
    collected = []
    missing = {"dto": 0, "history": 0}
    for day in records:
        stored = day - 3 * a.DAY
        if stored not in public:
            missing["dto"] += 1
            continue
        launch = a.midnight(day, ZONE)
        stop = (launch - g.FROM) // 900 - 4 * delay
        if (
            stop < CUTOFF_HOUR
            or not np.isfinite(trace[stop - CUTOFF_HOUR : stop]).all()
        ):
            missing["history"] += 1
            continue
        assert g.STAMP[stop - 1] == launch - delay * 3600 - 900

        def forecast(source, stop=stop, stored=stored):
            return simulate(source[stop - CUTOFF_HOUR : stop], delay, public[stored])

        p, mass, w, condition = forecast(trace)
        poison = trace.copy()
        poison[stop:] = 1.0e7
        q, x, _, _ = forecast(poison)
        assert np.array_equal(q, p) and np.array_equal(mass, x)
        for j in range(14):
            start = stop + delay * 4 - 144 + 96 * j
            assert g.STAMP[min(start, len(g.STAMP) - 1)] == min(
                a.midnight(day + j * a.DAY, ZONE) - 36 * 3600, g.STAMP[-1]
            )
            covered = max(0, stop - start)
            assert abs(mass[j] - W[:covered] @ trace[start : start + covered]) < 1.0e-8
        targets = np.full((2, 14), np.nan)
        for j in range(14):
            d = day + a.DAY * j
            if d in records:
                targets[:, j] = [records[d][0], dayflow[d]]
        assert np.isfinite(targets[:, 0]).all()
        collected.append((day.toordinal(), p, mass, w, condition, targets))
    assert len(collected) + sum(missing.values()) == len(records)
    dates, p, mass, w, condition, targets = map(
        np.asarray, zip(*collected, strict=True)
    )
    return dates, p, mass, w, condition, targets, missing


def panel(pred, truth, days):
    complete = np.isfinite(truth).all(axis=1)
    full = u.summary(pred, truth, days, complete)
    first = u.independent(days)
    e = pred - truth[:, None, :]
    winter = np.array([date.fromordinal(int(t)).month <= 3 for t in days])
    segments = {"winter": winter, "summer": ~winter}

    def selected(cohort, lead):
        use = cohort & np.isfinite(truth[:, lead])
        if not use.any():
            return {}
        return u.compare(e[use, :, lead], truth[use, lead])

    data = {
        "all_available_by_lead": {
            str(j + 1): selected(np.ones(len(days), bool), j) for j in range(14)
        },
        "complete": full,
        "first_day_by_period": {k: selected(f, 0) for k, f in segments.items()},
        "first_day_disjoint": u.compare(e[first, :, 0], truth[first, 0]),
    }
    if complete.any():
        data["d3_14_complete"] = u.compare(e[complete, :, 2:], truth[complete, 2:])
    return data


def assess(tables, key):
    def ratio(p):
        return p[key]["rms"] / p["hold"]["rms"]

    core = tables[3]["proxy"]
    first = core["all_available_by_lead"]["1"]
    evidence = {
        "rows": first[key]["n"] >= 40 and core["complete"]["issues"] >= 14,
        "short": all(
            first[key][k] < first[c][k]
            for k in ("rms", "mae")
            for c in ("hold", "godin")
        ),
        "later": "d3_14_complete" in core and ratio(core["d3_14_complete"]) < 1.0,
        "season": all(
            bool(r) and ratio(r) <= 1.05 for r in core["first_day_by_period"].values()
        ),
        "delay": all(
            ratio(tables[d]["proxy"]["all_available_by_lead"]["1"]) <= 1.05
            for d in (0, 12)
        ),
        "dayflow": ratio(tables[3]["Dayflow"]["all_available_by_lead"]["1"]) <= 1.05,
    }
    return {
        "passed": bool(all(evidence.values())),
        "grades": {k: bool(v) for k, v in evidence.items()},
    }


def main():
    lock = Path("nowcast.sha256")
    assert not Path("short.json").exists()
    for line in lock.read_text().splitlines():
        sha, f = line.split("  ", 1)
        assert Path(f).name == f and a.sha(Path(f)) == sha
    accepted = checks()
    trace, accounts, records, difference = proxy()
    saved = {}
    tables = {}
    for h in DELAYS:
        dates, p, _m, w, condition, targets, rejected = outputs(
            trace, accounts, records, h
        )
        saved[f"dates_{h}"] = dates
        saved[f"known_fraction_{h}"] = w
        table = {
            "eligible_days": len(records),
            "paired": len(dates),
            "omissions": rejected,
            "max_condition": condition.max(),
            "first_weight": w[0, 0],
            "second_weight": w[0, 1],
        }
        with patch.object(u, "METHODS", METHODS):
            for k, y in zip(
                ("proxy", "Dayflow"), targets.transpose(1, 0, 2), strict=True
            ):
                saved[f"errors_{k}_{h}"] = p - y[:, None, :]
                table[k] = panel(p, y, dates)
        tables[h] = table
        core = table["proxy"]
        print(
            h,
            len(dates),
            core["complete"]["issues"],
            {
                k: round(float(r["rms"]), 3)
                for k, r in core["all_available_by_lead"]["1"].items()
            },
            flush=True,
        )
    decisions = {k: assess(tables, k) for k in METHODS[4:]}
    print(decisions, flush=True)
    file = Path("short-errors.npz")
    np.savez_compressed(file, **saved)
    a.store(
        "short",
        {
            "identity": a.sha(lock),
            "error_sha256": a.sha(file),
            "methods": METHODS,
            "provisional_site": provisional.DUTCH,
            "kernel_test": accepted,
            "delays_h": DELAYS,
            "old_target_reproduced_m3s": difference,
            "scores": tables,
            "decisions": decisions,
        },
    )


if __name__ == "__main__":
    main()
