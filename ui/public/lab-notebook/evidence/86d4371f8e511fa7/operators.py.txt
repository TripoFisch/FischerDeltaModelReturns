"""Fit a measurement relationship strictly before issue, retaining the raw hydraulic forecast."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from forecast_strait import HOUR, STORE
from meter import solve
from pier import AXIS, LEVEL, LOCAL, inputs
from response import DAYS, DOMAINS, ROUTES
from score_strait import BANDS, evaluate
from support_strait import dump, timestamp


def projection(x, v, a, z, kind):
    cols = [np.ones(len(v)), v]
    if kind in ("rate", "sides", "area"):
        cols.append(a)
    if kind == "sides":
        cols.append(abs(v))
    if kind == "area":
        cols.append(v * z)
    return np.column_stack(cols)


def train_apply(x, y, keep, future, report):
    # Transform predictors using the earlier history alone.
    past = x[keep].copy()
    scale = past.std(0)
    scale[0] = 1
    if not np.all(scale > 1e-8):
        raise ValueError("no variable support")
    mu = past.mean(0)
    mu[0] = 0
    weights, _, rank, s = np.linalg.lstsq((past - mu) / scale, y[keep], rcond=None)
    if rank < past.shape[1] or s[0] / s[-1] > 10000:
        raise ValueError("singular observation operator")
    report.update(
        coefficients=weights.tolist(),
        mean=mu.tolist(),
        scale=scale.tolist(),
        condition=float(s[0] / s[-1]),
    )
    return (x[future] - mu) / scale @ weights


def stage_case(t, y, h, previous, target, report):
    earlier = h[previous]
    valid = np.isfinite(y)
    assert len(earlier) == 72
    estimates = {"raw": h[target]}
    offsets = np.nansum(y - earlier, axis=0) / np.maximum(valid.sum(0), 1)
    if np.any(valid.sum(0) < 58):
        for k in ("bias", "shared", "rate"):
            estimates[k] = np.full_like(estimates["raw"], np.nan)
        return estimates
    estimates["bias"] = estimates["raw"] + offsets
    estimates["shared"] = estimates["raw"] + offsets.mean()
    result = []
    for j in range(2):
        x = np.column_stack((np.ones(len(t)), h[:, j], np.gradient(h[:, j], t)))
        record = {}
        try:
            fit = train_apply(
                x,
                np.pad(y[:, j], (0, len(t) - len(y)), constant_values=np.nan),
                previous[valid[:, j]],
                target,
                record,
            )
        except ValueError as e:
            record["failed"] = str(e)
            fit = np.full(len(target), np.nan)
        report[str(j)] = record
        result.append(fit)
    estimates["rate"] = np.column_stack(result)
    return estimates


def current_case(h, meter, issue, idx, slots, hours, delay, report):
    last = issue - delay * HOUR
    history = (
        (meter["t"] > last - 72 * HOUR)
        & (meter["t"] <= last)
        & np.isfinite(meter["observed"]).all(1)
    )
    past = np.flatnonzero(history)
    report["support"] = len(past)
    window = np.r_[past, idx]
    t = (meter["t"][window] - issue) / HOUR
    assert np.all(t > -80) and np.all(t <= hours)
    xt = np.arange(-80 * 4, hours * 4 + 1) / 4
    sample = np.interp(t, xt, h[:, 2])
    derivative = np.interp(t, xt, np.gradient(h[:, 2], xt))
    local = np.interp(t, xt, h[:, 0])
    y = meter["observed"][window] @ AXIS
    keep = np.arange(len(past))
    future = np.arange(len(past), len(window))
    out = {}
    for kind in ("raw", "gain", "rate", "sides", "area"):
        gridded = np.full((hours, 1), np.nan)
        if kind == "raw":
            gridded[slots, 0] = sample[future]
        elif len(past) >= 58:
            design = projection(t, sample, derivative, local, kind)
            stats = {}
            try:
                corrected = train_apply(design, y, keep, future, stats)
                gridded[slots, 0] = corrected
            except ValueError as e:
                stats["failed"] = str(e)
            report[kind] = stats
        out[kind] = gridded
    return out


def build(day, report):
    issue = timestamp(day) + 9 * HOUR
    sample = "develop" if day.startswith("2023") else "transfer"
    data, tide, meter = inputs(sample)
    records = np.load(STORE / f"response-{day}.npz")
    hours = 336 if day in DAYS else 48
    j = int(np.searchsorted(data["t"], issue))
    previous = np.arange(j - 72, j)
    target = j + np.arange(1, hours + 1)
    y = data["obs"][:, -2:]
    supported = np.isfinite(y[previous]).sum(axis=0)
    stage = {"obs": y[target], "published": data["external"][target, -2:]}
    delta = np.nansum(y[previous] - tide[previous], axis=0) / np.maximum(supported, 1)
    stage["local"] = tide[target] + np.where(supported >= 58, delta, np.nan)
    if hours == 48:
        archive = np.load("forecasts.npz")
        stage["sfbofs"] = archive["stage"][
            np.flatnonzero(archive["issues"] == issue).item(), 1:, -2:
        ]
    ix = np.flatnonzero((meter["t"] > issue) & (meter["t"] <= issue + hours * HOUR))
    slots = (meter["t"][ix] - issue - 1) // HOUR
    assert len(np.unique(slots)) == len(ix)
    velocity = {}
    for k in ("observed", "published"):
        dest = "obs" if k == "observed" else k
        velocity[dest] = np.full((hours, 1), np.nan)
        velocity[dest][slots, 0] = meter[k][ix] @ AXIS
    for lag in (1, 5):
        reference = solve(meter, issue, lag)
        m = np.full((hours, 1), np.nan)
        if reference:
            forecast, _, index = reference
            np.testing.assert_array_equal(index[slots], ix)
            m = (forecast["mixed"][:hours] @ AXIS)[:, None]
        velocity["meter" + str(lag)] = m
    report[day] = {
        "observed_hours": supported.tolist(),
        "meter_hours": len(ix),
        "fits": {},
    }
    times = np.arange(-72, hours + 1)
    for name in DOMAINS if hours == 336 else ROUTES:
        if name not in records:
            raise RuntimeError(f"{day} missing route {name}")
        trace = records[name]
        past = np.arange(72)
        future = np.arange(73, 73 + hours)
        level = trace[32::4, :2] + LEVEL - LOCAL
        assert len(level) == len(times) and times[71] == -1
        detail = {"stage": {}, "1": {}, "5": {}}
        report[day]["fits"][name] = detail
        result = stage_case(times, y[previous], level, past, future, detail["stage"])
        stage.update({name + "_" + k: v for k, v in result.items()})
        for lag in (1, 5):
            flow = current_case(
                trace, meter, issue, ix, slots, hours, lag, detail[str(lag)]
            )
            velocity.update({name + "_" + k + str(lag): v for k, v in flow.items()})
    return {"water": stage, "velocity": velocity}


def paired(block, days, series, tag, velocity=False):
    clock = [block[d][series] for d in days]
    archive = tag == "archive"
    names = [k for k in clock[0] if k != "obs"]
    bands = {"short": (1, 48)} if archive else BANDS
    stations = ["pier"] if velocity else ["Martinez", "Port Chicago"]
    out = {}
    groups = (
        (("meters", False), ("matched", True))
        if velocity
        else (("levels", False), ("head", False))
    )
    for title, calibrated in groups:
        if title == "head":
            names = [k for k in names if k != "sfbofs"]
            stations = ["head"]
        keys = [k for k in names if (calibrated or not k.startswith("meter"))]
        group = {}
        for band, (lo, hi) in bands.items():
            use = slice(lo - 1, hi)
            y = np.stack([s["obs"][use] for s in clock])
            p = {k: np.stack([s[k][use] for s in clock]) for k in keys}
            if title == "head":

                def grad(v):
                    return (v + LOCAL) @ np.array([1.0, -1.0])[:, None]

                y = grad(y)
                p = {k: grad(v) for k, v in p.items()}
            required = (0.7 if velocity else 0.9) * (hi - lo + 1)
            if archive and not velocity:
                required = 40
            mask = np.isfinite(y)
            for v in p.values():
                mask &= np.isfinite(v)
            mask &= mask.all(axis=2)[:, :, None]
            mask &= (mask.sum(axis=1) >= required)[:, None]
            total = mask.sum(axis=1)
            if not np.all(total.sum(axis=0) > 0):
                group[band] = {"missing": True}
                continue
            scores = evaluate(np.where(mask, y, np.nan), p, required, stations)
            scores["by_launch"] = total.tolist()
            for k, v in p.items():
                s = scores["models"][k]
                if k == "sfbofs":
                    scores["models"][k] = {
                        "shape": s["shape"],
                        "equal_shape": s["equal_shape"],
                    }
                    continue
                if velocity:
                    active = mask & (abs(y) > 0.1)
                    s["active"] = int(active.sum())
                    s["wrong"] = (
                        float((v[active] * y[active] <= 0).mean())
                        if active.any()
                        else None
                    )
                if band == "whole":
                    squared = np.where(mask, (v - y) ** 2, 0).sum(axis=1)
                    left = total.sum(0) - total
                    deletion = np.sqrt(
                        np.maximum(0, squared.sum(0) - squared) / np.maximum(1, left)
                    ).mean(1)
                    s["omit_one"] = [
                        w if enough else None
                        for w, enough in zip(deletion, (left > 0).all(1))
                    ]
            group[band] = scores
        if not archive:
            group["decisions"] = decide(group, velocity)
        out[title] = group
    return out


def decide(report, velocity):
    results = {}
    if any("models" not in report[k] for k in BANDS):
        return {"missing": True}
    for candidate in report["whole"]["models"]:
        if "_" not in candidate:
            continue
        route, method = candidate.split("_")
        suffix = method[-1] if velocity else ""
        term = method[:-1] if velocity else method
        refs = []
        if term == "raw":
            if route.startswith("deep"):
                refs.append("both" + route[4:] + "_raw" + suffix)
            if route != "extended":
                refs.append("extended_raw" + suffix)
        else:
            refs.append(route + "_raw" + suffix)
            if term != "bias" and not velocity:
                refs.append(route + "_bias")
            if velocity and term != "gain":
                refs.append(route + "_gain" + suffix)
            if velocity and "meter" + suffix in report["whole"]["models"]:
                refs.append("meter" + suffix)
        for ref in refs:
            changes = {}
            worst = -1
            eligible = True
            for b, q in report.items():
                c = q["models"][ref]
                v = q["models"][candidate]
                eligible &= min(q["complete"]) >= 4
                changes[b] = v["equal_rmse"] / c["equal_rmse"] - 1
                worst = max(worst, max(np.array(v["rmse"]) / np.array(c["rmse"]) - 1))
            wc = report["whole"]["models"][ref]
            wv = report["whole"]["models"][candidate]
            dates = [
                v - c
                for v, c in zip(wv["omit_one"], wc["omit_one"])
                if v is not None and c is not None
            ]
            passed = (
                eligible
                and max(changes[k] for k in ("whole", "week2")) <= -0.01
                and max(changes[k] for k in ("short", "day14")) <= 0
            )
            if velocity:
                passed &= (
                    wv["wrong"] is not None
                    and wc["wrong"] is not None
                    and wv["wrong"] <= wc["wrong"]
                )
            else:
                passed &= worst <= 0.05 and len(dates) > 0 and max(dates) < 0
            results[candidate + "__" + ref] = {
                "passes": bool(passed),
                "qualified": eligible,
                "worst": worst,
                "deltas": changes,
                "worst_deletion": max(dates) if dates else None,
            }
    return results


def run():
    dates = list(json.loads(Path("response-audit.json").read_bytes()))
    audit = {}
    records = {day: build(day, audit) for day in dates}
    dump("operators-audit", audit)
    for label in ("2023", "2024", "archive"):
        days = sorted(
            d
            for d in dates
            if ("archive" if d.startswith("202412") else d[:4]) == label
        )
        scores = {"days": days}
        for k in ("water", "velocity"):
            scores.update(paired(records, days, k, label, k == "velocity"))
            trace = {
                var: np.stack([records[d][k][var] for d in days])
                for var in records[days[0]][k]
            }
            np.savez_compressed(
                STORE / f"operators-{label}-{k}.npz", dates=np.array(days), **trace
            )
        dump("operators-" + label, scores)
        target = "short" if label == "archive" else "whole"
        for k in ("levels", "meters"):
            q = scores[k][target]
            print(
                label,
                k,
                q.get("complete"),
                {
                    name: round(
                        float(
                            100
                            * v[
                                "equal_shape"
                                if label == "archive" and k == "levels"
                                else "equal_rmse"
                            ]
                        ),
                        2,
                    )
                    for name, v in q.get("models", {}).items()
                    if name.startswith("deep_")
                    or name in ("published", "sfbofs", "local")
                },
            )


def test_no_future_calibration():
    t = np.arange(-72, 337)
    value = np.column_stack((np.sin(t / 4), np.cos(t / 3)))
    before = np.arange(72)
    target = np.arange(73, len(t))

    def run_fit(y):
        out = {}
        stage_case(t, value[:72], y, before, target, out)
        return out

    changed = value.copy()
    changed[target] += 230
    assert run_fit(value) == run_fit(changed)


if __name__ == "__main__":
    run()
