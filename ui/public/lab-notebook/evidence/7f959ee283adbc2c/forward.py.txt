"""No future image may inform estimated loss or the issued water surface."""

import numpy as np
from address import digest, save
from edge import check
from fields import HERE, PAIRS, PARTIAL, PRIMARY, geometry, inputs, loss_rates, read
from frame import IDS, level, tile


def fit(b, y0, y1, phase):
    support = (y0 >= 0) & (y1 >= 0) & (tile == phase)
    assert support.sum() > 0
    h0, h1 = (level(b[support], y[support]) for y in (y0, y1))
    assert np.isfinite(h0) and np.isfinite(h1)
    return h0, h1, int(support.sum())


def rates(model, h0, h1, seconds):
    out = {k: (k, model.estimate(k, h0, h1, seconds)) for k in model.drives}
    out.update(loss_rates())
    out["hold_stage"] = ("stage", 0.0)
    return out


def issue(model, b, curve, y0, y1, phase, seconds, leads):
    # Only the two prior observations enter this function.
    h0, h1, count = fit(b, y0, y1, phase)
    v0, v1 = [model.at("volume", h) for h in [h0, h1]]
    report = {
        "training_cells": count,
        "earlier_m": h0,
        "issue_m": h1,
        "earlier_m3": v0,
        "issue_m3": v1,
        "elapsed_s": seconds,
        "earlier_higher": h0 > h1,
        "missing_observation_hold": int(((tile != phase) & (y1 < 0)).sum()),
        "rates": {},
    }
    outputs = {}
    for name, (law, rate) in rates(model, h0, h1, seconds).items():
        report["rates"][name] = {"coordinate": law, "rate": rate}
        timeline = {}
        state = {}
        prior = v1
        for d, elapsed in sorted(leads.items()):
            h, empty = model.advance(law, h1, rate, elapsed)
            volume = model.at("volume", h)
            check_volume = float(curve.volume(h))
            residual = abs(check_volume - volume)
            assert residual < 1e-4 and volume <= prior + 1e-5 and volume >= 0
            if law == "volume":
                assert abs(volume - max(0.0, v1 - max(0.0, rate) * elapsed)) < 1e-5
            prior = volume
            state[d] = {
                "height_m": h,
                "remaining_m3": volume,
                "removed_m3": v1 - volume,
                "check_m3": residual,
                "empty": empty,
            }
            timeline[d] = b < h
        outputs[name] = (timeline, state)
    last = np.where(y1 >= 0, y1 == 1, b < h1)
    outputs["hold_image"] = ({d: last for d in leads}, None)
    return report, outputs


def error(y, p, take, baseline):
    valid = (y >= 0) & take
    a = y[valid] == 1
    b = p[valid]
    delta = baseline[valid] != a
    return {
        "cells": len(a),
        "seen": int(a.sum()),
        "model": int(b.sum()),
        "false_wet": int((b & ~a).sum()),
        "false_dry": int((a & ~b).sum()),
        "error": int((a != b).sum()),
        "fixed": int((delta & (b == a)).sum()),
        "harmed": int((~delta & (b != a)).sum()),
    }


def pool(rows):
    out = {k: sum(r[k] for r in rows) for k in rows[0]}
    assert out["false_wet"] + out["false_dry"] == out["error"]
    union = out["seen"] + out["false_wet"]
    out["iou"] = (out["seen"] - out["false_dry"]) / union if union else None
    out["gain_both"] = all(r["fixed"] > r["harmed"] for r in rows)
    return out


def timing(current, images, sequence, take):
    # Count first dry interval, censoring at the last broad-support scene.
    truth = np.stack([images[d] for d in sequence])
    live = (current == 1) & take & np.all(truth >= 0, axis=0)
    actual = truth[:, live] == 1

    def rank(wet):
        return np.argmax(np.vstack([~wet, np.ones((1, wet.shape[1]), bool)]), axis=0)

    a = rank(actual)

    def compare(pred):
        p = rank(np.stack([pred[d][live] for d in sequence]))
        return {
            "initially_wet": len(a),
            "early": int((p < a).sum()),
            "late": int((p > a).sum()),
            "matched": int(((p == a) & (a < len(sequence))).sum()),
            "both_censored": int(((a == p) & (a == len(sequence))).sum()),
            "rewetted_observed": int(((~actual[:-1]) & actual[1:]).any(axis=0).sum()),
            "excluded": int((take & ~live).sum()),
        }

    return compare


