"""Reapply the heat solver with prescribed moisture, retaining every launch clock."""

import copy
import json
import multiprocessing as mp
import os
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fdmr_plugins.river_routing.heat import vapour_mmhg
from forcing import weather
from records import ROOT, load
from replay_sites import KEYS, LAYOUT, WEATHER, cross, digest
from run_weather import archive, partial

MODES = ("relative", "depression", "issued")
PRIOR = load(ROOT / "tidalreach.json")
U = Path(os.environ["U"])


def invert(e):
    if not np.all(np.isfinite(e) & (e > 0)):
        raise ValueError("Vapour pressure must be positive")
    ratio = np.log(e / 4.596)
    return 237.3 * ratio / (17.27 - ratio)


def model(mode, past, ta, dew):
    if past.shape != (2, 672) or not np.isfinite(past).all():
        raise ValueError("Need a full atmospheric week")
    a, d = past.reshape(2, 7, 96)
    d = np.minimum(a, d)
    if mode == "relative":
        ratio = np.mean(vapour_mmhg(d) / vapour_mmhg(a), axis=0)
        pred = invert(vapour_mmhg(ta) * np.resize(ratio, len(ta)))
    elif mode == "depression":
        pred = ta - np.resize(np.mean(a - d, axis=0), len(ta))
    elif mode == "issued":
        pred = dew
    else:
        raise ValueError(mode)
    if not np.isfinite(pred).all():
        raise ValueError("Missing forecast dew point")
    return np.minimum(ta, pred)


def change(day, mode, raw, packet, sky):
    origin = sky["origin"]
    cut = (origin - raw["start"]) // 900 + 1
    size = WEATHER[day]["common_s"] // 900
    assert raw["issue"] == origin and cut >= 672
    control, _ = partial(raw, sky, "all")
    assert packet["weather"] == control["weather"]
    archive_input, support = weather(raw, sky)
    assert support >= size * 900
    proposed = copy.deepcopy(packet)
    weather_row = proposed["weather"]
    previous = np.array(
        [weather_row[k][cut - 672 : cut] for k in ("air_temperature", "dew_point")]
    )
    ta = np.array(weather_row["air_temperature"][cut:])
    baseline = np.array(weather_row["dew_point"][cut:])
    issued = np.array(archive_input["weather"]["dew_point"][cut:])
    output = model(mode, previous, ta, issued)
    assert len(output) >= size and (output <= ta).all()
    weather_row["dew_point"][cut:] = output.tolist()
    for k, x in weather_row.items():
        assert x[:cut] == raw["weather"][k][:cut]
        if k != "dew_point":
            assert x == packet["weather"][k]
    diff = (output - baseline)[:size]
    return proposed, {
        "quarters": int(size),
        "avg": float(diff.mean()),
        "mae": float(abs(diff).mean()),
        "extreme": float(abs(diff).max()),
    }


def run(job):
    day, mode = job
    out = U / "vapour" / mode
    out.mkdir(parents=True, exist_ok=True)
    old, sky, _, _ = archive(day)
    ref = PRIOR["issues"][day]["meta"]
    assert old["issue"] == ref["issue"] == sky["origin"]
    assert (
        old["driver_sha256"] == ref["weather"]
        and old["cycle"] == ref["cycle"] < ref["issue"]
    )
    assert (
        old["water"] == ref["water"]
        and old["supported_h"] * 3600 == WEATHER[day]["common_s"]
    )
    target = U / "extended" / (day + "-targets.npz")
    assert digest(target) == ref["extended"]
    with np.load(target) as z:
        times = z["times"].copy()
        ids = z["ids"].tolist()
        np.testing.assert_array_equal(z["names"], list(LAYOUT))
    orig = cross.inputs
    meta = {k: ref[k] for k in ("issue", "cycle", "weather", "water", "extended")}
    rows = []
    heat = []
    loss = []

    def interact(case, packet, branch):
        _, water, _, raw, g, _w, _geom, all_times = case
        assert water == ref["water"] and branch == "C"
        proposed, details = change(day, mode, raw, packet, sky)
        meta.update(details)
        src, start, air = orig(case, proposed, branch)
        at = np.array([g.channel_ids.index(c) for c in ids])
        step = air.step

        def capture(i, tr, sections, flow, dt):
            step(i, tr, sections, flow, dt)
            if all_times[i] <= ref["issue"] or all_times[i] % 900:
                return
            assert all_times[i] == times[len(rows)]
            vals = np.bincount(g.net.channel_of, tr.v * tr.c) / np.bincount(
                g.net.channel_of, tr.v
            )
            y = vals[at].astype(np.float32).astype(float)
            rows.append(y)
            heat.append(air.flux(i, y))
            loss.append((air.flux(i, y - 0.1) - air.flux(i, y + 0.1)) / 0.2)

        air.step = capture
        return src, start, air

    with patch.object(cross, "inputs", interact):
        cross.run(
            (
                day,
                ("C",),
                Path(os.environ["W"]),
                Path(os.environ["X"]),
                Path(os.environ["REF"]),
                out,
            )
        )
    assert len(rows) == len(times)
    source = out / (day + "-C.npz")
    proof = load(source.with_suffix(".json"))
    closure = proof["budget"]["relative_error"]
    assert closure < 1e-7
    file = out / (day + "-trial.npz")
    np.savez(file, times=times, channel=rows, channel_flux=heat, channel_loss=loss)
    meta.update(closure=closure, thermal=digest(source), trial=digest(file))
    file.with_suffix(".json").write_text(json.dumps(meta, allow_nan=False) + "\n")
    print(day, mode, "complete", flush=True)


if __name__ == "__main__":
    tasks = [(d, m) for m in MODES for d in KEYS]
    if sys.argv[1:] == ["check"]:
        run(tasks[0])
    else:
        with mp.get_context("spawn").Pool(3) as pool:
            list(pool.imap_unordered(run, tasks, chunksize=1))
