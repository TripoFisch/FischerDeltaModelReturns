"""Frozen 7 x 3 thermal solvers. Redirect only newly computed trials to private scratch."""

import multiprocessing as mp
import os
import sys
from dataclasses import replace
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

import numpy as np
import regionalheat as regional
from changeaccum import predict
from weather_lock import air_cases, curves, fingerprint

MODES = ("serial_mean", "base_mean", "serial")
STORE = Path(os.environ["K"])
SOURCE = regional.U
AIR = regional.load(Path(__file__).with_name("changeaccum.json"))
RUNNERS = regional.runners


class Roots:
    def __truediv__(self, item):
        if item == "extended":
            return SOURCE / item
        if item == "vapour":
            return STORE / item
        raise ValueError("Unrecognized trial path")


@lru_cache(maxsize=2)
def inputs(day):
    model, full = air_cases(day, predict)
    assert fingerprint(full) == AIR[day]["prediction"]
    # At +332 h, the Nov 19 water solution is between the already issued
    # +330 and +333 h air samples. The verification table excluded +333.
    # Use one bracketing knot here, only to interpolate through the water limit.
    end = model.origin + RUNNERS.WEATHER[day]["common_s"]
    if end <= model.t[-1]:
        return model, full["serial"][:, 0]
    origin, t, fc = curves(day)
    n = len(model.t)
    assert (
        origin == model.origin and t[n - 1] < end <= t[n] and t[n] - t[n - 1] == 10800
    )
    np.testing.assert_array_equal(t[:n], model.t)
    stop = n + 1
    t = t[:stop]
    fc = {k: y[:stop] for k, y in fc.items()}
    fc["pair"] = 0.5 * (fc["regional"] + fc["difference"])
    cycle = model.past.reshape(7, 96).mean(axis=0)[((t - origin) // 900 - 1) % 96]
    expanded = replace(
        model,
        t=t,
        hours=(t - origin) / 3600,
        cycle=cycle,
        cells=fc["site"][:, :3],
        forecast=fc,
    )
    serial = predict(expanded)["serial"]
    np.testing.assert_array_equal(serial[:n], full["serial"][:, 0])
    return expanded, serial


def package(day, mode, raw, packet, sky):
    assert mode in MODES
    model, serial = inputs(day)
    regional_air, ref = regional.replace_air(day, "regional", raw, packet, sky)
    original, control = regional.replace_air(day, "difference", raw, packet, sky)
    assert ref["quarters"] == control["quarters"]
    cut = (model.origin - packet["start"]) // 900 + 1
    n = ref["quarters"]
    t = model.t - model.origin
    a = np.array(regional_air["weather"]["air_temperature"][cut:])
    b = np.array(original["weather"]["air_temperature"][cut:])
    age = 900 * np.arange(1, len(a) + 1)
    assert age[n - 1] <= t[-1] and np.isfinite(serial).all()
    x = np.interp(age, t, serial)
    values = {"serial": x, "base_mean": 0.5 * (a + b), "serial_mean": 0.5 * (a + x)}
    supplied = values[mode]
    at = t // 900 - 1
    expected = {
        "serial": serial,
        "base_mean": model.forecast["pair"][:, 0],
        "serial_mean": 0.5 * (serial + model.forecast["regional"][:, 0]),
    }
    np.testing.assert_allclose(supplied[at], expected[mode], atol=1e-9, rtol=0)
    output = regional_air
    weather = output["weather"]
    weekly = regional.oq.weekly_weather(raw, np.asarray)
    weather["air_temperature"][cut:] = supplied.tolist()
    weather["dew_point"][cut:] = np.minimum(
        weekly["dew_point"][cut:], supplied
    ).tolist()
    for key, field in weather.items():
        assert field[:cut] == raw["weather"][key][:cut]
        if key not in ("air_temperature", "dew_point"):
            assert field == packet["weather"][key]
    error = supplied[:n] - np.array(packet["weather"]["air_temperature"][cut : cut + n])
    return output, {
        "quarters": n,
        "avg": float(error.mean()),
        "mae": float(abs(error).mean()),
        "extreme": float(abs(error).max()),
        "air_sha": AIR[day]["prediction"],
    }


def solve(job):
    with patch.object(RUNNERS, "change", package), patch.object(RUNNERS, "U", Roots()):
        RUNNERS.run(job)


if __name__ == "__main__":
    trials = [(d, mode) for mode in MODES for d in RUNNERS.KEYS]
    if sys.argv[1:] == ["check"]:
        solve(trials[0])
    elif sys.argv[1:] == ["remaining"]:
        with mp.get_context("spawn").Pool(3) as pool:
            list(pool.imap_unordered(solve, trials[1:], chunksize=1))
    elif not sys.argv[1:]:
        with mp.get_context("spawn").Pool(3) as pool:
            list(pool.imap_unordered(solve, trials, chunksize=1))
    else:
        raise ValueError("Use 'check' before 'remaining' or run the full set at once.")
