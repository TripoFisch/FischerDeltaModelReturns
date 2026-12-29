"""Point-meter transfer on the exact acoustic instrument clock. No flux edits."""

from __future__ import annotations

import numpy as np
from collect_strait import METERS
from meter import DRIVERS, calendar
from orbit import fit_variant, harmonic
from score_strait import BANDS
from support_strait import CURRENT_FLOOD, civil, dump

from prism_levels import HOUR, LABEL, LEVELS, OLDER, STRAIT, transfers
from prism_modes import REF, STORE, VALID, registry, training

BINS = (*METERS, *[s + "_b2" for s in METERS[1:]])
ARMS = ("axis", "acceleration", "velocity", "full", "stage", "gauges")
BENCH = ("hold", "control", "mixed")


def vectors(s):
    b = np.deg2rad(CURRENT_FLOOD[s])
    return np.array([np.sin(b), np.cos(b)])


def feature_data(site, clock, solutions):
    # Both the 2022 fit and the predicted astronomical arguments are fixed
    # for the full replay. No measured test levels are inputs to this function.
    t, basis, _mean, coef, _ = training("2022")
    stations = registry()["parts"]["stations"]
    hours = np.unique(np.concatenate((clock - HOUR, clock, clock + HOUR)))
    earlier, center, later = [
        np.searchsorted(hours, clock + i * HOUR) for i in (-1, 0, 1)
    ]
    assert np.array_equal(hours[center], clock)
    z = harmonic(hours, basis, stations[REF]["lat"]) * coef[None, :]
    raw = {}
    j = VALID.index(site)
    for name, v in solutions.items():
        assert v["supported"][j]
        raw[name] = (z @ v["velocity"][:, j]).real
    uv = raw["parts"]

    def rate(v):
        return (v[later] - v[earlier]) / 2

    direct = uv[center]
    change = rate(uv)
    stage = (z @ solutions["parts"]["level"][:, j]).real
    direct_axis = direct @ vectors(site)
    columns = {
        "axis": direct_axis[:, None],
        "acceleration": np.column_stack([direct_axis, change @ vectors(site)]),
        "velocity": direct,
        "full": np.column_stack([direct, change]),
        "stage": np.column_stack([stage[center], rate(stage)]),
    }
    older = np.load(OLDER / "fit-inputs.npz")
    gauges = []
    for code in DRIVERS[site]:
        lat = stations[code]["lat"]
        level = older["obs"][:, LEVELS.index(code)]
        (mu, amp), _ = fit_variant(harmonic(t, basis, lat), np.isfinite(level), level)
        x = (harmonic(hours, basis, lat) @ amp).real + mu
        gauges.extend([x[center], rate(x)])
    columns["gauges"] = np.column_stack(gauges)
    return {k: v[center] for k, v in raw.items()}, columns


def solve(x, history, y_at_history, future):
    # The target clock sets the design rows only. No target measurements
    # are accepted by the regression.
    xx = np.column_stack([np.ones(len(x)), x])
    a, _, rank, sv = np.linalg.lstsq(xx[history], y_at_history, rcond=1e-10)
    if rank < xx.shape[1] or sv[0] / sv[-1] > 1e6:
        return None, None
    return xx[future] @ a, float(sv[0] / sv[-1])


def issue(clock, data, now, gap):
    last = now - gap * HOUR
    ready = (clock <= last) & np.isfinite(data).all(1)
    rec = np.flatnonzero(ready & (clock > last - 72 * HOUR))
    total = np.flatnonzero(ready & (clock > last - 35 * 24 * HOUR))
    target = np.flatnonzero((clock > now) & (clock <= now + 336 * HOUR))
    slot = (clock[target] - now - 1) // HOUR
    assert len(np.unique(slot)) == len(slot)
    if len(rec):
        assert clock[rec[-1]] < now
    return rec, total, target, slot


def predictor(source, dates, station, gap, raw, columns, case):
    n = len(dates)
    t = source[:, 0].astype(np.int64)
    y = source[:, 1:3]
    result = {
        k: np.full((n, 336, 2), np.nan)
        for k in ("observed", "published", *BENCH, *raw, *columns)
    }
    depth = np.zeros((n, 336), dtype=bool)
    archive = STRAIT / f"{station}-{case}-{gap}.npz"
    old = dict(np.load(archive)) if archive.exists() else None
    audit = []
    for i, now in enumerate(dates):
        history, previous, target, b = issue(t, y, now, gap)
        result["observed"][i, b] = y[target]
        result["published"][i, b] = source[target, 3:5]
        depth[i, b] = source[target, 5] == 1
        note = {
            "day": civil(now),
            "h72": len(history),
            "h35d": len(previous),
            "last": civil(t[history[-1]]) if len(history) else None,
            "targets": len(target),
        }
        audit.append(note)
        for name, a in raw.items():
            result[name][i, b] = a[target]
        usable = (
            len(target) > 0 and len(previous) >= 0.60 * 35 * 24 and len(history) >= 36
        )
        if old is not None:
            assert (now in old["t"]) == usable
        else:
            assert not usable
        if len(history):
            result["hold"][i, b] = y[history[-1]]
        if usable:
            idx = np.searchsorted(old["t"], now)
            np.testing.assert_array_equal(old["indices"][idx, b], target)
            for name in ("observed", "hold", "published"):
                np.testing.assert_allclose(
                    result[name][i], old[name][idx], atol=0, rtol=0
                )
            for name in ("control", "mixed"):
                result[name][i] = old[name][idx]
        if len(history) < 58 or not len(target):
            continue
        condition = {}
        for name, x in columns.items():
            p, number = solve(x, history, y[history], target)
            if p is not None:
                result[name][i, b] = p
            condition[name] = number
        note["conditions"] = condition
    return result, depth, audit


