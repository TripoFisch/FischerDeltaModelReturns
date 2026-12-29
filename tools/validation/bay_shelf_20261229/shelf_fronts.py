"""Two physical challenges to a spatially uniform pressure response."""

from __future__ import annotations

import itertools
import json
from pathlib import Path

import numpy as np
from barometer import GRAVITY, RHO, memory
from pyproj import Transformer
from support_strait import dump

from archive_shelf import BAR, DAYS, LEADS, LEVELS, SITES, ST, H
from shelf_forecast import DECAY, create
from shelf_scores import evaluate_panel, targets
from shelf_support import DURATION, decode, eligible

PROJECT = Transformer.from_crs(4326, 32610, always_xy=True)
SHELF = np.column_stack(
    [
        [-121, -121, -121.5, -122, -122.5, -123, -123, -123.5, -124],
        np.arange(35, 39.1, 0.5),
    ]
)
SITES_ALONG = ("9412110", "9413450", "9415020")
SOUTH = ("incoming", "half", "local", "no_pressure")
BRANCHES = ("north", "south", "slower", "fast_local")


def distances(pts):
    x = np.column_stack(PROJECT.transform(*np.asarray(pts).T))
    return np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(x, axis=0), axis=1))]


def departures(grid, pressure, last, mean, speed, relax=24):
    """One-hour semi-Lagrangian update of height minus equilibrium."""
    z = -(pressure - mean) / (GRAVITY * RHO)
    h0 = -(last - mean) / (GRAVITY * RHO)
    result = []
    previous = np.full_like(z[0], h0) - z[0]
    factor = np.exp(-1.0 / relax)
    for before, after in itertools.pairwise(z):
        transported = np.interp(grid - speed * H, grid, previous)
        # At zero speed this reduces exactly to the earlier 24-hour filter.
        previous = factor * (transported + before - after)
        result.append(previous + after)
    return np.array(result)


def pressure_path(data):
    out = np.full((len(DAYS), 337, len(SHELF)), np.nan)
    for i, day in enumerate(DAYS):
        if not np.isfinite(data["press"][i]).all():
            continue
        samples = []
        for lead in LEADS:
            value, modified = decode(day, lead, SHELF)
            assert modified <= data["origin"][i]
            samples.append(value)
        p = np.array(samples)
        np.testing.assert_array_equal(p[:, 6], data["press"][i, :, 0])
        for j in range(len(SHELF)):
            out[i, :, j] = np.interp(9 + np.arange(337), LEADS, p[:, j])
    return out


def transport(p, earlier):
    grid = distances(SHELF)
    prior = earlier[:, 0]
    seen = prior[np.isfinite(prior)]
    if len(seen) < 58 or not np.isfinite(p).all():
        return None
    last, mean = seen[-1], seen.mean()
    result = {}
    for name, speed, tau in (
        ("north", 3, 24),
        ("south", -3, 24),
        ("slower", 1.5, 24),
        ("fast_local", 0, 6),
        ("fixed", 0, 24),
    ):
        result[name] = DECAY * departures(grid, p, last, mean, speed, tau)[:, 6]
    return result


def donors(past, model, baro, delay, distance):
    assert (
        past.shape == (DURATION, len(SITES))
        and model.shape == (72, len(SITES))
        and baro.shape == (72, len(BAR))
    )
    allowed = eligible(past)
    anomalies = []
    raw = []
    for code in SITES_ALONG:
        j = SITES.index(code)
        if not allowed[j]:
            anomalies.append(np.full(72, np.nan))
            raw.append(np.full(72, np.nan))
            continue
        err = past[-72:, j] - model[:, j]
        pressure = baro[:, BAR.index(code) if code in BAR else 0]

        def centered(values):
            return (
                values - np.nanmean(values)
                if np.isfinite(values).sum() >= 58
                else np.full(72, np.nan)
            )

        anomalies.append(centered(err + pressure / (RHO * GRAVITY)))
        raw.append(centered(err))
    chosen = {}
    correction = {}
    for name in SOUTH:
        travel = distance / ((1.5 if name == "half" else 3.0) * H)
        signal = raw if name == "no_pressure" else anomalies
        offset = np.zeros(336)
        ledger = []
        for lead in range(1, 49):
            for j in (2,) if name == "local" else (1, 0):
                hour = -delay if name == "local" else int(np.floor(lead - travel[j]))
                if hour > -delay or hour <= -delay - 72:
                    continue
                end = 72 + delay + hour
                window = signal[j][max(0, end - 25) : end]
                usable = int(np.isfinite(window).sum())
                if usable >= 20:
                    offset[lead - 1] = np.nanmean(window) * (1.0 - lead / 48)
                    ledger.append([lead, SITES_ALONG[j], hour, usable])
                    break
        chosen[name] = ledger
        correction[name] = offset
    return correction, chosen


