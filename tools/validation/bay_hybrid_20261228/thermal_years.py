"""Prequential two-week thermal forecasts, using measurements through issue only."""

import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import summer

from thermal_guard import plateau
from thermal_memory import DAY, HERE, H, inputs, put, sun
from thermal_recovery import differences, matured, repair
from thermal_scores import collect, evaluate

EXTRA = (
    "guard",
    "clock",
    "bias",
    "common",
    "sequential",
    "short",
    "regional",
    "transient",
    "local",
)
METHODS = (*sun.METHODS, *EXTRA)


def set_year(year):
    start = datetime(year, 7, 1, 8, tzinfo=UTC)
    last = datetime(year, 11, 19, 8, tzinfo=UTC)
    sun.START = int(start.timestamp())
    sun.LAST = int(last.timestamp())
    sun.ISSUES = np.arange(sun.START, sun.LAST + 1, DAY)
    sun.DAY0 = sun.START - 910 * DAY
    summer.MONTH = np.array(
        [datetime.fromtimestamp(int(t), UTC).month for t in sun.ISSUES]
    )


def temperature_changes(a, t, fit, light):
    """Prior increments after removal of a stationary seasonal response."""
    if fit is None:
        return np.full(56, np.nan)
    recent = a[(a[:, 0] <= t) & (a[:, 0] > t - 57 * DAY)]
    bins = 56 - ((t - recent[:, 0]) // DAY).astype(int)
    count = np.bincount(bins, minlength=57)
    y = np.bincount(bins, weights=recent[:, 1], minlength=57) / np.maximum(1, count)
    y[count < 18] = np.nan
    i = int((t - sun.DAY0) // DAY)
    j = sun.TAU.index(fit[0]["tau"])
    return np.diff(y - fit[0]["gain"] * light[i - 57 : i, j])


def tendency(changes):
    if not np.isfinite(changes[-1]):
        return 0.0
    good = np.isfinite(changes[:-1]) & np.isfinite(changes[1:])
    x, y = changes[:-1][good], changes[1:][good]
    if len(x) < 30 or x @ x <= 1.0e-12:
        return 0.0
    return float(np.clip((x @ y) / (x @ x), 0.0, 1.0) * changes[-1])


def common(x, y):
    return np.sign(x) * min(abs(x), abs(y)) if x * y > 0 else 0.0


def predictions(prior, t, i, role, solar, learned, independent):
    names = list(prior)
    assert all((v[:, 0] <= t).all() for v in prior.values())
    fits = {s: sun.coefficients(a, t, solar) for s, a in prior.items()}
    pool = {s: fits[s] for s in role["interior"]}
    history = {s: temperature_changes(a, t, fits[s], solar) for s, a in prior.items()}
    alerts = {}
    result = np.full((len(names), 336, len(METHODS)), np.nan)
    day = sun.HOURS / 24.0
    for j, s in enumerate(names):
        data = prior[s]
        base = sun.predict(data, t, s, pool)
        if base is None:
            continue
        peer = np.stack([history[k] for k in role["interior"] if k != s])
        ok = np.isfinite(peer).sum(0) >= 3
        mix = np.full(56, np.nan)
        mix[ok] = np.nanmedian(peer[:, ok], axis=0)
        weather = tendency(mix) * np.minimum(day, 1.0)
        local = tendency(history[s]) * np.minimum(day, 1.0)
        prev = plateau(data, t)
        hourly = differences(data, t)[1]
        offset = matured(i, learned[:, j])
        residual = matured(i, independent[:, j])
        f = result[j]
        f[:, :5] = base
        f[:, 5:] = base[:, 4, None]
        if prev is not None and sum(prev[:, 0] > prev[-1, 0] - DAY) >= 18:
            f[:, 5:] = repair(prev, t, base, None)[:, 1, None]
            alerts[s] = int(prev[-1, 0])
        else:
            f[:, 6] += hourly
            f[:, 7] += offset
            f[:, 8] += common(hourly, offset)
            f[:, 9] += hourly + residual
            f[:, 10] += hourly * np.maximum(0.0, 1.0 - day)
            f[:, 11] += weather
            f[:, 12] += weather * np.exp(-np.maximum(0.0, day - 1.0))
            f[:, 13] += local
        assert np.isfinite(f).all()
    return result, alerts


def run(year):
    groups, raw = inputs()
    if year != 2026:
        with np.load(HERE / f"weather-{year}.npz") as z:
            raw = {s: z[s] for s in raw}
    set_year(year)
    names = list(raw)
    table = {s: dict(v[:, :2]) for s, v in raw.items()}
    solar = sun.solar()
    events = {}
    n = len(sun.ISSUES)
    out = np.full((n, len(names), 14, 24, len(METHODS)), np.nan)
    obs = np.full(out.shape[:-1], np.nan)
    learned = np.full((n, len(names)), np.nan)
    independent = learned.copy()
    audit = {}
    for i, t in enumerate(sun.ISSUES):
        t = int(t)
        prior = {s: a[a[:, 0] <= t] for s, a in raw.items()}
        current, alerts = predictions(prior, t, i, groups, solar, learned, independent)
        if alerts:
            events[str(i)] = alerts
        if i % 14 == 0:
            poison = {s: a.copy() for s, a in raw.items()}
            for a in poison.values():
                a[a[:, 0] > t, 1] = 1e6
            l, r = learned.copy(), independent.copy()
            l[i:], r[i:] = 1.0e5, -1.0e5
            again = predictions(
                {s: a[a[:, 0] <= t] for s, a in poison.items()},
                t,
                i,
                groups,
                solar,
                l,
                r,
            )[0]
            np.testing.assert_array_equal(current, again)
        audit[str(i)] = max([int(a[-1, 0]) for a in prior.values() if len(a)])
        for j, s in enumerate(names):
            if not np.isfinite(current[j, 0, 0]):
                continue
            pred = out[i, j] = current[j].reshape(14, 24, -1)
            y = np.array([table[s].get(u, np.nan) for u in t + H * sun.HOURS]).reshape(
                14, 24
            )
            good = np.isfinite(y).sum(1) >= 18
            y[~good] = np.nan
            obs[i, j] = y
            if good[0]:
                # Row i enters training no earlier than issue i+1.
                learned[i, j] = np.nanmean(pred[0, :, 4] - y[0])
                independent[i, j] = np.nanmean(pred[0, :, 6] - y[0])
    if year == 2026:
        with np.load(Path(os.environ["RESEARCH"]) / "build/heat.npz") as z:
            np.testing.assert_array_equal(obs, z["truth"])
            np.testing.assert_array_equal(
                out[:, :, :, :, :5], z["pred"][:, :, :, :, :5]
            )
    np.savez_compressed(
        Path(os.environ["RESEARCH"]) / f"build/transfer-{year}.npz",
        obs=obs,
        forecast=out,
        names=names,
    )
    score, flags = collect(
        names,
        groups,
        obs,
        out,
        METHODS,
        json.loads((sun.HERE / "summer.json").read_text()) if year == 2026 else None,
    )
    details = evaluate(score, flags, METHODS)
    for group, sites in groups.items():
        for method in EXTRA:
            gain = {}
            for site in sites:
                if not score[group]["sites"][site]:
                    continue
                d = score[group]["sites"][site]["all"]
                gain[site] = d["days"] * (
                    d["daily"]["guard"]["rms"] ** 2 - d["daily"][method]["rms"] ** 2
                )
            hi = max(gain, key=lambda k: abs(gain[k]))
            details[method][group].update(
                sse_gain_over_guard=gain,
                largest=hi,
                sse_without=sum(gain.values()) - gain[hi],
            )
    support = {
        s: int(np.isfinite(out[:, j, 0, 0, 0]).sum()) for j, s in enumerate(names)
    }
    for group, sites in groups.items():
        print(
            group,
            score[group]["all"]["all"]["days"],
            "starts",
            [support[s] for s in sites],
        )
    put(f"transfer-{year}-scores.json", score)
    put(f"transfer-{year}-flags.json", flags)
    put(
        f"transfer-{year}-summary.json",
        {"summary": details, "events": events, "latest": audit, "starts": support},
    )
    print(year, events)


if __name__ == "__main__":
    run(int(sys.argv[1]))
