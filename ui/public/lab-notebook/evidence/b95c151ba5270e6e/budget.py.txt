"""Historical finite removal bounds on the corrected New Hope terrain."""

from pathlib import Path
import sys
import numpy as np

from address import HERE, save
from frame import (
    z,
    inside,
    pixel_area,
    prepare,
    representation,
    mark,
    level,
    tile,
    check,
    Curve,
    Sump,
    passes,
    lowpoints,
    START,
    MID,
    END,
    DATES,
)
from route import trace, spread
from saddles import report_balance

RATES = {300: 300 * (0.3048**3), 780: 780 * (0.3048**3)}
SCENARIOS = {
    "linear": (True, None),
    "cap_300": (True, 300),
    "cap_780": (True, 780),
    "run_300": (False, 300),
    "run_780": (False, 780),
}


def remaining(start, minimum, elapsed, target=None, capacity=None):
    """All limits constrain the SAME loss. Never add the rates together."""
    assert 0 <= minimum <= start + 1e-4 and elapsed > 0
    desired = 0 if target is None else target
    assert 0 <= desired <= start + 1e-4
    ceiling = start if capacity is None else capacity * elapsed
    assert ceiling >= 0
    removal = max(0.0, min(start - desired, start - minimum, ceiling))
    final = max(start - removal, minimum)
    residual = report_balance(start, removal + final)
    assert removal <= ceiling + 1.0e-6 and final >= minimum
    return final, removal, residual


def controls():
    assert remaining(100, 12, 4, 20, 5)[:2] == (80, 20)
    assert remaining(100, 50, 4, 20, 40)[:2] == (50, 50)
    assert remaining(100, 12, 4, 20, 40)[:2] == (20, 80)
    assert remaining(100, 12, 4, None, 40)[:2] == (12, 88)
    assert remaining(100, 12, 4, None, 0)[:2] == (100, 0)
    assert remaining(0, 0, 1, None, 400)[:2] == (0, 0)
    # Weighted receiver thresholds must reduce to unrestricted access when
    # there is no additional pass between contact and receiving water.
    a = np.array([[1.0, 2.0, -5.0], [0.0, 2.0, 4.0], [1.0, 3.0, 5.0]])
    keep = np.ones_like(a, bool)
    q = a == 0.0
    np.testing.assert_array_equal(
        spread(a, keep, np.where(q, a, np.inf)), passes(a, keep, q)
    )


def losses(measured, sim, control, test):
    use = test & (measured >= 0)
    truth = measured[use] == 1
    selected = sim[use]
    baseline = control[use]
    return dict(
        cells=int(use.sum()),
        water=int(truth.sum()),
        model=int(selected.sum()),
        excess=int((selected & ~truth).sum()),
        missed=int((~selected & truth).sum()),
        errors=int((selected != truth).sum()),
        corrected=int(((baseline != truth) & (selected == truth)).sum()),
        harmed=int(((baseline == truth) & (selected != truth)).sum()),
    )


def merge(rows):
    result = {k: sum(x[k] for x in rows) for k in rows[0]}
    union = result["water"] + result["excess"]
    result["iou"] = (result["water"] - result["missed"]) / union if union else None
    assert result["errors"] == result["missed"] + result["excess"]
    return result


def routes(all_ditches, paths):
    result = {
        "uniform": z[inside],
        "all_ditches": passes(z, inside, all_ditches)[inside],
    }
    for name, levels in paths.items():
        assert np.all(levels[inside] >= z[inside])
        result[name + "_lift_every_contact"] = passes(z, inside, np.isfinite(levels))[
            inside
        ]
        result[name + "_route"] = spread(z, inside, levels)[inside]
        assert np.all(result[name + "_route"] >= result[name + "_lift_every_contact"])
    return result