def issue_corrections(data, curve, grid, delay, parent, dist):
    methods = {k: parent["weighted"].copy() for k in SOUTH}
    methods.update({k: np.full_like(parent["weighted"], np.nan) for k in BRANCHES})
    audit = {}
    for i, t in enumerate(data["origin"]):
        j = np.searchsorted(data["t"], t)
        end = j - delay + 1
        earlier = data["prior"][i, -72:] if delay == 1 else data["prior"][i, :72]
        pred = transport(grid[i], earlier)
        if pred is None:
            audit[DAYS[i]] = {"withheld": True}
            continue
        np.testing.assert_allclose(
            parent["control"][i][:, :7] + pred["fixed"][:, None],
            parent["weighted"][i][:, :7],
            atol=1e-10,
            rtol=0,
        )
        for k in BRANCHES:
            methods[k][i, :, :7] = parent["control"][i, :, :7] + pred[k][:, None]
        tide = curve[end - 72 : end]
        shift, used = donors(
            data["obs"][end - DURATION : end], tide, earlier, delay, dist
        )
        for k in SOUTH:
            methods[k][i, :, :7] += shift[k][:, None]
            np.testing.assert_array_equal(
                methods[k][i, 48:, :7], parent["weighted"][i, 48:, :7]
            )
        audit[DAYS[i]] = {
            "from": used,
            "range_m": {k: [x.min(), x.max()] for k, x in shift.items()},
        }
    return methods, audit


def reports(data, forecasts, group):
    # The weighted prediction now occupies the control slot.
    arms = {
        "control": forecasts["weighted"],
        "no_weather": forecasts["control"],
        **{k: forecasts[k] for k in group},
    }
    return evaluate_panel(targets(data), arms, LEVELS, daily=False)


def near(report):
    x = report["bands"]["short"]
    if "metrics" not in x:
        return {}
    models = x["metrics"]["models"]
    out = {}
    for name in SOUTH:
        trial = models[name]
        out[name] = {}
        for alternative in ("control", "local"):
            ref = models[alternative]
            out[name][alternative] = {
                "change": trial["equal_rmse"] / ref["equal_rmse"] - 1,
                "worst": float(
                    max(np.array(trial["rmse"]) / np.array(ref["rmse"]) - 1)
                ),
            }
    return out


def evaluate_starts(y, forecasts):
    # Repeat only hours 1..48 with one launch omitted in turn.
    estimates = np.stack([forecasts[k][:, :48, :7] for k in ("weighted", *SOUTH)])
    valid = np.isfinite(y[:, :48, :7]) & np.isfinite(estimates).all(0)
    valid &= (valid.sum(1) >= 0.9 * 48)[:, None, :]
    count = valid.sum(1)
    rest = count.sum(0) - count
    if not (rest > 0).all():
        return None
    energy = np.where(valid[None, :, :, :], estimates - y[None, :, :48, :7], 0.0) ** 2
    summed = energy.sum(2)
    rms = np.sqrt(
        np.maximum(0, summed.sum(1)[:, None, :] - summed) / rest[None, :, :]
    ).mean(2)
    return {
        k: {"weighted": (v - rms[0]).tolist(), "local": (v - rms[3]).tolist()}
        for k, v in zip(SOUTH, rms[1:])
    }


def main():
    data = dict(np.load(ST / "inputs.npz"))
    info = json.loads(Path("support.json").read_bytes())["stations"]
    pts = [(info[k]["station"]["lon"], info[k]["station"]["lat"]) for k in SITES_ALONG]
    s = distances(pts)
    gap = s[-1] - s
    curve = create(data)[0]["control"]
    p = pressure_path(data)
    np.savez_compressed(ST / "pressure-shelf.npz", pressure=p, points=SHELF)
    evidence = {
        "cells": SHELF.tolist(),
        "distance_m": distances(SHELF).tolist(),
        "gauges": SITES_ALONG,
        "points": pts,
        "remaining_m": gap.tolist(),
        "tests": {},
    }
    for delay in (1, 5):
        parent = dict(np.load(ST / f"forecast-{delay}.npz"))
        new, audit = issue_corrections(data, curve, p, delay, parent, gap)
        np.savez_compressed(ST / f"front-{delay}.npz", **new)
        all_models = {**parent, **new}
        southern = reports(data, all_models, SOUTH)
        fronts = reports(data, all_models, BRANCHES)
        finite = evaluate_panel(
            targets(data, "raw"),
            {"control": parent["weighted"], **{k: new[k] for k in BRANCHES}},
            LEVELS,
            daily=False,
        )
        evidence["tests"][str(delay)] = {
            "donor_comparison": near(southern),
            "deletions": evaluate_starts(targets(data), all_models),
            "pressure": fronts,
            "finite": finite,
            "sensors": southern,
            "support": audit,
        }
    dump("fronts", evidence)


def test_uniform():
    t = np.arange(337)
    p = (101325 + 100 * np.sin(t / 19))[:, None] * np.ones((1, 9))
    numeric = departures(distances(SHELF), p, 101325, 101325, 3.0)
    expected = -(memory(p[1:], 101325, 24) - 101325) / (GRAVITY * RHO)
    np.testing.assert_allclose(numeric, expected, atol=1e-11)


def test_cutoff():
    history = np.ones((DURATION, len(SITES)))
    tide = np.zeros((72, len(SITES)))
    barometer = np.zeros((72, len(BAR))) + 101325.0
    for delay in (1, 5):
        out, used = donors(
            history, tide, barometer, delay, np.array([360000, 170000, 0])
        )
        for k in SOUTH:
            np.testing.assert_allclose(out[k], 0.0, atol=1e-10)
            assert used[k] and max(v[2] for v in used[k]) <= -delay


if __name__ == "__main__":
    main()
