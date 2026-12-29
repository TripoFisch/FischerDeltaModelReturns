"""Apply a common recorded speed and station decision to all follow-up treatments."""

from pathlib import Path

import numpy as np

from original import GRIDS, PERIODS, H, frozen, read

PANELS = ("paired", "both_00")


def point(period, dx, test):
    control = read(f"ref-{period}-{dx}.json")
    assert control["supported"] and control["identity"] == frozen("trace")
    if "probes" not in test:
        return {
            "ready": False,
            "passed": False,
            "failure": test.get("failure", "unknown"),
        }
    signals = {}
    h = test["hydraulics"]
    before = control["hydraulics"]
    for panel in PANELS:
        sites = {
            s: test["stations"][s][panel]["rmse"]
            - control["stations"][s][panel]["rmse"]
            for s in H.TARGETS
        }
        mean = test["mean_rmse"][panel] - control["mean_rmse"][panel]
        signals[panel] = {
            "mean_rms_change_m": mean,
            "change_m": sites,
            "retained": mean <= 0.01 and max(sites.values()) <= 0.02,
        }
    current = test["probes"]["scored"]
    original = control["probes"]["scored"]["peak_ms"]
    speed = current["peak_ms"]
    exchange = h["mean_scored_prism_m3"] / before["mean_scored_prism_m3"] - 1
    linear = max(
        abs(p["extreme"]["linear_momentum_error_m"]) for p in test["probes"].values()
    )
    grades = {
        "stage": all(s["retained"] for s in signals.values()),
        "exchange": abs(exchange) < 0.05,
        "closures": h["starts"] == before["starts"]
        and h["first_closed"] == before["first_closed"],
        "speed": speed <= 8.0,
        "subcritical": current["max_reference_froude"] <= 1.0,
        "smaller": dx != 100 or speed <= 0.8 * original,
        "positive": h["min_cell_volume_m3"] > 0.0,
        "head": linear < 1.0e-7,
        "prior_criteria": test["decision"]["passes"],
    }
    return {
        "ready": True,
        "water": signals,
        "before_ms": original,
        "trial_ms": speed,
        "relative_exchange_change": exchange,
        "relative_speed_change": speed / original - 1,
        "grades": grades,
        "passed": all(grades.values()),
    }


def evaluate(label, periods=PERIODS):
    matrix = {}
    for period in periods:
        fit = {
            dx: point(period, dx, read(f"{label}-{period}-{dx}.json")) for dx in GRIDS
        }
        both = all(v["ready"] for v in fit.values())
        change = fit[100]["trial_ms"] / fit[200]["trial_ms"] - 1.0 if both else None
        valid = both and abs(change) <= 0.20 and all(v["passed"] for v in fit.values())
        matrix[period] = {"panels": fit, "resolution_change": change, "passed": valid}
        print(
            label, period, "relative speed change", change, "passed", valid, flush=True
        )
    assert not Path("decision-" + label + ".json").exists()
    H.save(
        "decision-" + label,
        {"cases": matrix, "passed": all(v["passed"] for v in matrix.values())},
    )


def guard(fields):
    from original import physical

    base = physical(fields.grid.dx)
    difference = fields.curve.sum(axis=1) - base.curve.sum(axis=1)
    worst = float(np.max(abs(difference)))
    assert worst < 1.0
    return {
        "stage_count": len(difference),
        "max_difference_m3": worst,
        "mean_total_volume_m3": fields.nominal.sum(),
        "mean_area_m2": fields.grid.storage.sum(),
    }
