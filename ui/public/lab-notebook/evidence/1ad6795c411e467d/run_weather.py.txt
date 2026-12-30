"""Counterfactual weather coverage with fixed water and thermal initialization."""

import copy
import json
import multiprocessing as mp
import os
from pathlib import Path
from unittest.mock import patch

import numpy as np
from memory import SITES, digest, oq
from origin import KEYS, cross

MODES = ("all", "week", "three", "ten", "observed")
LIMIT = {"week": 7, "three": 3, "ten": 10}
FIELDS = ("air_temperature", "dew_point", "wind_speed", "cloud_cover")
HERE = Path(__file__).resolve().parent
PREVIOUS = HERE.parent / "heat216_residence_20261230"


def read(p):
    return json.loads(p.read_bytes())


def archive(day):
    old = read(PREVIOUS / "pondflux-levels.json")["issues"][day]["meta"]
    place = Path(os.environ["X"]) / ("sky_extra" if day == "09-18" else "sky")
    directory = PREVIOUS.parent / (
        "delta_sky_extra_20261230" if day == "09-18" else "delta_sky_runs_20261230"
    )
    ref = read(directory / "driver.json")
    f = place / "driver.json"
    assert digest(f) == ref["driver_sha256"] == old["driver_sha256"]
    raw = read(f)[day]
    assert (
        raw["origin"] == old["issue"] and raw["cycle"] == old["cycle"] < raw["origin"]
    )
    return old, raw, ref["coverage"][day], place


def partial(data, sky, mode):
    """Join once at issue, then repeat a full previous day beyond the cutoff."""
    outlet = copy.deepcopy(data)
    ix = (data["issue"] - data["start"]) // 900 + 1
    gap = 900 * np.arange(1, len(data["weather"]["air_temperature"]) - ix + 1)
    week = oq.weekly_weather(data, np.asarray)
    assert week is not None
    h = np.array([p["t"] - sky["origin"] for p in sky["points"]])
    if mode == "observed":
        n = 0
    elif mode == "all":
        n = len(h)
    else:
        n = int(np.count_nonzero(h <= LIMIT[mode] * 86400))
    supported = int(h[n - 1]) if n else 0
    sample = gap.copy()
    if 0 < n < len(h):
        assert supported >= 86400
        tail = sample > supported
        sample[tail] = supported - 86400 + ((gap[tail] - supported - 1) % 86400) + 1
        assert np.all(sample <= supported)
    future = {}
    for field in FIELDS:
        if field in ("dew_point", "cloud_cover") or n == 0:
            pred = week[field][ix:].copy()
        else:
            source = np.array([p[field] for p in sky["points"][:n]])
            pred = np.interp(sample, h[:n], source)
            correction = (data["weather"][field][ix - 1] - source[0]) * np.maximum(
                0.0, 1.0 - sample / 86400
            )
            pred += correction
            if field == "wind_speed":
                pred = np.maximum(pred, 0.0)
        if field == "dew_point":
            pred = np.minimum(pred, future["air_temperature"])
        if field == "cloud_cover":
            pred = np.clip(pred, 0.0, 1.0)
        assert np.isfinite(pred).all()
        future[field] = pred
        outlet["weather"][field][ix:] = pred.tolist()
        outlet["weather_support"][field]["forecast"] = bool(n)
    return outlet, supported


def screened(data, sky, mode):
    new, supported = partial(data, sky, mode)
    sentinel = copy.deepcopy(sky)
    for point in sentinel["points"]:
        if point["t"] > sky["origin"] + supported:
            for k in FIELDS:
                point[k] = 9999.0
    other, same = partial(data, sentinel, mode)
    assert supported == same and other["weather"] == new["weather"]
    return new, supported


def replay(job):
    day, mode = job
    w = Path(os.environ["W"])
    x = Path(os.environ["X"])
    db = Path(os.environ["REF"])
    saved = Path(os.environ["BASETHERM"]) / "expanded" / "control"
    target = Path(os.environ["U"]) / "forcing" / mode
    target.mkdir(exist_ok=True, parents=True)
    old, sky, _ref, _ = archive(day)
    original = cross.inputs
    log = read(saved / (day + "-capture.json"))
    assert log["original"] == old["restored"]["array"] and log["water"] == old["water"]
    cases = saved / (day + "-extended.npz")
    assert digest(cases) == log["extended"]
    with np.load(cases) as data:
        times = data["times"]
        direct = data["temperatures"][:, : len(log["names"])].astype(np.float32)
    note = {
        "issue": old["issue"],
        "cycle": old["cycle"],
        "water": old["water"],
        "driver": old["driver_sha256"],
    }
    rows = []

    def inputs(case, packet, name):
        _, water, _cfg, raw, g, _, _, clock = case
        assert water == old["water"] and name == "C"
        restored, _ = partial(raw, sky, "all")
        assert restored["weather"] == packet["weather"]
        proposal, supported = screened(raw, sky, mode)
        cut = (packet["issue"] - packet["start"]) // 900 + 1
        for k, a in proposal["weather"].items():
            assert a[:cut] == raw["weather"][k][:cut]
        note["supported_s"] = supported
        src, initial, air = original(case, proposal, name)
        columns = np.array([g.channel_ids.index(i) for i in log["channel_ids"]])
        previous = air.step

        def monitor(i, tr, geometry, flow, dt):
            previous(i, tr, geometry, flow, dt)
            if clock[i] <= old["issue"] or clock[i] % 900:
                return
            assert clock[i] == times[len(rows)]
            label = g.net.channel_of
            means = np.bincount(label, tr.v * tr.c) / np.bincount(label, tr.v)
            rows.append(means[columns].astype(np.float32))

        air.step = monitor
        return src, initial, air

    with patch.object(cross, "inputs", inputs):
        cross.run((day, ("C",), w, x, db, target))
    path = target / (day + "-C.npz")
    out = read(path.with_suffix(".json"))
    values = np.array(rows)
    assert values.shape == direct.shape and np.isfinite(values).all()
    if mode == "all":
        np.testing.assert_array_equal(values, direct)
        assert digest(path) == log["original"]
    else:
        keep = times <= old["issue"] + note["supported_s"]
        np.testing.assert_array_equal(values[keep], direct[keep])
    with np.load(path) as data:
        np.testing.assert_array_equal(
            data["future"], values[:, [log["names"].index(s) for s in SITES]]
        )
    note.update(
        thermal=digest(path),
        relative_error=out["budget"]["relative_error"],
        projected_steps=len(times),
        hash_previous=log["extended"],
    )
    arrays = target / (day + "-all.npz")
    np.savez(arrays, temperatures=values, times=times)
    note["columns"] = digest(arrays)
    (target / (day + "-receipt.json")).write_text(
        json.dumps(note, allow_nan=False) + "\n"
    )
    print(day, mode, note["supported_s"] // 3600, flush=True)


def run():
    with mp.get_context("spawn").Pool(3) as pool:
        # Stop before any changed-weather runs if a control fails.
        for modes in [("all",), MODES[1:]]:
            jobs = [(d, m) for d in KEYS for m in modes]
            list(pool.imap_unordered(replay, jobs, chunksize=1))


if __name__ == "__main__":
    run()