def trial(field, phase, images, times, terrain, bed, curve, legacy):
    observed = {d: images[d][field] for d in DATES}
    hold = tile != phase
    start, finish = [level(bed[~hold], observed[d][~hold]) for d in (START, END)]
    va, vb = map(float, (curve.volume(start), curve.volume(finish)))
    duration = (times[END] - times[START]).total_seconds()
    required = (va - vb) / duration
    assert va > vb > 0 and start > finish
    targets = {}
    control = {}
    for day in DATES[1:]:
        seconds = (times[day] - times[START]).total_seconds()
        volume = max(0.0, va - required * seconds)
        targets[day] = (seconds, volume)
        control[day] = bed < curve.elevation(volume)
    # The legacy low point depends on the April image fit. Retain it only
    # as a spatial control. Other paths come entirely from observed geometry.
    locations, _ = lowpoints(z, inside, finish)
    low = locations[0]
    if low not in legacy:
        seed = np.zeros_like(inside)
        seed.flat[low] = True
        legacy[low] = passes(z, inside, seed)[inside]
    paths = dict(
        terrain,
        single_low=legacy[low],
        all_ditches_and_low=np.minimum(terrain["all_ditches"], legacy[low]),
    )
    output = dict(
        train=phase,
        start_m=start,
        finish_m=finish,
        start_m3=va,
        finish_m3=vb,
        elapsed_s=duration,
        mean_loss_m3_s=required,
        mean_loss_cfs=required / (0.3048**3),
        earlier_low_reference=low,
        paths={},
    )
    for label, threshold in paths.items():
        model = Sump(z[inside], threshold, start, pixel_area, Curve)
        report_balance(va, model.initial)
        floor = model.fixed
        info = dict(
            minimum_m3=floor, finish_inaccessible_m3=max(0.0, floor - vb), scenarios={}
        )
        for scenario, (bounded, cfs) in SCENARIOS.items():
            rate = None if cfs is None else RATES[cfs]
            row = {}
            previous = va
            last_time = 0.0
            for day, (seconds, wanted) in targets.items():
                final, removed, residual = remaining(
                    va, floor, seconds, wanted if bounded else None, rate
                )
                assert final <= previous + 1.0e-5
                assert (
                    rate is None
                    or previous - final <= rate * (seconds - last_time) + 1.0e-4
                )
                previous = final
                last_time = seconds
                wet, surface, err = model.at_volume(final)
                proposed = mark(wet)
                if label == "uniform" and scenario == "linear":
                    np.testing.assert_array_equal(proposed, control[day])
                stats = losses(observed[day], proposed, control[day], hold)
                row[day] = dict(
                    target_m3=wanted,
                    actual_m3=final,
                    removed_m3=removed,
                    balance_error_m3=max(residual, err),
                    scores=stats,
                )
            info["scenarios"][scenario] = row
        output["paths"][label] = info
    return output


def aggregate(folds):
    results = {}
    max_error = 0.0
    for name in folds[0]["paths"]:
        result = {}
        for scenario in SCENARIOS:
            tests = {}
            for date in DATES[1:]:
                rows = [f["paths"][name]["scenarios"][scenario][date] for f in folds]
                max_error = max(max_error, max(r["balance_error_m3"] for r in rows))
                summary = merge([r["scores"] for r in rows])
                summary["gain_both"] = all(
                    r["scores"]["corrected"] > r["scores"]["harmed"] for r in rows
                )
                summary["target_reached_both"] = all(
                    abs(r["actual_m3"] - r["target_m3"]) < 0.0001 for r in rows
                )
                tests[date] = summary
            result[scenario] = tests
        results[name] = result
    for row in results.values():
        for tests in row.values():
            for day, q in tests.items():
                base = results["uniform"]["linear"][day]
                assert q["cells"] == base["cells"] and q["water"] == base["water"]
                assert q["errors"] == base["errors"] + q["harmed"] - q["corrected"]
    return results, max_error


def main(prior, folder):
    controls()
    inputs, images, times = prepare()
    crossings, all_ditches, paths = trace(prior, folder)
    terrain = routes(all_ditches, paths)
    bed, curve = representation(True)
    report = dict(
        inputs=inputs,
        topology=crossings,
        nominal_m3_s=RATES,
        threshold_checks=check(Curve),
        temporal_modes=SCENARIOS,
        runs={},
        eligible=[],
    )
    legacy = {}
    for field, tag in enumerate(("majority", "core")):
        folds = [
            trial(field, p, images, times, terrain, bed, curve, legacy) for p in (0, 1)
        ]
        totals, residual = aggregate(folds)
        report["runs"][tag] = dict(folds=folds, combined=totals, max_error_m3=residual)
        print(
            tag,
            "rates",
            [
                (
                    round(f["mean_loss_cfs"], 2),
                    round(f["start_m3"]),
                    round(f["finish_m3"]),
                )
                for f in folds
            ],
        )
        print("path | floors | 6 April, 22 April, 8 May, 24 May mistakes by case")
        for name, data in totals.items():
            print(
                name,
                [round(f["paths"][name]["minimum_m3"]) for f in folds],
                [[st["errors"] for st in day.values()] for day in data.values()],
            )
        print("maximum balance residual", residual)
    # Require a confirmed directed receiver before evaluating a promotion
    # gate. Uncertain paths remain diagnostics even if their score improves.
    if "directed" in paths:
        primary = report["runs"]["majority"]["combined"]
        secondary = report["runs"]["core"]["combined"]
        for name in ("directed_route", "directed_lift_every_contact"):
            for case in SCENARIOS:
                pair = primary[name][case]
                if not pair[MID]["gain_both"] or not pair[END]["target_reached_both"]:
                    continue
                if pair[END]["errors"] > primary["uniform"]["linear"][END]["errors"]:
                    continue
                if all(
                    secondary[name][case][d]["errors"]
                    <= secondary["uniform"]["linear"][d]["errors"]
                    for d in (MID, END)
                ):
                    report["eligible"].append([name, case])
    save(HERE / "results.json", report)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 4:
        raise SystemExit("Supply event, line, outlet caches with assertions")
    main(Path(sys.argv[2]), Path(sys.argv[3]))