def score(y, models, axis, vertical=None):
    result = {}
    for label, (a, b) in BANDS.items():
        k = slice(a - 1, b)
        actual = y[:, k]
        ok = np.isfinite(actual).all(2)
        for pred in models.values():
            ok &= np.isfinite(pred[:, k]).all(2)
        if vertical is not None:
            ok &= vertical[:, k]
        ok &= (ok.sum(1) >= 0.70 * (b - a + 1))[:, None]
        count = ok.sum(1)
        n = int(np.count_nonzero(count))
        row = {"starts": n, "pairs": int(count.sum())}
        result[label] = row
        if label == "whole":
            row["by_launch"] = count.tolist()
        if n < 4:
            continue
        obs = actual[ok]
        flood = obs @ axis
        active = abs(flood) > 0.1
        row["active"] = int(active.sum())
        out = {}
        for name, pred in models.items():
            v = pred[:, k][ok]
            e = v - obs
            rmse = float(np.sqrt(np.mean((e * e).sum(1))))
            along = e @ axis
            opposite = (v @ axis) * flood <= 0
            out[name] = {
                "rmse": rmse,
                "mae": float(np.linalg.norm(e, axis=1).mean()),
                "flood_bias": float(along.mean()),
                "wrong": int(np.sum(opposite & active)),
                "wrong_rate": float(np.mean(opposite[active]))
                if active.any()
                else None,
            }
        row["models"] = out
    return result


def summary(trial, baseline, panels):
    nominal = panels["history"]
    if any("models" not in row for row in nominal.values()):
        return {"eligible": False}
    changes = {}
    for name, row in nominal.items():
        pred = row["models"][trial]
        ref = row["models"][baseline]
        changes[name] = pred["rmse"] / ref["rmse"] - 1
    a = nominal["whole"]["models"]
    direction = a[trial]["wrong"] - a[baseline]["wrong"]
    sensitivities = {}
    for key in ("early", "spaced"):
        v = panels[key]["whole"]
        if "models" in v:
            p = v["models"]
            sensitivities[key] = p[trial]["rmse"] / p[baseline]["rmse"] - 1
    passing = bool(
        max(changes[k] for k in ("whole", "week2")) <= -0.01
        and direction <= 0
        and max(changes[k] for k in ("short", "day14")) <= 0
        and "early" in sensitivities
        and all(x < 0 for x in sensitivities.values())
    )
    return {
        "eligible": True,
        "changes": changes,
        "wrong_change": direction,
        "sensitivities": sensitivities,
        "passes": passing,
    }


def process(year, location, source, solutions, features=None):
    site = location.split("_")[0]
    sample = LABEL[year]
    u = vectors(site)
    dates = calendar(sample)
    t = source[:, 0].astype(np.int64)
    raw, columns = (
        features if features is not None else feature_data(site, t, solutions)
    )
    result = {
        "location": location,
        "times": len(t),
        "sample_start": civil(t[0]),
        "sample_end": civil(t[-1]),
    }
    for gap in (1, 5):
        pred, depth, info = predictor(
            source, dates, location, gap, raw, columns, sample
        )
        result[str(gap)] = {"audit": info}
        y = pred.pop("observed")
        proposals = {k: v for k, v in pred.items() if k != "published"}
        whole = score(y, proposals, u)
        if gap != 1:
            result["early"] = whole
            continue
        result["history"] = whole
        result["matched"] = score(y, pred, u)
        result["vertical"] = score(y, pred, u, depth)
        result["spaced"] = score(y[::5], {k: v[::5] for k, v in proposals.items()}, u)
        result["short_record"] = score(
            y, {k: pred[k] for k in (*columns, "parts", "hold")}, u
        )
        result["no_history"] = score(y, {k: pred[k] for k in raw}, u)
        result["raw_published"] = score(y, {k: pred[k] for k in (*raw, "published")}, u)
        np.savez_compressed(
            STORE / f"observed-{year}-{location}.npz",
            dates=dates,
            observed=y,
            vertical=depth,
            **pred,
        )
    result["decisions"] = {k: summary(k, "mixed", result) for k in (*raw, *columns)}
    return result


def main():
    solutions = transfers("2022")
    for year in (2023, 2024):
        source = np.load(OLDER / f"{LABEL[year]}-inputs.npz")
        for loc in BINS:
            series = source[loc]
            if len(series):
                result = process(year, loc, series, solutions)
                dump(f"vector-{year}-{loc}", result)
                v = result["history"]["whole"]
                print(
                    year,
                    loc,
                    v["starts"],
                    v["pairs"],
                    {
                        k: round(100 * v["models"][k]["rmse"], 2)
                        for k in ("control", "mixed", "parts", "heavy", *ARMS)
                    }
                    if "models" in v
                    else {},
                    flush=True,
                )


def test_minute():
    now = 100000000
    t = now + np.arange(-900, 337) * 3600 + 300
    y = np.ones((len(t), 2))
    h, prior, target, b = issue(t, y, now, 1)
    assert len(h) == 72 and len(prior) == 840 and t[h[-1]] == now - 6900
    assert t[target[0]] == now + 300 and t[target[-1]] == now + 335 * 3600 + 300
    np.testing.assert_equal(b, np.arange(336))


def test_history_only():
    x = np.arange(400.0)[:, None]
    y = np.column_stack([1 + x, 3 - x])
    history = np.arange(64)
    future = np.arange(64, 400)
    out, c = solve(x, history, y[history], future)
    np.testing.assert_allclose(out, y[future], atol=1e-9)
    assert c < 1e6


if __name__ == "__main__":
    main()
