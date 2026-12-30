"""One conservative hypothetical basin. Fit only the earlier overpasses and external data."""

import math
import numpy as np
from outlet_sources import (
    HERE,
    emit,
    read,
    clocks,
    samples,
    calendar,
    observed,
    intervals,
)
from water_balance import volume, storage, records, Storage
from inward import G, CAP, LAWS, supply
from rebank_inputs import FIXED

RULES = ("previous", "fixed", "gross", "power", "curve", *LAWS)
SOURCES = ("airport", "Daymet")
SCENARIOS = {
    "primary": ("mid", 0.0),
    "low": ("low", 0.0),
    "high": ("high", 0.0),
    "down": ("mid", -0.30),
    "up": ("mid", 0.30),
}


def forcing(first, last, source, case, area):
    """Separate daily calendar volumes into equal time fractions of an image interval.
    Split on receiving-stage boundaries. A missing hour gets only a scenario value.
    """
    raw, dt = samples(first, last)
    missing, shift = SCENARIOS[case]
    lower, upper = float(np.nanmin(raw)), float(np.nanmax(raw))
    fill = {"low": lower, "mid": (lower + upper) / 2, "high": upper}[missing]
    levels = np.where(np.isfinite(raw), raw, fill) + shift
    seconds = (clocks()[last] - clocks()[first]).total_seconds()
    dates = calendar(first, last)
    rainfall = np.array([observed()[1][source][day] for day in dates]) * 0.001 * area
    cuts = np.linspace(0, seconds, len(dates) + 1)
    hourly = np.cumsum(dt)
    grid = np.unique(np.r_[hourly[:-1], cuts])
    middle = (grid[1:] + grid[:-1]) / 2
    stage = levels[np.searchsorted(hourly, middle)]
    rain_rate = rainfall[np.searchsorted(cuts[1:], middle)] * len(dates) / seconds
    weights = np.diff(grid)
    assert abs(math.fsum(weights) - seconds) < 1e-5 and min(weights) > 0.0
    assert abs(math.fsum(rain_rate * weights) - math.fsum(rainfall)) < 1e-6
    return weights, stage, rain_rate


def pressure(lift, rule, c):
    h = np.maximum(lift, 0.0)
    if rule == "power":
        return np.minimum(CAP, c / np.maximum(h, 1.0e-12))
    if rule == "curve":
        return CAP * np.sqrt(np.maximum(0.0, 1.0 - h / c))
    raise ValueError(rule)


def calibrate(curve, window, conditions, rule):
    """Static fit along the previous linear-in-volume progression.
    Replay the previous period dynamically as a separate check on this assumption.
    """
    weight, external, rain = conditions
    q = window["net_loss_m3s"]
    if rule in ("fixed", "previous"):
        return (FIXED if rule == "fixed" else max(0.0, q)), None
    goal = q + float(np.average(rain, weights=weight))
    if rule == "gross":
        return max(0.0, goal), max(0.0, -goal)
    volumes = window["begin_m3"] - window["loss_m3"] * (
        np.cumsum(weight) - 0.5 * weight
    ) / sum(weight)
    internal = np.array([curve.level(v) for v in volumes])
    if rule in LAWS:
        factor = supply(rule, external, internal, window["begin_m"])
        average = float(np.average(factor, weights=weight))
        k = max(0.0, FIXED - goal) / average if average > 1.0e-12 else 0.0
        return k, FIXED - k * average - goal

    def prediction(c):
        return float(np.average(pressure(external - internal, rule, c), weights=weight))

    lo, hi = 1.0e-12, 1.0e6
    for _ in range(65):
        mid = math.sqrt(lo * hi)
        if prediction(mid) < goal:
            lo = mid
        else:
            hi = mid
    return hi, prediction(hi) - goal


def advance(curve, start, crest, forcing, rule, c, substep, sink_scale=FIXED):
    """Balance rain and one-way inflow against a single bounded sink."""
    if rule not in RULES or not (
        start >= 0 and c >= 0 and substep > 0 and sink_scale > 0
    ):
        raise ValueError("Invalid initial state or law")
    debit = returned = rain_total = unused = 0.0
    v = start
    for length, outside, precip in zip(*forcing):
        length, outside, precip = map(float, (length, outside, precip))
        assert length > 0 and precip >= 0 and math.isfinite(outside)
        n = math.ceil(length / substep)
        step = length / n
        for _ in range(n):
            wet = 0.0 if rule in ("previous", "fixed") else precip * step
            rain_total += wet
            v += wet
            entering = 0.0
            sink = c
            if rule in ("power", "curve"):
                lift = max(0.0, outside - curve.level(v))
                if rule == "power":
                    sink = min(CAP, c / max(1.0e-12, lift))
                else:
                    sink = CAP * math.sqrt(max(0.0, 1.0 - lift / c))
            elif rule in LAWS:
                z = curve.level(v)
                head = max(0.0, outside - z)
                if rule == "linear":
                    factor = head
                elif rule == "opening":
                    factor = math.sqrt(2 * G * head)
                else:
                    factor = max(0.0, outside - max(z, crest)) ** 1.5
                entering = min(c * factor * step, max(0.0, volume(curve, outside) - v))
                sink = sink_scale
            returned += entering
            v += entering
            leaving = min(v, sink * step)
            unused += sink * step - leaving
            debit += leaving
            v -= leaving
            assert v >= 0.0
    gap = v + debit - (start + rain_total + returned)
    assert abs(gap) < 1.0e-4 and min(debit, returned, unused, rain_total) >= 0.0
    level = curve.level(v)
    assert abs(volume(curve, level) - v) < 1.0e-4
    return dict(
        end_m3=v,
        end_m=level,
        inward_m3=returned,
        rain_m3=rain_total,
        removed_m3=debit,
        unmet_m3=unused,
        residual_m3=gap,
    )


