"""Preserve common observations while retaining failures and projection limits."""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from corridor import datum
from forecast_strait import HOUR, STORE
from head_current import currents
from inland import ALTERNATE, DATES, DAYS, MODELS
from meter import load_case, solve
from orbit import fields
from score_strait import BANDS, evaluate
from support_strait import CURRENT_FLOOD, dump, timestamp

PRIMARY = (*MODELS, "inertia", "steady", "storage")
SENSOR = "s06010"
FLOOD = np.deg2rad(CURRENT_FLOOD[SENSOR])
AXIS = np.array([np.sin(FLOOD), np.cos(FLOOD)])
LOCAL = np.array([datum(s)[0] for s in ("9415102", "9415144")])
LEVEL = datum("9414290")[1]


@lru_cache
def inputs(sample):
    src = np.load(sample + "-inputs.npz")
    tide = fields(sample)[0]["long"][:, -2:]
    return src, tide, load_case(src[SENSOR], SENSOR)


def row(day, report):
    sample = "develop" if day.startswith("2023") else "transfer"
    data, tide, meter = inputs(sample)
    issue = timestamp(day) + 9 * HOUR
    run = np.load(STORE / f"inland-{day}.npz")
    # UTC interval ends are hourly. Conditional current targets stay at the
    # actual meter interval on either side of the calendar frequency change.
    j = np.searchsorted(data["t"], issue)
    targets = j + np.arange(1, 337)
    np.testing.assert_array_equal(data["t"][targets], issue + HOUR * np.arange(1, 337))
    stages = data["obs"][:, -2:]
    anomaly = stages[j - 72 : j] - tide[j - 72 : j]
    offset_ok = np.isfinite(anomaly).sum(0) >= 58
    anomaly = np.nansum(anomaly, axis=0) / np.maximum(1, np.isfinite(anomaly).sum(0))
    local = tide[j - 48 : j + 337] + anomaly + LOCAL
    if not offset_ok.all():
        local[:, ~offset_ok] = np.nan
    levels = {
        "obs": stages[targets],
        "published": data["external"][targets, -2:],
        "local": local[49:] - LOCAL,
    }
    measured = meter["t"]
    idx = np.flatnonzero((measured > issue) & (measured <= issue + 336 * HOUR))
    delta = measured[idx] - issue
    hours = (delta - 1) // HOUR
    assert len(np.unique(hours)) == len(hours)

    def expand(x):
        grid = np.full((336, 1), np.nan)
        grid[hours, 0] = x
        return grid

    flow = {
        "obs": expand(meter["observed"][idx] @ AXIS),
        "published": expand(meter["published"][idx] @ AXIS),
    }
    for k in ("sensor", "mixed", "lag5"):
        flow[k] = expand(np.nan)
    sensor_rows = {}
    for delay in (1, 5):
        source = solve(meter, issue, delay)
        if source is not None:
            p, status, ii = source
            sensor_rows[str(delay)] = status
            np.testing.assert_array_equal(ii[hours], idx)
            for k, alias in (
                [("sensor", "control"), ("mixed", "mixed")]
                if delay == 1
                else [("lag5", "mixed")]
            ):
                flow[k] = (p[alias] @ AXIS)[:, None]
    err = None
    if offset_ok.all():
        proxy, err = currents(local, delta)
        flow.update({k: expand(v) for k, v in proxy.items()})
    else:
        flow.update({k: expand(np.nan) for k in ("inertia", "steady", "storage")})
    for k in MODELS:
        if k not in run:
            levels[k] = np.full((336, 2), np.nan)
            flow[k] = expand(np.nan)
            continue
        native = run[k]
        levels[k] = native[4::4, :2] + LEVEL - LOCAL
        flow[k] = expand(np.interp(delta, np.arange(len(native)) * 900, native[:, 2]))
    gradient = {
        k: (v + LOCAL) @ np.array([1.0, -1.0])[:, None] for k, v in levels.items()
    }
    report[day] = {
        "local": offset_ok.tolist(),
        "clocks": len(delta),
        "calibration": sensor_rows,
        "refinement_m_s": err,
        "available": list(run.files),
        "minutes": np.unique((delta // 60) % 60).tolist(),
    }
    return {"level": levels, "head": gradient, "flow": flow, "seconds": expand(delta)}


def measure(values, labels, require, fraction):
    y = values["obs"]
    proposals = {k: v for k, v in values.items() if k != "obs"}
    result = {}
    for band, (a, b) in BANDS.items():
        sl = slice(a - 1, b)
        data = y[:, sl]
        pred = {k: v[:, sl] for k, v in proposals.items()}
        mask = np.isfinite(data)
        for v in pred.values():
            mask &= np.isfinite(v)
        minimum = fraction * (b - a + 1)
        mask &= (mask.sum(axis=1) >= minimum)[:, None]
        if mask.shape[2] > 1:
            # Simultaneous shore support is the registered comparison.
            mask &= mask.all(axis=2)[:, :, None]
            mask &= (mask.sum(axis=1) >= minimum)[:, None]
        count = mask.sum(axis=1)
        if not np.all(count.sum(axis=0) > 0):
            result[band] = {"unavailable": True, "starts": count.tolist()}
            continue
        call = evaluate(np.where(mask, data, np.nan), pred, minimum, labels)
        call["support_by_launch"] = count.tolist()
        if fraction == 0.7:
            active = mask & (np.abs(data) > 0.1)
            call["direction_n"] = int(active.sum())
            for name, v in pred.items():
                call["models"][name]["wrong_direction"] = (
                    float((v[active] * data[active] <= 0).mean())
                    if active.any()
                    else None
                )
        if band == "whole" and len(y) > 1:
            for name, p in pred.items():
                x = np.where(mask, p - data, 0)
                by_launch = (x**2).sum(1)
                n = count.sum(0) - count
                ok = n.min(1) > 0
                remaining = by_launch.sum(0) - by_launch
                alt = np.sqrt(np.maximum(remaining, 0) / np.maximum(n, 1)).mean(1)
                call["models"][name]["omit_m"] = [
                    float(v) if z else None for v, z in zip(alt, ok)
                ]
        result[band] = call
    if require:
        tests = {}
        for key in proposals:
            if key in ("extended", "published", "local", "sensor", "lag5", "mixed"):
                continue
            reference = (
                key.removesuffix("Pressure") if key.endswith("Pressure") else "extended"
            )
            if reference not in proposals or any(
                "models" not in panel for panel in result.values()
            ):
                tests[key] = {"ineligible": True}
                continue
            changes = {}
            worst = -1.0
            eligible = True
            for name, band in result.items():
                c = band["models"][reference]
                q = band["models"][key]
                changes[name] = float(q["equal_rmse"] / c["equal_rmse"] - 1)
                worst = max(worst, max(np.array(q["rmse"]) / np.array(c["rmse"]) - 1))
                eligible &= min(band["complete"]) >= 4
            m = result["whole"]["models"]
            delta = [
                p - c
                for p, c in zip(m[key]["omit_m"], m[reference]["omit_m"])
                if p is not None and c is not None
            ]
            passed = (
                eligible
                and max(changes[k] for k in ("whole", "week2")) <= -0.01
                and max(changes[k] for k in ("short", "day14")) <= 0
            )
            if fraction == 0.7:
                p = m[key]["wrong_direction"]
                c = m[reference]["wrong_direction"]
                passed &= p is not None and c is not None and p <= c
            else:
                passed &= worst <= 0.05 and len(delta) > 0 and max(delta) < 0
            tests[key] = {
                "reference": reference,
                "qualified": eligible,
                "passes": bool(passed),
                "worst": float(worst),
                "changes": changes,
                "worst_deletion": max(delta) if delta else None,
            }
        result["tests"] = tests
    return result


def run():
    support = {}
    cases = {day: row(day, support) for day in DAYS}
    dump("pier-audit", support)
    for y in ("2023", "2024"):
        days = [d for d in DAYS if d.startswith(y)]
        failed = {
            k: [d for d in days if k not in support[d]["available"]] for k in MODELS
        }
        rejected = {k: v for k, v in failed.items() if v}
        arrays = {}
        trace = {
            "issue": np.array(days),
            "seconds": np.stack([cases[d]["seconds"] for d in days]),
        }
        for code in ("flow", "level", "head"):
            arrays[code] = {
                k: np.stack([cases[d][code][k] for d in days])
                for k in cases[days[0]][code]
                if k not in rejected
            }
            if code != "head":
                trace.update({f"{code}_{k}": v for k, v in arrays[code].items()})
        np.savez_compressed(STORE / f"pier-{y}.npz", **trace)
        for panel, calendar in (
            ("all", DAYS),
            ("original", DATES),
            ("shifted", ALTERNATE),
        ):
            select = np.array([d in calendar for d in days])
            report = {"days": [d for d in days if d in calendar], "rejected": rejected}
            for tag, code, labels, masks in (
                ("stages", "level", ["Martinez", "Port Chicago"], ()),
                ("head", "head", ["along-channel head"], ()),
                (
                    "native",
                    "flow",
                    ["pier"],
                    ("sensor", "mixed", "lag5", "inertia", "steady", "storage"),
                ),
                ("pressure", "flow", ["pier"], ("sensor", "mixed", "lag5")),
                ("calibrated", "flow", ["pier"], ()),
            ):
                fields = {
                    k: v[select] for k, v in arrays[code].items() if k not in masks
                }
                report[tag] = measure(
                    fields, labels, True, 0.7 if code == "flow" else 0.9
                )
            dump(f"pier-{panel}-{y}", report)
            if panel == "all":
                for key in ("stages", "head", "pressure"):
                    w = report[key]["whole"]
                    print(
                        y,
                        key,
                        w.get("complete"),
                        [
                            (k, round(float(v["equal_rmse"]) * 100, 2))
                            for k, v in w.get("models", {}).items()
                            if k
                            in (
                                "local",
                                "published",
                                "extended",
                                "strait",
                                "both",
                                "west",
                                "east",
                                "inertia",
                            )
                        ],
                    )


if __name__ == "__main__":
    run()
