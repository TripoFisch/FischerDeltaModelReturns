"""Verify source removal, site support, accounting and reported score summaries."""

import json
from dataclasses import dataclass

import numpy as np
from evaluate117 import attribution, grouped
from sources117 import CASES, DATES, HERE, LOCKED, PRIOR, alter


@dataclass
class Inputs:
    conc: dict
    boundary: dict


def synthetic():
    cfg = {"sediment": {"inflows": {"drainage": ["DR[0-9]"]}}}
    a = np.array([10.0, 20.0, 30.0])
    original = Inputs({"DR5": np.full(3, 20.0), "BIG": a}, {"edge": a})
    for kind in CASES:
        x, first, n = alter(kind, cfg, original, 10.0, np.arange(3), 1)
        assert first == (0 if kind == "bare" else 10) and n == 1
        target = {"no_new": [10, 20, 0], "seed_only": [0, 0, 0]}.get(kind, a)
        np.testing.assert_array_equal(x.boundary["edge"], target)
        np.testing.assert_array_equal(x.conc["BIG"], target)
        np.testing.assert_array_equal(
            x.conc["DR5"],
            {"no_new": [20, 20, 0], "no_drain": [0] * 3, "seed_only": [0] * 3}.get(
                kind, [20] * 3
            ),
        )
        np.testing.assert_array_equal(original.conc["DR5"], [20] * 3)
    parts = attribution({"paired": 10, "bare": 4, "seed_only": 2})
    assert parts == {"seed": 4, "incoming": 6, "interaction": 4}


def check():
    synthetic()
    prev = json.loads(PRIOR.read_bytes())["cases"]
    data = json.loads((HERE / "results.json").read_bytes())
    keys = list(data["10-18"]["ledger"])
    assert set(CASES) <= set(keys)
    assert set(data) == set(DATES)
    assert grouped(data, keys) == json.loads((HERE / "summary.json").read_bytes())
    assert (
        sum(
            s["observations"]["measured"]
            for r in data.values()
            for s in r["sites"].values()
        )
        == 17745
    )
    for d, row in data.items():
        old = prev[d]["ledger"]["combined"]
        y = row["ledger"]
        for m, r in y.items():
            assert r["water"] == prev[d]["water_override"] and r["water"]["water_pass"]
            assert r["closure"]["relative_error"] < 1.0e-7
            assert 0 <= r["retained_kg"] <= r["inherited_kg"]
            if m in (*LOCKED, "paired", "no_new"):
                assert r["issue"] == old["issue"]
            if m in ("cycle", "suspension"):
                p = r["conditioning"]
                assert (
                    p["start"] + 149 * 3600 == p["end"] < p["issue"]
                    and p["relative_error"] < 1.0e-7
                )
                assert p["included_bed_kg"] == (p["bed_kg"] if m == "cycle" else 0)
        assert y["paired"]["channel_hash"] == old["channel_hash"]
        assert (
            y["old_local"]["retained_kg"] + y["old_arms"]["retained_kg"]
            <= y["old_all"]["retained_kg"]
            == y["old_all"]["inherited_kg"]
        )
    print(
        "verified interventions, water, closure, support and station metrics",
        len(keys) * len(data),
    )


if __name__ == "__main__":
    check()
