"""Repeat spring forecasts at earlier dates without fitting to the results."""

import numpy as np
from may_data import HERE, YEARS, starts, frozen, stamp, read, put
from spring_test import (
    inputs,
    load_year,
    sun,
    H,
    DAY,
    grade,
    predictions,
    lib,
    cycle,
    archive,
)
from extended_heat import historical
from air_response import air

METHODS = ("hold", "seasonal", "short", "smooth", "discount", "coherence", "memory")
LIMITS = ((9, 24), (11.9, 21.9))


def predict(model, prior, t, b, short, long, met, corr):
    # Independent calculation of the increment to the five-day heat input.
    # No field later than the day being interpolated can affect a forecast.
    suspect = not np.array_equal(b[:, 4], b[:, 5])

    def one(w):
        return lib.predict(
            *model,
            w,
            prior[:, :2],
            t,
            solar=b[:, 5],
            cycles=b[:, 2],
            suspect=suspect,
            replay=True,
        )

    ref = one(short)
    smooth = one(long)
    np.testing.assert_array_equal(ref[:120], smooth[:120])
    added = np.zeros((15, 4))
    _, heat = model
    correction = np.zeros((336, 4))
    recent = prior[prior[:, 0] > t - DAY]
    if (
        heat is not None
        and len(recent) >= 18
        and t - recent[-1, 0] <= 2 * H
        and not suspect
    ):
        z = met[1:] - lib.water._basis(t + (np.arange(14) + 0.5) * DAY) @ heat.air_curve
        alpha = heat.retention
        slower = z[4]
        for d in range(6, 15):
            trio = z[d - 3 : d]
            total = np.sum(abs(trio))
            signal = abs(trio.sum()) / total if total else 0
            slower = alpha * slower + (1 - alpha) * trio[-1]
            a = np.array(
                [trio.mean(), z[d - 1] * corr ** (d - 5), z[d - 1] * signal, slower]
            )
            added[d] = alpha * added[d - 1] + heat.gain * a
        lead = sun.HOURS / 24
        response = np.column_stack([np.interp(lead, np.arange(15), s) for s in added.T])
        correction = 0.5 * alpha ** lead[:, None] * response
    full = ref[:, None] + correction
    err = np.max(abs(full[:, 0] - smooth))
    assert err < 1e-9
    return np.column_stack([b[:, 0], one(None), ref, full]), err


def water_history(y):
    names, group, current, _, _ = load_year(y)
    history = {}
    # The existing archive ends December 4. Its last days before Dec 1
    # already supply the first few lookback days needed for May 26.
    prev = "climate-2022.npz" if y == 2023 else "weather-2023.npz"
    left = stamp(y - 1, 12, 1)
    with np.load(HERE / prev) as a, np.load(HERE / f"december-{y - 1}.npz") as december:
        for s, p in current.items():
            earlier = a[s]
            history[s] = np.vstack(
                (
                    earlier[
                        (earlier[:, 0] < left)
                        & (earlier[:, 0] > starts(y)[0] - 180 * DAY)
                    ],
                    december[s],
                    p,
                )
            )
            assert np.all(np.diff(history[s][:, 0]) > 0)
    return names, group, history


def indicators(x):
    report = {}
    for lo, hi in LIMITS:
        for uncertainty in (0, 0.5):
            y = x[..., 0]
            use = np.isfinite(y)
            assert np.array_equal(use, np.all(np.isfinite(x), axis=-1))
            if uncertainty:
                use &= (abs(y - lo) > uncertainty) & (abs(y - hi) > uncertainty)
            out = (x[use] < lo) | (x[use] > hi)
            event = out[:, 0]
            data = {"days": len(event), "events": int(event.sum())}
            for j, name in enumerate(METHODS):
                alarm = out[:, j + 1]
                data[name] = dict(
                    miss=int((~alarm & event).sum()), false=int((alarm & ~event).sum())
                )
            report[f"{lo}-{hi}-{uncertainty}"] = data
    return report


def trial(y):
    raw = read(f"may-air-{y}.json")
    names, group, history = water_history(y)
    clocks = starts(y)
    assert clocks[-1] + 14 * DAY < sun.START
    sun.START = clocks[0]
    sun.LAST = clocks[-1]
    sun.DAY0 = sun.START - 910 * DAY
    sun.ISSUES = np.array(clocks)
    light = sun.solar()
    table = {s: dict(v[:, :2]) for s, v in history.items()}
    issued = np.full((len(clocks), len(names)), np.nan)
    residual = np.full((*issued.shape, 14, len(METHODS)), np.nan)
    daily = np.full((*issued.shape, 14, len(METHODS) + 1), np.nan)
    models = inputs()
    corr = historical()
    assert corr == read("weather-fortnight.json")["correlation"]
    deviations = []
    for i, t in enumerate(clocks):
        if not raw[archive.date(t)]["complete"]:
            continue
        short, long = cycle(t, raw)
        met = air(t, raw)
        past = {s: v[v[:, 0] <= t] for s, v in history.items()}
        b, _ = predictions(past, t, i, group, light, issued, issued.copy())
        for j, s in enumerate(names):
            if not np.isfinite(b[j, 0, 0]):
                continue
            q, err = predict(models[s], past[s], t, b[j], short, long, met, corr)
            deviations.append(err)
            assert np.isfinite(q).all()
            z = np.array([table[s].get(r, np.nan) for r in t + sun.HOURS * H]).reshape(
                14, 24
            )
            n = np.isfinite(z).sum(1)
            ok = n >= 18
            f = q.reshape(14, 24, -1)
            residual[i, j, ok] = np.nansum(f - z[:, :, None], axis=1)[ok] / n[ok, None]
            daily[i, j, ok, 0] = np.nanmean(z[ok], axis=1)
            daily[i, j, ok, 1:] = f[ok].mean(1)
    np.savez_compressed(
        HERE / f"may-predictions-{y}.npz",
        residual=residual,
        daily=daily,
        names=names,
        methods=METHODS,
        starts=clocks,
    )
    support = sum(x["complete"] for x in raw.values())
    assert len(raw) == len(clocks)
    result = dict(
        origins=support, matched=len(deviations), maximum=max(deviations), groups={}
    )
    for k, sites in group.items():
        ix = [names.index(s) for s in sites]
        arr = residual[:, ix]
        mask = np.isfinite(arr[..., 0])
        assert np.array_equal(mask, np.isfinite(daily[:, ix][..., 0]))
        counts = mask.sum(axis=(0, 2))
        ok = min(counts) > 0 and mask.mean() >= 0.8 and support >= 20
        g = result["groups"][k] = dict(
            n=mask.sum(),
            possible=mask.size,
            counts=dict(zip(sites, counts, strict=True)),
            eligible=bool(ok),
            indicators=indicators(daily[:, ix]),
            variants={},
        )
        for j, name in enumerate(METHODS[3:], 3):
            # spring_test.grade uses the fourth position for the trial.
            scored = grade(arr[:, :, :, [0, 1, 2, j]], sites)
            for what in ("scores", "sites"):
                for row in scored[what].values():
                    if row is not None:
                        row[name] = row.pop("smooth")
            g["variants"][name] = scored
            print(
                y,
                k,
                name,
                mask.sum(),
                ok,
                [round(v[name]["rmse"], 5) for v in scored["scores"].values()],
                [c["safe"] for c in scored["checks"].values()],
            )
    return result


if __name__ == "__main__":
    assert frozen() == read("may-checked.json")
    put("may-results.json", {str(y): trial(y) for y in YEARS})
