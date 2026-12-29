"""Fixed-flow held comparisons. No coefficients estimated from test discharge pairs."""

import sys
from dataclasses import asdict

from flume_geometry import shape
from flume_measurements import (
    BED,
    CHALLENGE,
    LOW,
    MYERS,
    PRIMARY,
    ROUGH,
    TRAIN,
    measures,
)
from flume_physics import Params, calibrate
from flume_scores import (
    current,
    partition,
    physical,
    score_card,
    short,
    slice_info,
    summary,
    wide,
)
from flume_sources import save

MODELS = ("single", "divided", "wall", "exchange")
DRAGS = (0.0, 0.003, 0.01, 0.03, 0.1)


def outfit(name, rows, sec, slope):
    h, q, measured = rows.T
    return sec, h, q, (measured if slope == "recorded" else slope)


def fit_set(label, rows, sec, slope, drag):
    data = [outfit(label, rows, sec, slope)]
    return {name: (name, calibrate(data, name, drag)) for name in MODELS}


def bench(kind="high", slope=BED, offset=0.0, meter=1.0, alt=False, full=False):
    train = {}
    cases = {}
    portions = {}
    for label in PRIMARY:
        values = measures(label).copy()
        a, b = partition(values, kind)
        values[:, 0] += offset
        values[:, 1] *= meter
        portions[label] = slice_info(values, a, b)
        if a.sum() < 8 or b.sum() < 1:
            continue
        sec = shape(label, alt)
        train[label] = outfit(label, values[a], sec, slope)
        cases[label] = (sec, values[a], values[b])
    # One drag coefficient across the entire training subset. Estimate
    # local resistance again for each alternative, using only the same rows.
    linked = calibrate(list(train.values()), "exchange")
    panels = {}
    fits = {}
    for label, (section, source, target) in cases.items():
        original, single = current(section, source)
        if original is None:
            portions[label]["stock"] = "fit unavailable"
            continue
        scores = {
            "sturgeon": score_card(original, section, target),
            "power": score_card(single, section, target),
            "wide": score_card(wide(section), section, target),
        }
        options = fit_set(label, source, section, slope, linked.drag)
        if full:
            for k in DRAGS:
                p = calibrate([train[label]], "exchange", k)
                options["drag_" + str(k)] = ("exchange", p)
        for key, (model, p) in options.items():
            s = target[:, 2] if slope == "recorded" else slope
            scores[key] = physical(section, target, p, model, s)
        panels[label] = scores
        fits[label] = {
            "hinge": original.q_break,
            "area_b": original.area_b,
            "width_b": original.width_b,
            "fitted": {k: asdict(p) for k, (name, p) in options.items()},
        }
    report = summary(panels)
    return {"split": portions, "shared": asdict(linked), "fits": fits, "scores": report}


def independent(labels):
    # No local observations from outside these three series enter a fit.
    supplied = [outfit(k, measures(k), shape(k), BED) for k in TRAIN]
    fitted = {name: calibrate(supplied, name) for name in MODELS}
    panels = {}
    for label in labels:
        sec = shape(label)
        actual = measures(label)
        scores = {"wide": score_card(wide(sec), sec, actual)}
        for name, p in fitted.items():
            values = Params(0.01, 0.01, p.drag) if label in MYERS else p
            scores[name] = physical(sec, actual, values, name)
        if label not in MYERS:
            # Keep the single-section comparison on both one resistance
            # and a separate calibration for the rough surface.
            same = [v for v in supplied if (v[0].name in ROUGH) == (label in ROUGH)]
            scores["single_surface"] = physical(
                sec, actual, calibrate(same, "single"), "single"
            )
        panels[label] = scores
    return {
        "fitted": {k: asdict(p) for k, p in fitted.items()},
        "scores": summary(panels),
    }


def stress():
    tests = {
        "other_slope": {"slope": LOW},
        "recorded_gradient": {"slope": "recorded"},
        "grouped": {"kind": "grouped"},
        "other_wall": {"alt": True},
    }
    for stage in (-1.0, -0.5, 0.5, 1.0):
        tests[f"shift_mm_{stage}"] = {"offset": stage / 1000}
    for flow in (-3, -1, 1, 3):
        tests[f"flow_pct_{flow}"] = {"meter": 1 + flow / 100}
    out = {}
    for key, parameters in tests.items():
        result = bench(**parameters)
        compact = {}
        for site, model in result["scores"].items():
            compact[site] = {
                k: {
                    f: v[f]["rmse"]
                    for f in ("level_mm", "area_pct", "width_pct", "mean_speed_pct")
                }
                for k, v in model.items()
            }
        out[key] = {
            "shared": result["shared"],
            "split": result["split"],
            "scores": compact,
        }
        print(
            key,
            [
                (m, round(compact["all"][m]["level_mm"], 3))
                for m in ("sturgeon", "divided", "exchange")
            ],
        )
    save("stress", out)


def regular():
    for k in ("high", "interior"):
        trial = bench(k, full=True)
        save(k, trial)
        print(k, trial["shared"], short(trial["scores"]))
    for key, labels in (
        ("transfer", CHALLENGE),
        ("diagnostics", ("A5", "A7B")),
        ("myers", MYERS),
    ):
        trial = independent(labels)
        save(key, trial)
        print(key, short(trial["scores"]))


if __name__ == "__main__":
    if sys.argv[1:] == ["compare"]:
        regular()
    elif sys.argv[1:] == ["stress"]:
        stress()
    else:
        raise ValueError("Specify compare or stress")
