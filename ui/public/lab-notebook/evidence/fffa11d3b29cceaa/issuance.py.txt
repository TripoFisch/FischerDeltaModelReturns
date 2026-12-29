"""Simulate stale daily outflow issues using only pre-cutoff labels."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import account as a
import numpy as np

import dto
import gauges as g
import provisional

METHODS = ("hold", "median3", "damped", "analogue")
YEARS = (2021, 2023, 2024)
DELAYS = (0, 2, 7)
N = 14
HORIZON = np.arange(1, N + 1)
DAY = a.DAY


def describe(y):
    assert y.shape[-1] == N and np.isfinite(y).all()
    scale = np.maximum(1.0, np.median(abs(y), axis=-1))
    return scale, y / np.expand_dims(scale, -1)


def predict(series, days, launch, delay):
    cutoff = launch - delay - 1
    history = series[: cutoff + 1]
    dates = days[: cutoff + 1]
    assert len(history) == cutoff + 1 and cutoff >= N - 1
    assert dates[-1] - dates[-N] == N - 1
    recent = history[-N:]
    final = recent[-1]
    last = recent[-5:]
    i, j = np.triu_indices(5, k=1)
    slope = np.median((last[j] - last[i]) / (j - i))
    elapsed = HORIZON + delay
    exponential = 2.0 * (1.0 - np.exp(-elapsed / 2.0))
    persistence = np.full(N, final)
    median = np.full(N, np.median(recent[-3:]))
    damped = final + slope * exponential

    # A past training example must end before the current 14-day history.
    end = np.arange(N - 1, cutoff - N - elapsed[-1] + 1)
    ok = dates[end + elapsed[-1]] - dates[end - N + 1] == elapsed[-1] + N - 1
    end = end[ok]
    if len(end) < 9:
        analogue = persistence.copy()
        latest = -1
    else:
        x = history[end[:, None] + np.arange(1 - N, 1)[None, :]]
        scale, shape = describe(x)
        magnitude, profile = describe(recent)
        delta = shape - profile
        distance = (delta**2).mean(axis=1) + (
            (scale - magnitude) / (scale + magnitude)
        ) ** 2
        select = np.argsort(distance, kind="stable")[:9]
        e = end[select]
        follow = history[e[:, None] + elapsed[None, :]]
        normalized = (follow - history[e, None]) / scale[select, None]
        analogue = final + magnitude * np.median(normalized, axis=0)
        latest = int(np.max(e) + elapsed[-1])
        assert latest < cutoff - N + 1
    forecast = np.stack([persistence, median, damped, analogue])
    assert np.isfinite(forecast).all()
    return forecast, cutoff, latest


def tests():
    y = np.full(355, -120.0)
    d = np.arange(len(y))
    for extra in DELAYS:
        out, cutoff, last = predict(y, d, 300, extra)
        assert (out == -120.0).all() and last < cutoff - N + 1
        assert cutoff == 300 - extra - 1
    x = np.linspace(-1.0, 1.0, 355)
    result = predict(x, d, 300, 2)[0]
    assert np.all(np.diff(result[2]) > 0)
    assert result[2, -1] < x[297] + 2.0 * (x[1] - x[0]) + 1.0e-10
    return True


def assemble():
    lock = Path("issuance.sha256")
    for line in lock.read_text().splitlines():
        sha, f = line.split("  ", 1)
        assert Path(f).name == f and a.sha(Path(f)) == sha
    data, report = dto.dto()
    assert (
        json.loads(json.dumps(report)) == dto.read(Path("comparison.json"))["receipts"]
    )
    ref = dto.water()
    dates = sorted(ref)
    assert dates == sorted(data)
    assert {d.year for d in dates} == set(YEARS)
    assert all(not status for _, status in data.values())
    days = np.array([d.toordinal() for d in dates])
    readings = np.array([data[d][0] for d in dates])
    primary = np.array([ref[d] for d in dates])
    assert np.isfinite(readings).all() and np.isfinite(primary).all()
    # Input barriers are identical even if the proxy has fewer scored windows.
    launches = np.array(
        [
            k
            for k in range(35, len(days) - N + 1)
            if dates[k].year == dates[k + N - 1].year
            and days[k + N - 1] - days[k - 35] == N + 34
        ]
    )
    return dates, days, readings, primary, launches


def simulate(days, readings, launches):
    checks = 0
    shape = (len(DELAYS), len(launches))
    output = np.zeros((*shape, len(METHODS), N))
    histories = np.zeros((*shape, 2), int)
    for i, delay in enumerate(DELAYS):
        for j, k in enumerate(launches):
            result, cutoff, latest = predict(readings, days, k, delay)
            if j % 31 == 0 or j == len(launches) - 1:
                changed = readings.copy()
                changed[cutoff + 1 :] = np.linspace(
                    -1.0e7, 1.0e7, len(readings) - cutoff - 1
                )
                test, a1, a2 = predict(changed, days, k, delay)
                assert np.array_equal(test, result) and a1 == cutoff and a2 == latest
                checks += 1
            assert days[k] - days[cutoff] == 1 + delay
            assert latest == -1 or days[latest] < days[cutoff] - 13
            output[i, j] = result
            histories[i, j] = (days[cutoff], days[latest] if latest != -1 else -1)
    return output, histories, checks


def support(dates):
    series, info = provisional.channel_stack()
    assert info == dto.read(Path("sensitivity.json"))["provisional"]
    pairs = g.profiles(
        series[:, 1].sum(axis=0), a.CLOCKS["fixed_pst"], *g.daily_controls()
    )
    previous = dto.read(Path("sensitivity.json"))["results"]["clean"]["fixed_pst"][
        "all_four"
    ]
    assert [str(k) for k in sorted(pairs)] == previous["dates"]
    return np.array([pairs[d][0] if d in pairs else np.nan for d in dates])


def compare(error, reference):
    absolute = abs(error)
    difference = absolute - absolute[:, 0:1]
    return {
        k: {
            "n": int(error[:, i].size),
            "bias": error[:, i].mean(),
            "mae": absolute[:, i].mean(),
            "rms": np.sqrt((error[:, i] ** 2).mean()),
            "signed_errors": int(
                (np.sign(error[:, i] + reference) != np.sign(reference)).sum()
            ),
            "wins": int((d < 0).sum()),
            "losses": int((d > 0).sum()),
            "ties": int((d == 0).sum()),
            "mean_win": -d[d < 0].mean() if np.any(d < 0) else None,
            "mean_loss": d[d > 0].mean() if np.any(d > 0) else None,
        }
        for i, k in enumerate(METHODS)
        for d in (difference[:, i],)
    }


def independent(days):
    out = []
    for i, k in enumerate(days):
        if not out or k - days[out[-1]] >= N:
            out.append(i)
    return np.array(out, dtype=int)


def uncertainty(error, days):
    # Keep all leads for one issue together. Preserve actual calendar gaps.
    mse = (error**2).mean(axis=2)
    parts = []
    for i in range(len(days)):
        if not parts or days[i] - days[i - 1] != 1 or len(parts[-1]) >= 28:
            parts.append([])
        parts[-1].append(i)
    sums = np.stack([mse[j].sum(axis=0) for j in parts])
    counts = np.array([len(j) for j in parts])
    rng = np.random.default_rng(20261229)
    weights = rng.multinomial(
        len(parts), np.full(len(parts), 1.0 / len(parts)), size=2000
    )
    split = sums - sums[:, 0:1]
    bands = (weights @ split) / (weights @ counts)[:, None]
    return {
        "blocks": counts.tolist(),
        "squared_error_difference": {
            k: np.quantile(bands[:, i], [0.025, 0.5, 0.975]).tolist()
            for i, k in enumerate(METHODS)
        },
    }


def summary(forecasts, target, dates, mask):
    take = np.flatnonzero(mask & np.isfinite(target).all(axis=1))
    result = {"issues": len(take)}
    if not len(take):
        return result
    days = dates[take]
    truth = target[take]
    e = forecasts[take] - truth[:, None, :]
    separate = independent(days)
    result.update(
        first=str(date.fromordinal(int(days[0]))),
        last=str(date.fromordinal(int(days[-1]))),
        all=compare(e, truth),
        mean_14d=compare(e.mean(axis=2), truth.mean(axis=1)),
        disjoint=compare(e[separate], truth[separate]),
        disjoint_issues=len(separate),
        leads={str(i + 1): compare(e[:, :, i], truth[:, i]) for i in range(N)},
        blocks=uncertainty(e, days),
    )
    return result


def qualify(targets, k):
    day = targets["Dayflow"]

    def delta(summary, metric="rms", panel="all"):
        stats = summary[panel]
        return stats[k][metric] / stats["hold"][metric] - 1

    main = day["2"]
    seasons = [delta(main[str(y)]) for y in YEARS]
    proxy = targets["four_provisional"]["2"]["all"]
    grades = {
        "pooled": delta(main["all"]) < 0 and delta(main["all"], "mae") < 0,
        "disjoint": delta(main["all"], panel="disjoint") < 0,
        "years": max(seasons) <= 0.02,
        "delay": max(delta(day[x]["all"]) for x in ("0", "7")) <= 0.05,
        "proxy": proxy["issues"] >= 28 and delta(proxy) <= 0.05,
    }
    return {
        "passed": bool(all(grades.values())),
        "grades": {a: bool(b) for a, b in grades.items()},
    }


def main():
    assert tests()
    dest = Path("outlook.json")
    assert not dest.exists()
    dates, days, readings, primary, launches = assemble()
    pred, history, checks = simulate(days, readings, launches)
    # The auxiliary target is deliberately retrieved after forecasts finish.
    proxy = support(dates)
    years = np.array([dates[i].year for i in launches])
    groups = {"all": years > 0, **{str(y): years == y for y in YEARS}}
    targets = {}
    keys = launches[:, None] + np.arange(N)[None, :]
    saved = {"launch_ordinal": days[launches], "limits_ordinal": history}
    for name, field in (
        ("Dayflow", primary),
        ("DTO", readings),
        ("four_provisional", proxy),
    ):
        truth = field[keys]
        saved[name] = pred - truth[None, :, None, :]
        targets[name] = {
            str(delay): {
                g: summary(pred[i], truth, days[launches], mask)
                for g, mask in groups.items()
            }
            for i, delay in enumerate(DELAYS)
        }
        main = targets[name]["2"]["all"]
        print(
            name,
            main["issues"],
            {k: round(v["rms"], 3) for k, v in main.get("all", {}).items()},
        )
    record = Path("outlook-errors.npz")
    np.savez_compressed(record, **saved)
    reports = {k: qualify(targets, k) for k in METHODS[1:]}
    print(reports, flush=True)
    a.store(
        "outlook",
        {
            "identity": a.sha(Path("issuance.sha256")),
            "error_sha256": a.sha(record),
            "methods": METHODS,
            "delays": DELAYS,
            "future_poison_checks": checks,
            "targets": targets,
            "fallback": {
                str(lag): {
                    year: int((history[j, mask, 1] == -1).sum())
                    for year, mask in groups.items()
                }
                for j, lag in enumerate(DELAYS)
            },
            "passes": reports,
        },
    )


if __name__ == "__main__":
    main()
