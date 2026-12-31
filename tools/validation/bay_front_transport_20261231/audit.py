"""Rebuild sealed predictions and aggregate scores in memory on the fixed inputs."""
import gzip
import json
from pathlib import Path
import sys

import numpy as np

import clocks
import clock_scores
import comparison
import coupled
import network
import origins
import recovery
import sensitivity
import timing
from grid import HOUR, check


def guardrails():
    # A missing last hour of tidal data is allowed. Seven hours of lag can only
    # supply the slow mean. A sparse last day must not receive this relaxation.
    sample = np.full(14*24, 3.)
    for lag, fast, slow in ((6, "ok", "ok"), (7, "age", "older_mean"),
                            (9, "age", "older_mean"), (10, "age", "age"), (13, "age", "age")):
        data = sample.copy()
        data[-lag+1:] = np.nan
        check(network.tide(data)[0] == fast, "wrong tide lag")
        reason, value = network.tide(data, background=True)
        check(reason == slow, "wrong background lag")
        if slow == "older_mean":
            check(abs(value[0]-3.) < 1.e-10 and not np.any(value[1]), "late tide leak")
    sample[:105] = np.nan
    check(network.tide(sample, background=True)[0] == "coverage", "sparse donor")
    # A whole half-day with the wrong sign must count as a miss, not an exact match.
    for hours in (12, 24):
        clock = (1+np.arange(hours))*HOUR
        obs = np.arange(hours, dtype=float)
        observations = [(0, 1, clock, obs, np.stack([obs, -obs], axis=1))]
        score = timing.events(timing.event(observations, .5, hours))
        check(score["misses"] == [0, 1] and score["hours"] == [0., float(hours)]
              and score["false"] == [0, 1], "event treatment")
    x = np.arange(-25., 1.)
    check(np.isclose(clocks.lunar_mean(x), -clocks.PERIOD/2), "lunar integral")


def serial(data):
    return json.loads(json.dumps(data, allow_nan=False))


def audit(base, dest):
    guardrails()
    original = json.loads((dest/"receipt.json").read_bytes())
    for tag, file, records, build, metrics, compare in (
            ("receipt", "series", {}, origins.generate, "timing", timing.verify),
            ("recovered", "enriched", dict(original=original["digest"], methods=recovery.ALL),
             recovery.replays, "sensitivity", sensitivity.analysis),
            ("coupled", "combined", {}, lambda root, rec: coupled.joined(root, dest, rec),
             "comparison", comparison.compare),
            ("clocks", "slow", {}, lambda root, rec: clocks.forecast(root, dest, rec),
             "clock_scores", clock_scores.assess)):
        count = 0
        with gzip.open(dest/(file+".jsonl.gz")) as f:
            for new, stored in zip(build(base, records), f, strict=True):
                check(serial(new) == json.loads(stored), f"{tag} replay at {count}")
                count += 1
        expected = json.loads((dest/(tag+".json")).read_bytes())
        for field in ("digest", "sealed"):
            del expected[field]
        check(serial(records) == expected, tag+" receipt mismatch")
        score = serial(compare(base, dest))
        check(score == json.loads((dest/(metrics+".json")).read_bytes()), metrics+" mismatch")
        print(tag, count, "forecasts, receipts and all scores reproduced")


if __name__ == "__main__":
    audit(*map(Path, sys.argv[1:3]))
