"""Launch eligibility and pointwise level checks on the three closed calendars."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from forecast_strait import HOUR, calendar
from shelf_scores import comparison, evaluate_panel
from support_strait import civil

from prism_mesh import LEVELS, OLDER, STORE, VALID, checksum, dump
from prism_modes import REF, SHELF, VARIANTS, harmonic, registry, training

STRAIT = STORE.parent / "strait"
INTERIOR = list(LEVELS[2:])
INLAND = list(LEVELS[-2:])
BINS = ("whole", "short", "middle", "week2", "day14")
YEARS = {2021: "2020", 2023: "2022", 2024: "2022"}
LABEL = {2023: "develop", 2024: "transfer"}
REFERENCE = ("control", "annual15", "published", "uniform", "hold")


def archive(year):
    if year == 2021:
        src = dict(np.load(SHELF / "inputs.npz"))
        dates = src["origin"]
    else:
        case = LABEL[year]
        src = dict(np.load(OLDER / f"{case}-inputs.npz"))
        dates = calendar(case)
    t = src["t"]
    assert np.all(np.diff(t) == HOUR) and np.all((dates % 86400) == 9 * HOUR)
    j = np.searchsorted(t, dates)
    assert (
        np.array_equal(t[j], dates) and min(j) >= 59 * 24 + 4 and max(j) + 336 < len(t)
    )
    return t, src["obs"][:, :7], src["raw"][:, :7], dates


def controls(year, gap, dates):
    if year == 2021:
        src = dict(np.load(SHELF / f"forecast-{gap}.npz"))
        return {k: src[k][:, :, :7] for k in ("control", "annual15", "published")}
    src = dict(np.load(STRAIT / f"outage-{LABEL[year]}-{gap}.npz"))
    np.testing.assert_array_equal(src["origins"], dates)
    return {
        "control": src["long"],
        "annual15": src["control"],
        "published": src["published"],
    }


def transfers(yr):
    file = "budget-" + yr + ".json"
    meta = json.loads(Path(file).read_bytes())["variants"]
    result = {}
    for name in VARIANTS:
        if "withheld" in meta[name]:
            continue
        path = Path(meta[name]["file"])
        assert checksum(path) == meta[name]["sha256"]
        values = dict(np.load(path))
        assert list(values["stations"]) == list(VALID)
        assert all(values["supported"][:6])
        result[name] = values
    return result


def curves(year, t, flow=None):
    # All coefficients and astronomical arguments predate each test year.
    epoch = YEARS[year]
    _, law, _mean, coeff, _ = training(epoch)
    point = registry()["parts"]["stations"][REF]
    z = harmonic(t, law, point["lat"]) * coeff[None, :]
    cases = transfers(epoch) if flow is None else flow
    uniform = np.repeat(z.real.sum(1)[:, None], 7, axis=1)
    result = {"uniform": uniform}
    for name, q in cases.items():
        np.testing.assert_array_equal(q["names"], law["names"])
        target = np.full_like(uniform, np.nan)
        target[:, 1:] = (z @ q["level"][:, :6]).real
        np.testing.assert_allclose(target[:, 1], uniform[:, 1], rtol=0, atol=1e-10)
        result[name] = target
    return result


def generate(year, clock, earlier, dates, signals, gap):
    # Only the earlier slice of measured values contributes to a launch.
    j = np.searchsorted(clock, dates)
    offsets = np.arange(1, 337)
    r = j[:, None] - gap - np.arange(72)[None, :]
    p = j[:, None] + offsets[None, :]
    assert np.array_equal(clock[p], dates[:, None] + offsets[None, :] * HOUR)
    assert np.array_equal(clock[r][:, 0], dates - gap * HOUR)
    rows = []
    ages = []
    latest = []
    for now, idx in zip(dates, j):
        history = earlier[idx + 1 - gap - 59 * 24 : idx + 1 - gap]
        assert len(history) == 59 * 24
        finite = np.isfinite(history)
        valid = (
            (finite.sum(0) >= 0.85 * 59 * 24)
            & (finite[-72:].sum(0) >= 58)
            & (finite[-25:].sum(0) >= 20)
        )
        recent = np.argmax(finite[::-1], axis=0)
        ages.append(np.where(valid, recent + gap, -1))
        latest.append(np.where(valid, history[-1 - recent, np.arange(7)], np.nan))
        rows.append(valid)
    ready = np.asarray(rows)
    candidate = controls(year, gap, dates)
    np.testing.assert_array_equal(
        np.isfinite(candidate["control"][:, :, 2:]).all(1), ready[:, 2:]
    )
    candidate["hold"] = np.broadcast_to(
        np.asarray(latest)[:, None, :], (len(j), 336, 7)
    ).copy()
    for name, eta in signals.items():
        correction = earlier[r] - eta[r]
        count = np.isfinite(correction).sum(1)
        bias = np.nansum(correction, 1) / np.maximum(1, count)
        candidate[name] = eta[p] + bias[:, None, :]
    # Neither the forced gauge nor the offshore Point Reyes series enter
    # a score. Do not allow model-specific missingness to improve a score.
    ready[:, :2] = False
    for name, z in candidate.items():
        z[~np.broadcast_to(ready[:, None, :], z.shape)] = np.nan
        np.testing.assert_array_equal(np.isfinite(z).all(1), ready, err_msg=name)
    return candidate, {
        "accepted": ready[:, 2:].tolist(),
        "age_h": np.array(ages)[:, 2:].tolist(),
    }


def paired(y, models, sites, shared=False):
    full = evaluate_panel(y, models, sites, shared=shared, daily=False)
    bands = full["bands"]
    decisions = {
        name + "_vs_parts": comparison(bands, name, "parts")
        for name in models
        if name != "parts" and name not in REFERENCE
    }
    full["decisions"].update(decisions)
    return full


def trimmed(report, detail):
    for band, part in report["bands"].items():
        if not detail and band != "whole":
            part.pop("metrics", None)
            continue
        if "metrics" in part:
            for m in part["metrics"]["models"].values():
                for key in ("rmse_by_launch", "omit_one"):
                    m.pop(key, None)
    for verdict in report["decisions"].values():
        if verdict.get("supported"):
            a = verdict.pop("deleting_each_launch_m")
            verdict["deletion_range_m"] = [min(a), max(a)]
            if not detail:
                verdict.pop("rmse_difference_m", None)
    return report


def checks(primary, labels):
    report = {}
    for name in labels:
        key = name + ("_vs_control" if name == "parts" else "_vs_parts")
        cases = {k: v["decisions"][key] for k, v in primary.items()}
        candidate = cases["principal"]
        pass_base = candidate.get("gain_test", False)
        stable = {}
        for k in ("delayed", "finite", "disjoint"):
            row = cases[k]
            valid = row["supported"] and row["stations"] == INTERIOR
            stable[k] = bool(valid and row["average_error_change"]["whole"] < 0)
        report[name] = {
            "compared": key,
            "passed": bool(
                pass_base and all(stable.values()) and candidate["stations"] == INTERIOR
            ),
            "favorable_checks": stable,
        }
    return report


def phase(year, series=None):
    t, obs, raw, dates = archive(year)
    methods = curves(year, t) if series is None else series
    idx = np.searchsorted(t, dates)
    targets = idx[:, None] + np.arange(1, 337)
    y = obs[targets]
    models, first = generate(year, t, obs, dates, methods, 1)
    early, second = generate(year, t, obs, dates, methods, 5)
    step = 1 if year == 2021 else 5
    subset = {k: v[::step] for k, v in models.items()}
    strict = [
        k for k in INTERIOR if registry()["parts"]["stations"][k]["close_and_wet"]
    ]
    panel = {
        "principal": paired(y, models, INTERIOR),
        "inland": paired(y, models, INLAND),
        "simultaneous": paired(y, models, INTERIOR, True),
        "finite": paired(raw[targets], models, INTERIOR),
        "delayed": paired(y, early, INTERIOR),
        "disjoint": paired(y[::step], subset, INTERIOR),
        "closest": paired(y, models, strict),
    }
    trials = [k for k in methods if k != "uniform"]
    decision = checks(panel, trials)
    payload = {
        "year": year,
        "dates": [civil(i) for i in dates],
        "sites": INTERIOR,
        "inputs": first,
        "earlier": second,
        "decisions": decision,
    }
    payload.update(
        {k: trimmed(v, k in ("principal", "inland")) for k, v in panel.items()}
    )
    result = panel["principal"]["bands"]["whole"]["metrics"]
    print(
        year,
        result["complete"],
        {
            k: round(100 * float(q["equal_rmse"]), 3)
            for k, q in result["models"].items()
        },
    )
    return payload


def run():
    for year in (2023, 2024, 2021):
        dump(f"levels-{year}", phase(year))


if __name__ == "__main__":
    run()
