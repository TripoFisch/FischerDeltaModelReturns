"""Reproduce the previous branch forecasts before adding the new forcing."""

import numpy as np
from az_score import score
from bl_score import gate, observed_episodes
from ri_model import scores

from sp_evidence import KEYS, pulse, upstream
from sp_model import PRIMARY, build, dates, target
from sp_source import RZ, check, read, save


def test():
    check("pre")
    assert read("choice", RZ)["selected"] == PRIMARY
    results = {}
    for y in (2023, 2024, 2026):
        when = dates(y)
        c = target(y, when)
        np.testing.assert_allclose(
            c[:, :2] * 9 / 5 + 32, [[55.0, 56.0], [56.0, 60.0]], rtol=0, atol=1e-10
        )
        results[str(y)] = {"change_seconds": when, "before_and_after_c": c[:, :2]}
    save("schedule", results)


def evaluate(y):
    f, pred, obs, clean, stamp, counts = build(y, "main")
    daily = score(obs, pred, stamp)
    events = observed_episodes(y, "spring", pred, obs, stamp)
    tests = gate(daily, events)
    stress = {"clean": score(obs, pred, stamp, clean)}
    for mode in ("embargo", "civil"):
        _, raw, t, _, g, log = build(y, mode)
        stress[mode] = {
            "support": log["main"],
            "scores": scores(t[:, 5:8], {k: raw[k] for k in KEYS}, g),
        }
    diagnostic = pulse(y, f, obs, pred)
    release = upstream(y, f)
    save(f"paths-{y}", counts)
    save(f"scores-{y}", daily)
    save(f"alerts-{y}", events)
    save(f"sensitivity-{y}", stress)
    save(f"pulse-{y}", diagnostic)
    save(f"source-{y}", release)
    print(y, counts["main"], tests[PRIMARY], [k for k, v in tests.items() if v["both"]])
    return tests


if __name__ == "__main__":
    import sys

    if sys.argv[1:] == ["test"]:
        test()
    elif sys.argv[1:] == ["evaluate"]:
        check("chosen")
        save("results", {str(y): evaluate(y) for y in (2023, 2024, 2026)})
    else:
        raise ValueError("Unexpected phase")
