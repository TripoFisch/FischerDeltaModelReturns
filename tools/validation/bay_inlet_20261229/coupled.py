"""Coupled deep, passive and wet-saddle exchanges. No empirical retiming."""

import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

import banks
import decisions
import drylimit
import overspill as sp
import peaks
import saddles
from original import GRIDS, PERIODS, H, frozen, mesh, read
from reduced import Delayed

LABELS = ("crosslag", "crossopen")


def bank_terms(dx, label):
    assert label in LABELS
    raw = banks.load(dx)
    old = raw["tau"]
    addition = saddles.load(dx).tangent.diagonal()
    assert addition.min() >= 0.0
    raw["tau"] = old.copy()
    if label == "crossopen":
        raw["tau"] *= raw["C"] / (raw["C"] + addition)
    else:
        assert np.array_equal(raw["tau"], old)
    assert np.max(raw["tau"] - old) < 1.0e-9
    report = {
        "affected": int(np.sum(raw["tau"] != old)),
        "maximum_old_s": old.max(),
        "maximum_new_s": raw["tau"].max(),
        "mean_old_s": old.mean(),
        "mean_new_s": raw["tau"].mean(),
        "nonzero_capacity": int(np.sum(addition > 0)),
    }
    return raw, report


def test(label, dx):
    bank, report = bank_terms(dx, label)
    f = Delayed(dx, bank, sp.DT)
    worst = 0.0
    for h in mesh.LEV:
        level = np.full_like(f.core, h, dtype=float)
        f.past = f.equilibrium(level)
        diff = abs(f.volume(level) - f.original.volume(level)).sum()
        worst = max(worst, diff)
    assert worst < 1.0
    report.update(max_discrepancy_m3=worst)
    return report


class Coupled(sp.Solver):
    def __init__(self, dx, label):
        data, report = bank_terms(dx, label)
        field = Delayed(dx, data, sp.DT)
        with (
            patch.object(sp, "physical", return_value=field),
            patch.object(saddles, "Overfall", drylimit.DryLimit),
        ):
            super().__init__(dx)
        self.audit.update(response=report)
        assert self.fields is field

    def advance(self, z, flux, inflow, increment, volume, sea, law, open_gate):
        f = self.fields
        if f.past is None:
            f.past = volume - f.mobile(z)
            assert np.min(f.past) > -1.0e-5
        result = super().advance(
            z, flux, inflow, increment, volume, sea, law, open_gate
        )
        f.change(result[0], result[4])
        return result


def parent(panel, dx, report):
    a = read(f"lag-{panel}-{dx}.json")
    b = read(f"overspill-{panel}-{dx}.json")
    assert a["identity"] == frozen("memory") and b["identity"] == frozen("spill")
    against_lag = {
        p: {
            s: report["stations"][s][p]["rmse"] - a["stations"][s][p]["rmse"]
            for s in H.TARGETS
        }
        for p in decisions.PANELS
    }
    against_instant = report["mean_rmse"]["paired"] - b["mean_rmse"]["paired"]
    worst = max(max(x.values()) for x in against_lag.values())
    return {
        "passed": bool(worst <= 0.01 and against_instant <= 0.0),
        "instant_difference": against_instant,
        "lag_station": against_lag,
    }


def run(label):
    assert label in LABELS
    lock = frozen("coupled")
    assert read("coupled-tests.json")["identity"] == lock
    comparisons = {}
    for dx in GRIDS:
        comparisons[dx] = {}
        for period in PERIODS:
            key = f"{label}-{period}-{dx}"
            assert not Path(key + ".json").exists()
            method = Coupled(dx, label)
            try:
                with patch.object(peaks, "Observer", sp.Watch):
                    _, report = peaks.solve(method, key, period, sp.DT)
                assert method.audit["steps"] == method.fields.stats["steps"] > 0
                comparisons[dx][period] = parent(period, dx, report)
            except (AssertionError, FloatingPointError, RuntimeError, ValueError) as e:
                report = {"failure": type(e).__name__, "reason": str(e)[:300]}
                comparisons[dx][period] = {"passed": False}
            H.save(
                key,
                {
                    "identity": lock,
                    "crossings": method.audit,
                    "volume_model": method.fields.stats,
                    **report,
                },
            )
            print(
                key,
                method.audit["steps"],
                report.get("mean_rmse", {}).get("paired", report.get("reason")),
                report.get("probes", {}).get("scored", {}).get("peak_ms"),
                flush=True,
            )
    decisions.evaluate(label)
    passed = read("decision-" + label + ".json")["passed"] and all(
        x["passed"] for y in comparisons.values() for x in y.values()
    )
    H.save("compare-" + label, {"parents": comparisons, "passed": passed})
    print(label, "including parents", passed, flush=True)


if __name__ == "__main__":
    assert frozen("spill") and frozen("memory")
    assert frozen("drylimit") == read("below.json")["lock"]
    for item in sys.argv[1:]:
        if item == "check":
            assert not Path("coupled-tests.json").exists()
            evidence = {key: {dx: test(key, dx) for dx in GRIDS} for key in LABELS}
            H.save("coupled-tests", {"identity": frozen("coupled"), "panels": evidence})
            print(evidence)
        else:
            run(item)
