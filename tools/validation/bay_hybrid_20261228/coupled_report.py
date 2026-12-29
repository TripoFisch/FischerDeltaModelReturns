"""Verify observation and initial-condition changes under the same perturbation."""

from contextlib import chdir
import os
from pathlib import Path
import sys

import numpy as np

from change_skill import inputs, get, save, HERE, CASES, read
from common_screen import screen
from compare_west import broad
from gauge_prediction import ALIASES, rt
from renewal import retention, adjustments
from second_pass import setup as second_setup, score
import survivor

SCENARIOS = ("omit", "west", "east", "high", "low")
LAWS = ("pushold", "traceold")


def qualify(name):
    (survivor.setup if name in survivor.ARMS else second_setup)(name)
    records = read(HERE / (name + "-robust-omit-west-east-high-low-summary.json"))
    scope = read(HERE / (name + "-stress-scope.json"))
    assert len(scope["channels"]) == 34
    assert set(records) == {k + str(c) for k in SCENARIOS for c in scope["channels"]}
    assert all(v["verified"] for v in records.values())


def weights():
    base = read(HERE / "point-inputs.json")
    tables = {}
    for c in CASES:
        with chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / c):
            st, _ = rt.frozen(c)
        w, _, g, i, last, _, clock, gauges, *_ = st
        times, issue, _, _, names = inputs(c)
        idx = np.searchsorted(clock, times)
        np.testing.assert_array_equal(clock[idx], times)
        assert clock[i] == issue
        subset = {}
        for site, k, _ in gauges:
            station = ALIASES.get(site, site)
            if station not in base[c]["history"]:
                continue
            j = names.index(station)
            assert not 2 <= j < 10
            profile = retention(
                w.volume[i : last + 1, k].astype(float),
                w.flow[i + 1 : last + 1, k].astype(float),
                g.dt,
            )
            subset[j] = (
                g.channel_ids[k],
                base[c]["history"][station],
                {a: profile[a][idx - i - 1] for a in LAWS},
            )
        tables[c] = (times, subset)
    return tables


def apply(data, law):
    def update(c, record, t, y):
        clocks, subset = data[c]
        np.testing.assert_array_equal(t, clocks)
        out = y.copy()
        for j, (reach, obs, profiles) in subset.items():
            event = record["direction"] if record["channel"] == reach else None
            if event == "omit":
                continue
            ratio = {"low": 0.97, "high": 1.03}.get(event, 1.0)
            level = dict(mean=obs["mean"] * ratio, variance=obs["variance"] * ratio**2)
            gain = adjustments(y[:100, j].mean(), level)["outside"]
            out[:, j] *= 1.0 + gain * profiles[law]
        np.testing.assert_array_equal(out[:, 2:10], y[:, 2:10])
        assert np.isfinite(out).all() and out.min() >= 0
        return out

    return update


def run(name):
    qualify(name)
    table = weights()
    for c in CASES:
        for law in LAWS:
            with (
                get(c, "prior") as p,
                get(c, law + "outside") as tested,
                get(c, name) as trial,
            ):
                update = apply(table, law)
                neutral = {"direction": None, "channel": -1}
                reference = update(c, neutral, p["t"], p["y"])
                np.testing.assert_array_equal(reference, tested["y"])
                y = update(c, neutral, trial["t"], trial["y"])
                np.savez_compressed(
                    HERE / (c + "-combo" + law + ".npz"), t=trial["t"], y=y
                )
    choices = [name] + [k + "outside" for k in LAWS] + ["combo" + k for k in LAWS]
    checks = screen("coupled", choices)
    data = read(HERE / "coupled-scores.json")
    qual = read(HERE / "coupled-paired.json")["stats"]
    head = {}
    for law in LAWS:
        key = "combo" + law
        comparison = head[key] = {}
        whole = checks[key]["bands"]["whole-all"]
        ok = checks[key]["safe"]
        for prior in (name, law + "outside"):
            swap = {
                c: {
                    b: {s: dict(row, prior=row[prior]) for s, row in sites.items()}
                    for b, sites in g.items()
                }
                for c, g in data.items()
            }
            test = comparison[prior] = broad(swap, key)["bands"]
            ok &= all(not v["losses"] for v in test.values())
            ok &= whole["new"] >= checks[prior]["bands"]["whole-all"]["new"]
            ok &= whole["mean"] < checks[prior]["bands"]["whole-all"]["mean"]
        for period in ("whole", "five"):
            src = qual[period][name]
            combo = qual[period][key]
            assert src["wins"] == combo["wins"]
            assert src["mean_rmse"][name] == combo["mean_rmse"][key]
        comparison["nominal"] = bool(ok)
        if ok:
            score.assess(SCENARIOS, transform=apply(table, law), label=key + "-")
            stress = read(
                HERE
                / (key + "-" + name + "-robust-omit-west-east-high-low-summary.json")
            )
            comparison["failed"] = [k for k, v in stress.items() if not v["verified"]]
            print(key, comparison["failed"])
        comparison["passed"] = bool(ok and not comparison["failed"])
    options = [
        (checks[key]["bands"]["whole-all"]["mean"], key)
        for key, v in head.items()
        if v["passed"]
    ]
    save(
        "coupled-check.json",
        dict(control=name, head=head, choice=min(options)[1] if options else None),
    )


if __name__ == "__main__":
    run(sys.argv[1])
