"""Run only air-temperature perturbations using the previous bounded replay harness."""

import copy
import multiprocessing as mp
import sys
from unittest.mock import patch

import moisture_runs as runners
import numpy as np

# Archive checks use a second research import path. Keep it out of spawned solver workers.
ORIGINAL_PATH = sys.path.copy()
from aircells import MODES, curves, fingerprint

sys.path[:] = ORIGINAL_PATH
from moisture import daycode, solution
from records import ROOT, load
from run_weather import oq, partial
from sections import review
from targets import LAYOUT, U, campaign

FROZEN = load(ROOT / "aircells.json")


def replace_air(day, mode, raw, packet, sky):
    issue, t, fc = curves(day)
    assert (
        fingerprint(fc) == FROZEN[day]["prediction"]
        and issue == packet["issue"] == sky["origin"]
    )
    original, _ = partial(raw, sky, "all")
    assert original["weather"] == packet["weather"]
    changed = copy.deepcopy(packet)
    rows = changed["weather"]
    k = (issue - packet["start"]) // 900 + 1
    y = np.array(rows["air_temperature"])
    age = t - issue
    step = 900 * np.arange(1, len(y) - k + 1)
    if mode == "difference":
        # The cycle-plus-difference forecast contains no additional launch ramp.
        extended = np.interp(step, age, fc[mode][:, 0])
    else:
        old = fc["site"][:, :3]
        pattern = old.mean(axis=1)
        if mode == "advection":
            from aircells import archive

            alpha = archive(day)["alpha"]
            pattern = old[:, :2].mean(axis=1) * (1 - alpha) + old[:, 2] * alpha
        extended = np.interp(step, age, pattern) + (y[k - 1] - pattern[0]) * np.maximum(
            0, 1 - step / 86400
        )
    indices = age // 900 - 1
    limit = runners.WEATHER[day]["common_s"] // 900
    keep = indices < limit
    np.testing.assert_allclose(
        extended[indices[keep]], fc[mode][keep, 0], rtol=0, atol=1e-9
    )
    assert np.isfinite(extended).all() and max(step[:limit]) <= max(age)
    week = oq.weekly_weather(raw, np.asarray)
    dew = np.minimum(week["dew_point"][k:], extended)
    rows["air_temperature"][k:] = extended.tolist()
    rows["dew_point"][k:] = dew.tolist()
    for field, v in rows.items():
        assert v[:k] == raw["weather"][field][:k]
    delta = (extended - y[k:])[:limit]
    return changed, {
        "quarters": int(limit),
        "avg": float(delta.mean()),
        "mae": float(abs(delta).mean()),
        "extreme": float(abs(delta).max()),
        "air_sha": FROZEN[day]["prediction"],
    }


def solve(job):
    with patch.object(runners, "change", replace_air):
        runners.run(job)


def effect(frame, name, *_):
    d = daycode(frame.issue)
    j = list(LAYOUT).index(name)
    return {m: solution(d, m)[0]["channel"][: len(frame.t), j] for m in MODES}, {}


def run():
    review("regionalheat", MODES, effect)
    path = U / "regionalheat.json"
    raw = load(path)
    for day, item in raw["issues"].items():
        item["physics"] = {
            m: load(U / "vapour" / m / (day + "-trial.json")) for m in MODES
        }
    campaign.save(path, raw)


if __name__ == "__main__":
    if sys.argv[1:] == ["run"]:
        tasks = [(d, m) for m in MODES for d in runners.KEYS]
        with mp.get_context("spawn").Pool(3) as pool:
            list(pool.imap_unordered(solve, tasks, chunksize=1))
    else:
        run()
