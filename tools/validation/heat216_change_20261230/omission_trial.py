"""Separate air trajectories for the three physically distinct weather-cell losses."""

import multiprocessing as mp
from pathlib import Path
from unittest.mock import patch

import air_trial as base
import numpy as np
from changecells import MODES, components, predict
from weather_lock import air_cases, fingerprint

regional = base.regional
RUNNERS = base.RUNNERS
RECEIPTS = regional.load(Path(__file__).with_name("changecells.json"))


def package(day, mode, raw, packet, sky):
    w, _ = base.inputs(day)
    expected, air = air_cases(day, predict)
    assert fingerprint(air) == RECEIPTS[day]["prediction"]
    x, departure = components(w, mode)
    output, meta = base.package(day, "serial_mean", raw, packet, sky)
    cut = (w.origin - packet["start"]) // 900 + 1
    weather = output["weather"]
    n = meta["quarters"]
    t = w.t - w.origin
    age = 900 * np.arange(1, len(weather["air_temperature"]) - cut + 1)
    assert age[n - 1] <= t[-1]
    local = np.interp(age, t, x) + (w.past[-1] - x[0]) * np.maximum(0, 1 - age / 86400)
    supplied = 0.5 * (local + np.interp(age, t, departure))
    np.testing.assert_allclose(
        supplied[t // 900 - 1], predict(w)[mode], atol=1e-9, rtol=0
    )
    observed = (expected.t - w.origin) // 900 - 1
    np.testing.assert_allclose(supplied[observed], air[mode][:, 0], atol=1e-9, rtol=0)
    weekly = regional.oq.weekly_weather(raw, np.asarray)
    weather["air_temperature"][cut:] = supplied.tolist()
    weather["dew_point"][cut:] = np.minimum(
        weekly["dew_point"][cut:], supplied
    ).tolist()
    for key, field in weather.items():
        assert field[:cut] == raw["weather"][key][:cut]
        if key not in ("air_temperature", "dew_point"):
            assert field == packet["weather"][key]
    error = supplied[:n] - np.asarray(
        packet["weather"]["air_temperature"][cut : cut + n]
    )
    return output, {
        "quarters": n,
        "avg": float(error.mean()),
        "mae": float(abs(error).mean()),
        "extreme": float(abs(error).max()),
        "air_sha": RECEIPTS[day]["prediction"],
    }


def solve(job):
    with (
        patch.object(RUNNERS, "change", package),
        patch.object(RUNNERS, "U", base.Roots()),
    ):
        RUNNERS.run(job)


if __name__ == "__main__":
    jobs = [(d, m) for m in MODES for d in RUNNERS.KEYS]
    with mp.get_context("spawn").Pool(3) as pool:
        list(pool.imap_unordered(solve, jobs, chunksize=1))
