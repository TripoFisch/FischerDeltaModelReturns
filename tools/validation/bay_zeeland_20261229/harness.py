"""Developer controls under strict four-gauge windows and the previous archive hashes."""

import json
import os
from pathlib import Path

import numpy as np
import zeedata
from barrier import CASES
from zeedata import BOUT, CALENDAR, TARGETS, calendar
from zeenetwork import run
from zeescore import assess

ROOT = Path(os.environ["ST"])
DUTCH = Path(os.environ["DUTCH"])
zeedata.LAB = Path(os.environ["NLD"]) / "lab"
ORIGINAL = CASES["current"]
OPENINGS = CASES["geometry"]
SITES = [BOUT, *TARGETS]


def save(name, results):
    Path(name + ".json").write_text(
        json.dumps(
            results,
            allow_nan=False,
            indent=2,
            sort_keys=True,
            default=lambda x: x.item(),
        )
        + "\n"
    )


def development(period):
    assert period in CALENDAR
    receipts = json.loads((DUTCH / "replay-inputs.json").read_bytes())
    assert receipts["input_ids"] == zeedata.sources()
    return zeedata.read(period)[0]


def previous(period, step, kind):
    assert period in CALENDAR and kind in ("current", "geometry")
    file = ("control" if kind == "current" else "barriers") + f"-{period}-{step}.json"
    return json.loads((DUTCH / file).read_bytes())[kind]


def exact(period, streams, s=600):
    _t0, t1, t2 = calendar(period)
    times = np.arange(max(t1, *(streams[k][0][0] for k in SITES)), t2 + 1, s)
    assert np.all(times % 600 == 0)
    measured = {}
    for k in SITES:
        t, z, _ok = streams[k]
        indices = np.searchsorted(t, times)
        assert np.array_equal(t[indices], times)
        measured[k] = z[indices]
    return times, measured


def control(period, streams, step, kind):
    sim = run(period, streams, step, CASES[kind])
    scores = assess(period, streams, sim)
    verify = previous(period, step, kind)
    for site in TARGETS:
        assert (
            abs(
                scores["stations"][site]["paired"]["rmse"]
                - verify["stations"][site]["paired"]["rmse"]
            )
            < 1.0e-9
        )
    t, observed = exact(period, streams)
    idx = np.searchsorted(sim["times"], t)
    assert np.array_equal(sim["times"][idx], t)
    model = {BOUT: sim["sea"][idx], **{k: sim["stages"][k][idx] for k in TARGETS}}
    assert np.allclose(model[BOUT], observed[BOUT], atol=1.0e-6)
    return t, observed, model, sim


def wrap(x):
    return (x + np.pi) % (2 * np.pi) - np.pi


def harmonics(times, measurements, complex_fit=True):
    h = (times - times[0]) / 3600
    periods = [12.4206, 12.0, 25.81934, 23.93447] if complex_fit else [12.4206]
    w = 2 * np.pi / periods[0]
    basis = [np.ones(len(h)), h / h.max() - 0.5]
    for p in periods:
        a = h * 2 * np.pi / p
        basis.extend([np.cos(a), np.sin(a)])
    x = np.column_stack(basis)
    records = {}
    prev = None
    for site in SITES:
        y = measurements[site]
        c, _, rank, _ = np.linalg.lstsq(x, y, rcond=None)
        assert rank == x.shape[1]
        k = c[2] - 1j * c[3]
        if prev is None:
            prev = reference = k
        p = wrap(np.angle(prev) - np.angle(k))
        r = wrap(np.angle(reference) - np.angle(k))
        records[site] = {
            "mean": c[0],
            "amplitude_m": abs(k),
            "delay_from_previous_min": 60 * p / w,
            "delay_from_mouth_min": 60 * r / w,
            "gain_from_previous": abs(k / prev),
            "residual_rms_m": np.sqrt(np.mean((y - x @ c) ** 2)),
            "n": len(y),
            "condition": np.linalg.cond(x),
        }
        prev = k
    return records


def diagnose(times, measured, modeled):
    result = {}
    for richer in (False, True):
        obs = harmonics(times, measured, richer)
        pred = harmonics(times, modeled, richer)
        comparison = {}
        for k in TARGETS:
            a, b = obs[k], pred[k]
            timing = b["delay_from_mouth_min"] - a["delay_from_mouth_min"]
            angle = timing / 60 * (2 * np.pi / 12.4206)
            tide = abs(
                b["amplitude_m"] * np.exp(-1j * angle) - a["amplitude_m"]
            ) / np.sqrt(2.0)
            comparison[k] = {
                "amplitude_m": b["amplitude_m"] - a["amplitude_m"],
                "lag_min": timing,
                "m2_rms_m": tide,
                "incremental_delay_min": b["delay_from_previous_min"]
                - a["delay_from_previous_min"],
            }
        result["joint" if richer else "single"] = {
            "measured": obs,
            "modeled": pred,
            "difference": comparison,
        }
    return result