def test():
    box = Storage([0.0], [], 100.0)
    args = (np.array([100.0]), np.array([1.0]), np.array([1.0]))
    assert advance(box, 50.0, 1.0, args, "gross", 1.0, 10.0)["end_m3"] == 50.0
    dry = advance(box, 0.0, 1.0, args, "gross", 2.0, 10.0)
    assert dry["end_m3"] == dry["inward_m3"] == 0 and dry["unmet_m3"] == 100.0
    for law in RULES:
        trial = advance(
            box, 0.0, 0.5, (args[0], np.zeros(1), np.zeros(1)), law, 0.5, 5.0
        )
        assert trial["end_m3"] == trial["removed_m3"] == trial["inward_m3"] == 0.0
        a = advance(box, 500.0, 0.5, args, law, 2.0, 10.0)
        b = advance(
            Storage([3.0], [], 100.0),
            500.0,
            3.5,
            (args[0], args[1] + 3.0, args[2]),
            law,
            2.0,
            10.0,
        )
        assert abs(a["end_m3"] - b["end_m3"]) < 1e-6
    assert advance(box, 500.0, 0.5, args, "previous", 1.0, 10.0)["end_m3"] == 400.0
    for law in LAWS:
        assert advance(box, 500.0, 0.5, args, law, 2.0, 10.0)["inward_m3"] >= 0.0
    try:
        advance(box, -1.0, 0.5, args, "gross", 0.0, 10.0)
    except ValueError:
        pass
    else:
        raise AssertionError("Negative mass accepted")


def run():
    test()
    curve = storage()
    full = read(HERE / "budget.json")["full_area_m2"]
    inputs = records()[:4]
    columns = "target training source case law scale static_error_m3s dynamic_error_m3s end_m3 end_m inward_m3 rain_m3 removed_m3 unmet_m3 residual_m3 fine_m3 fine_m".split()
    forecasts = []
    largest = 0.0
    for source in SOURCES:
        for case in SCENARIOS:
            series = {a: forcing(a, b, source, case, full) for a, b in intervals()[:3]}
            for r in inputs:
                prior, future = series[r["a"]], series[r["b"]]
                next_day = next(b for a, b in intervals() if a == r["b"])
                for law in RULES:
                    c, residual = calibrate(curve, r, prior, law)
                    check = advance(
                        curve, r["begin_m3"], r["begin_m"], prior, law, c, 1800.0
                    )
                    historical = (r["end_m3"] - check["end_m3"]) / r["seconds"]
                    trial = advance(
                        curve, r["end_m3"], r["begin_m"], future, law, c, 1800.0
                    )
                    fine = (
                        advance(curve, r["end_m3"], r["begin_m"], future, law, c, 900.0)
                        if case == "primary"
                        else None
                    )
                    largest = max(
                        largest,
                        *[abs(t["residual_m3"]) for t in (check, trial, fine) if t],
                    )
                    forecasts.append(
                        [
                            next_day,
                            r["phase"],
                            source,
                            case,
                            law,
                            c,
                            residual,
                            historical,
                            *trial.values(),
                            fine["end_m3"] if fine else None,
                            fine["end_m"] if fine else None,
                        ]
                    )
    assert len(forecasts) == len(SOURCES) * len(SCENARIOS) * 4 * len(RULES)
    assert all(len(row) == len(columns) for row in forecasts)
    emit(
        dict(
            columns=columns,
            forecasts=forecasts,
            largest_abs_m3=largest,
            cases=SCENARIOS,
            sink_scale_m3s=FIXED,
            pressure_cap_m3s=CAP,
            time_step_ceiling_s=[1800.0, 900.0],
            interpretation="Hindcasts with later measured BEN and daily rain except net controls. Positive static or dynamic error means training loss too large. The target image never sets a law parameter.",
        ),
        "flow",
    )
    print(len(forecasts), "records, maximum mass residual", largest)
    for law in RULES:
        subset = [row for row in forecasts if row[4] == law]
        piece = [row for row in subset if row[3] == "primary"]
        print(
            law,
            "infeasible",
            sum(abs(row[6] or 0) > 1e-6 for row in subset),
            "max historical discrepancy",
            max(abs(row[7]) for row in subset),
            "max refined difference in m",
            max(abs(row[9] - row[-1]) for row in piece),
        )


if __name__ == "__main__":
    run()
