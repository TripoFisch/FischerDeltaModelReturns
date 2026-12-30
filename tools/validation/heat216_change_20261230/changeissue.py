"""Replay only the two thermal weather inputs from timestamped historical arrays."""

import json
import os
from dataclasses import replace
from pathlib import Path

import numpy as np
from air_trial import STORE, package, regional
from run_weather import cross
from serial_air import Inputs, Unavailable, drive
from weather_lock import curves


def source(day):
    w = regional.runners.WEATHER[day]
    old, sky, _, _ = regional.runners.archive(day)
    case, packet, *_ = cross.prepare(day, Path(os.environ["W"]), Path(os.environ["X"]))
    raw = case[3]
    expected, details = package(day, "serial_mean", raw, packet, sky)
    end = w["issue"] + w["common_s"]
    assert old["issue"] == w["issue"] == raw["issue"] == packet["issue"]
    n = details["quarters"]
    assert n == w["common_quarters"]
    cut = (w["issue"] - raw["start"]) // 900 + 1
    cells = ("KSAC", "KSCK", "KSUU")
    origin, knots, forecasts = curves(day)
    assert origin == w["issue"]
    fields = ("air_temperature", "dew_point")
    met = raw["weather"]
    previous = [np.array(met[k][cut - 672 : cut]) for k in fields]
    ref = [np.array(expected["weather"][k][cut : cut + n]) for k in fields]
    samples = [raw["weather_support"][k] for k in fields]
    ages = [900 * q["age_steps"] for q in samples]
    count = min(q["week_samples"] for q in samples)
    assert all(not q["forecast"] for q in samples)
    w = Inputs(
        origin,
        old["cycle"],
        origin - w["margin_s"],
        end,
        raw["start"] + 900 * np.arange(cut - 672, cut),
        *previous,
        knots,
        cells,
        forecasts["site"][:, :3],
        count,
        max(ages),
        min(ages),
    )
    return w, ref, details


def blocked(w, archives):
    try:
        drive(w, allow_unverified_archive=archives)
    except Unavailable:
        return 1
    raise AssertionError("Invalid weather input accepted")


def check(day):
    w, ref, details = source(day)
    permitted = drive(w, allow_unverified_archive=True)
    assert not permitted.issued and permitted.missing_receipts == ("history", "weather")
    assert permitted.t[-1] == w.valid_through
    err = [
        float(np.max(abs(x - y)))
        for x, y in zip((permitted.air_c, permitted.dew_c), ref, strict=True)
    ]
    assert max(err) < 1e-9
    n = np.searchsorted(w.weather_times, w.valid_through)
    t = w.weather_times
    count = blocked(w, False)
    for altered in (
        replace(w, cycle=None),
        replace(w, released=None),
        replace(w, released=w.issue),
        replace(w, history_received=w.issue + 1),
        replace(w, weather_received=w.issue + 1),
        replace(w, weather_received=w.released - 1),
        replace(w, history_count=0),
        replace(w, history_times=w.history_times + 900),
        replace(w, oldest_age_s=21601),
        replace(w, observed_air=None),
        replace(w, observed_dew=None),
        replace(w, cells=("a", "a", "b")),
        replace(w, air_c=None),
        replace(w, weather_times=t[:n], air_c=w.air_c[:n]),
        replace(w, weather_times=np.delete(t, 4), air_c=np.delete(w.air_c, 4, axis=0)),
        replace(w, air_c=np.full_like(w.air_c, np.nan)),
        replace(w, valid_through=w.valid_through + 1),
    ):
        count += blocked(altered, True)
    poisoned = replace(
        w,
        weather_times=np.r_[t, t[-1] + 10800],
        air_c=np.vstack((w.air_c, np.full((1, 3), np.nan))),
    )
    poisoned.air_c[n + 1 :] = np.nan
    safe = drive(poisoned, allow_unverified_archive=True)
    np.testing.assert_array_equal(safe.air_c, permitted.air_c)
    np.testing.assert_array_equal(safe.dew_c, permitted.dew_c)
    complete = replace(w, weather_received=w.issue, history_received=w.issue)
    # Counterfactual clock to test the API only, never used to authenticate a run.
    test = drive(complete)
    assert not test.issued and not test.missing_receipts
    np.testing.assert_array_equal(test.air_c, permitted.air_c)
    return {
        "issue": w.issue,
        "release": w.released,
        "cycle": w.cycle,
        "through": w.valid_through,
        "bracket": int(t[n]),
        "n": len(permitted.t),
        "persistence": permitted.persistence,
        "receipt_missing": list(permitted.missing_receipts),
        "blocked": count,
        "errors": err,
        "driver": details["air_sha"],
    }


if __name__ == "__main__":
    rows = {d: check(d) for d in regional.runners.KEYS}
    (STORE / "changeissue.json").write_text(
        json.dumps(rows, allow_nan=False, indent=2) + "\n"
    )
