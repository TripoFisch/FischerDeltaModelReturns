"""Measure unadjusted channel responses to the three moisture trajectories."""

from functools import lru_cache

import numpy as np
from moisture_runs import MODES, PRIOR, U, digest, load
from sections import review
from targets import LAYOUT, campaign


@lru_cache(maxsize=3)
def solution(day, mode):
    f = U / "vapour" / mode / (day + "-trial.npz")
    info = load(f.with_suffix(".json"))
    assert info["trial"] == digest(f) and info["thermal"] == digest(
        U / "vapour" / mode / (day + "-C.npz")
    )
    control = PRIOR["issues"][day]["meta"]
    assert all(
        info[k] == control[k]
        for k in ("issue", "cycle", "weather", "water", "extended")
    )
    with np.load(f) as data:
        result = {k: data[k] for k in data.files}
    n = info["quarters"]
    np.testing.assert_array_equal(
        result["times"][:n], info["issue"] + np.arange(1, n + 1) * 900
    )
    return result, info


def daycode(t):
    return next(d for d, q in PRIOR["issues"].items() if q["meta"]["issue"] == t)


def projected(frame, name, *_):
    d = daycode(frame.issue)
    index = list(LAYOUT).index(name)
    cases = {}
    for mode in MODES:
        x, meta = solution(d, mode)
        assert len(frame.t) == meta["quarters"]
        cases[mode] = x["channel"][: len(frame.t), index]
    return cases, {}


def run():
    review("moisture", MODES, projected)
    file = U / "moisture.json"
    raw = load(file)
    for d, q in raw["issues"].items():
        q["physics"] = {
            mode: load(U / "vapour" / mode / (d + "-trial.json")) for mode in MODES
        }
    campaign.save(file, raw)


if __name__ == "__main__":
    run()