def run(model, b, curve, images, times, pair):
    early, start = pair
    dt = (times[start] - times[early]).total_seconds()
    leads = {
        d: (times[d] - times[start]).total_seconds()
        for d in sorted(images)
        if d > start
    }
    wide = [d for d in leads if d not in PARTIAL]
    folds = []
    for phase in (0, 1):
        test = tile != phase
        y0, y1 = images[early], images[start]
        info, mode = issue(model, b, curve, y0, y1, phase, dt, leads)
        # Changing the held-out training marks cannot move any hydraulic forecast.
        f0, f1 = [np.where(test, 0, y) for y in (y0, y1)]
        assert fit(b, f0, f1, phase) == fit(b, y0, y1, phase)
        clock = timing(y1, images, wide, test)
        cases = {}
        for name, (pred, state) in mode.items():
            cases[name] = {
                "state": state,
                "clock": clock(pred),
                "scores": {
                    d: error(images[d], pred[d], test, mode["volume"][0][d])
                    for d in leads
                },
            }
        folds.append({"phase": phase, "inputs": info, "methods": cases})
    summary = {}
    grouped_clock = {}
    for name in folds[0]["methods"]:
        comparison = [f["methods"][name] for f in folds]
        summary[name] = {d: pool([x["scores"][d] for x in comparison]) for d in leads}
        joined = {
            k: sum(x["clock"][k] for x in comparison) for k in comparison[0]["clock"]
        }
        assert (
            joined["early"]
            + joined["late"]
            + joined["matched"]
            + joined["both_censored"]
            == joined["initially_wet"]
        )
        assert joined["initially_wet"] + joined["excluded"] == len(IDS)
        grouped_clock[name] = joined
    for values in summary.values():
        for d, record in values.items():
            assert record["cells"] == (images[d] >= 0).sum()
            assert (
                record["error"]
                == summary["volume"][d]["error"] + record["harmed"] - record["fixed"]
            )
    return {
        "previous": early,
        "origin": start,
        "elapsed_s": leads,
        "partial": [d for d in PARTIAL if d in leads],
        "next_full": wide[0],
        "folds": folds,
        "combined": summary,
        "drying_intervals": grouped_clock,
    }


def decision(results):
    outcomes = {}
    for method in ("shore", "coarse", "compact", "stage", "jones", "pond"):
        exams = {}
        for issue_date, d in PRIMARY.items():
            primary = results["majority"][issue_date]["combined"]
            strict = results["core"][issue_date]["combined"]
            exams[issue_date] = {
                "both_primary": primary[method][d]["gain_both"],
                "not_worse_than_hold": primary[method][d]["error"]
                <= primary["hold_image"][d]["error"],
                "no_strict_loss": strict[method][d]["error"]
                <= strict["volume"][d]["error"],
            }
        outcomes[method] = {
            "checks": exams,
            "passed": all(all(v.values()) for v in exams.values()),
        }
    return outcomes


def evaluate():
    metadata, data, times = inputs()
    model, beds, curve = geometry()
    results = {}
    for i, key in enumerate(["majority", "core"]):
        b = beds[i]
        images = {d: v[i] for d, v in data.items()}
        results[key] = {}
        for pair in PAIRS:
            case = run(model, b, curve, images, times, pair)
            results[key][pair[1]] = case
            print(
                key,
                pair[1],
                [
                    (
                        round(f["inputs"]["rates"]["volume"]["rate"], 3),
                        round(f["inputs"]["rates"]["stage"]["rate"] * 86400000, 2),
                    )
                    for f in case["folds"]
                ],
            )
            print("day", *case["combined"])
            for day in case["elapsed_s"]:
                print(
                    day, *[values[day]["error"] for values in case["combined"].values()]
                )
    save(HERE / "fields.json", metadata)
    save(HERE / "scores.json", results)
    verified = {
        "validations": decision(results),
        "boundary_checks": check(),
        "volume_checks": model.checks,
        "n_levels": len(model.levels),
        "unsupported_cells": [int(sum(~np.isfinite(b))) for b in beds],
        "sha256": {
            name: digest(HERE / name)
            for name in [
                "plan.md",
                "fields.py",
                "edge.py",
                "forward.py",
                "fields.json",
                "scores.json",
            ]
        },
    }
    save(HERE / "verified.json", verified)
    print("passes", [k for k, r in verified["validations"].items() if r["passed"]])
    assert read(HERE / "scores.json") == results


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    evaluate()
