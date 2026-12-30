"""Compare the portable source shadow under simulated perfect delivery only."""

import json
import sys
from pathlib import Path

import benicia as b
import gaps
import numpy as np
import replay
from tide_wake import predict


def run(water, archive, backfill):
    if (
        b.prior.sha(archive) != b.prior.ARCHIVE
        or b.check.sha(backfill) != b.check.SNAPSHOT
    ):
        raise ValueError("Unpinned source")
    output = {}
    for d in replay.DATES:
        inputs = b.load(water, d)
        issue, clock, q, _ = inputs
        t0, y0, _ = b.pairs(archive, issue - 7 * b.DAY, issue)
        support = {}
        maximum = 0.0
        for key, t, y in gaps.scenarios(issue, t0, y0):
            eligible = b.support(t, issue)["eligible"]
            for mode in ("wake", "shared", "relative"):
                row = support[key + "-" + mode] = {"eligible": eligible}
                try:
                    candidate = predict(issue, clock, q, t, t, y, style=mode)
                except ValueError as exc:
                    row["refusal"] = str(exc)
                    continue
                if not eligible:
                    raise ValueError("Unsupported forecast")
                if mode == "wake":
                    original, clipped = b.forecast(inputs, t, y)
                    assert not clipped["wake"]
                    diff = float(np.max(abs(candidate - original["wake"])))
                    maximum = max(maximum, diff)
                    if diff > 0.001:
                        raise ValueError("Independent forecast differs")
                n = len(candidate)
                row["prepared"] = {
                    "last": np.broadcast_to(y[-1], (n, 2)),
                    "daily": np.broadcast_to(
                        y[t > issue - b.WINDOW].mean(axis=0), (n, 2)
                    ),
                    "wake": candidate,
                }
        t, y, _ = b.pairs(
            backfill if d == "11-19" else archive, issue + 1, int(clock[-1])
        )
        runs = gaps.verify(inputs, support, t, y, np.random.default_rng(20261230))
        summary = {}
        for mode in ("wake", "shared", "relative"):
            trials = {
                k: v
                for k, v in runs.items()
                if k.endswith("-" + mode) and v["eligible"]
            }
            failed = [
                k
                for k, v in trials.items()
                if "refusal" in v
                or any(not x["passes"] for x in v["weight_lower"].values())
            ]
            summary[mode] = {"supported_inputs": len(trials), "failed": failed}
        output[d] = {"max_absolute_mg_l": maximum, "summary": summary, "trials": runs}
    return output


if __name__ == "__main__":
    records = run(*map(Path, sys.argv[1:4]))
    Path(sys.argv[4]).write_text(json.dumps(records, indent=2, allow_nan=False) + "\n")
    for d, case in records.items():
        print(d, case["max_absolute_mg_l"], case["summary"])
