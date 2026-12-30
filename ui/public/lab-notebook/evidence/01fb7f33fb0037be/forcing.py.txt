"""Conditional water-budget checks with adjacent precipitation and stage observations."""

import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
from address import save
from fields import HERE as PRIOR
from fields import PAIRS, PARTIAL, PRIMARY, geometry, inputs, read
from forward import error, pool
from frame import IDS, MID, START, denominator, index, inside, pixel_area, tile, z
from precip import HERE, digest, retrieve
from spectral import data

DAY = 86400
EVENT = Path(sys.argv[1])
AREA = float(inside.sum() * pixel_area)


def receipts():
    for file in ("verified", "optics", "spectral", "overlap", "checks"):
        for name, sha in read(PRIOR / (file + ".json"))["sha256"].items():
            assert digest(PRIOR / name) == sha
    return read(PRIOR / "scores.json")


def total(records, a, b, shift=0):
    start = date.fromisoformat(a) + timedelta(days=1 + shift)
    n = (date.fromisoformat(b) - date.fromisoformat(a)).days
    values = [records.get(start + timedelta(days=i)) for i in range(n)]
    return None if None in values else float(sum(values))


def projected(start, seconds, outflow, rain, model, curve):
    available = start + rain
    released = min(available, outflow * seconds)
    remaining = available - released
    h = model.from_coord("volume", remaining)
    residual = abs(curve.volume(h) + released - available)
    assert min(remaining, released, start, rain) >= 0 and residual < 1.0e-4
    return {
        "surface_m": h,
        "remaining_m3": remaining,
        "removal_m3": released,
        "rain_m3": rain,
        "residual_m3": float(residual),
    }


def wet_trial(
    raw, model, curve, threshold, images, folds, origin, prior, posterior, covered
):
    target = PRIMARY[origin]
    records = []
    for f in folds:
        seed = f["inputs"]
        duration = raw[origin]["elapsed_s"][target]
        previous = seed["elapsed_s"]
        take = tile != f["phase"]
        net = seed["rates"]["volume"]["rate"]
        gross = net + covered * prior * 0.001 / previous
        next_net = raw[target]["folds"][f["phase"]]["inputs"]["rates"]["volume"]["rate"]
        next_gross = next_net + covered * posterior * 0.001 / duration
        ref = threshold < f["methods"]["volume"]["state"][target]["height_m"]
        result = {}
        for k, rate, mm in (
            ("repeated_net", net, 0.0),
            ("zero_new_rain", gross, 0.0),
            ("observed_next_rain", gross, posterior),
        ):
            budget = projected(
                seed["issue_m3"], duration, rate, mm * 0.001 * covered, model, curve
            )
            pred = threshold < budget["surface_m"]
            score = error(images[target], pred, take, ref)
            if k == "repeated_net":
                np.testing.assert_array_equal(ref, pred)
                assert f["methods"]["volume"]["scores"][target] == score
            result[k] = {"water": budget, "score": score}
        records.append(
            {
                "phase": f["phase"],
                "net_m3_s": net,
                "gross_m3_s": gross,
                "next_net_m3_s": next_net,
                "next_gross_m3_s": next_gross,
                "net_change_m3_s": next_net - net,
                "gross_change_m3_s": next_gross - gross,
                "tests": result,
            }
        )
    return {
        "folds": records,
        "hold_image": raw[origin]["combined"]["hold_image"][target],
        "combined": {
            k: pool([r["tests"][k]["score"] for r in records]) for k in result
        },
    }


def climate(raw, model, beds, curve, images, records):
    cases = {}
    for lag in (-1, 0, 1):
        pairs = {a: total(records, a, b, lag) for a, b in PAIRS}
        tests = {}
        for a, b in PAIRS[:2]:
            one, two = pairs[a], pairs[b]
            if one is None or two is None:
                continue
            runs = {}
            for i, support in enumerate(("majority", "core")):
                previous = raw[support]
                states = {d: w[i] for d, w in images.items()}
                runs[support] = {
                    name: wet_trial(
                        previous,
                        model,
                        curve,
                        beds[i],
                        states,
                        previous[b]["folds"],
                        b,
                        one,
                        two,
                        size,
                    )
                    for name, size in (("whole", AREA), ("half", 0.5 * AREA))
                }
            tests[b] = runs
        cases[str(lag)] = {
            "interval_mm_by_start": pairs,
            "changes": tests,
            "renewal_mm": total(records, PARTIAL[0], MID, lag),
        }
    return cases


def refill(cells, h):
    """Minimize missing local water. Dry the smallest depths first."""
    subset = inside & np.isin(index, IDS[cells])
    groups = index[subset]
    heights = z[subset]
    order = np.lexsort((-heights, groups))
    keys = groups[order]
    zz = heights[order]
    tally = 0.0
    counted = 0
    removed = 0
    for j in np.flatnonzero(cells):
        left, right = keys.searchsorted(IDS[j]), keys.searchsorted(IDS[j], side="right")
        depths = h - zz[left:right]
        wet = depths[depths > 0]
        count = max(0, len(wet) - int(denominator[j]) // 2)
        if count:
            assert np.all(np.diff(wet) >= 0)
            tally += sum(wet[:count]) * pixel_area
            counted += 1
            removed += count
    return {
        "surface_m": h,
        "active_area_m2": float(subset.sum() * pixel_area),
        "cells": int(cells.sum()),
        "cells_with_positive_bound": counted,
        "pixels_to_empty": removed,
        "minimum_local_refill_m3": float(tally),
        "direct_rain_needed_mm": float(tally * 1000 / (subset.sum() * pixel_area))
        if subset.any()
        else None,
        "catchment_rain_needed_mm": float(tally * 1000 / AREA),
    }


def optical(cache, raw):
    images = {}
    for d in (START, PARTIAL[0], MID):
        expected = read(PRIOR / "optics.json")["receipts"][d]
        proof, labels = data(d, cache, expected)
        assert proof == read(PRIOR / "spectral.json")["days"][d]
        images[d] = labels
    out = {}
    for support in ("matched_physical", "buffer_physical"):
        out[support] = {}
        for alg in ("qa", "ledaps", "zero"):
            a, b, c = [images[d][support][alg] for d in (START, PARTIAL[0], MID)]
            reversal = (a == 1) & (b == 0) & (c == 1)
            assert (
                reversal.sum()
                == read(PRIOR / "spectral.json")["sequences"][support][alg][
                    "temporary_dry"
                ]
            )
            tests = []
            for fold in raw["majority"][MID]["folds"]:
                h = fold["inputs"]["issue_m"]
                tests.append(
                    {str(off): refill(reversal, h + off) for off in (-0.3, 0.0, 0.3)}
                )
            out[support][alg] = tests
    return out


def stage(raw, model):
    from boundary import hours

    readings, distance = hours(EVENT)
    report = {}
    for first, last in PAIRS:
        start = datetime.fromisoformat(first)
        finish = datetime.fromisoformat(last)
        available = sorted((k, v) for k, v in readings.items() if start <= k < finish)
        stamps = np.array([(k - start) / (finish - start) for k, _ in available])
        y = np.array([v for _, v in available])
        parts = []
        for fold in raw["majority"][last]["folds"]:
            info = fold["inputs"]
            q = info["rates"]["volume"]["rate"]
            initial = info["earlier_m3"]
            trajectory = initial + stamps * (info["issue_m3"] - initial)
            moving = np.interp(trajectory, model.coordinate["volume"], model.levels)
            trials = {}
            for change in (-0.3, 0.0, 0.3):
                bounds = {}
                for case, ground in (
                    ("start", info["earlier_m"]),
                    ("linear_volume", moving),
                    ("finish", info["issue_m"]),
                ):
                    speeds = np.sqrt(2 * 9.81 * np.maximum(ground + change - y, 0.0))
                    mean = float(np.mean(speeds)) if len(y) else None
                    bounds[case] = {
                        "positive_hours": int(sum(speeds > 0)),
                        "mean_ideal_m_s": mean,
                        "conditional_area_m2": q / mean if mean else None,
                    }
                trials[str(change)] = bounds
            parts.append(trials)
        report[last] = {
            "hours": (finish - start).days * 24,
            "valid": len(y),
            "minimum_m": float(y.min()) if len(y) else None,
            "maximum_m": float(y.max()) if len(y) else None,
            "folds": parts,
        }
    return {"distance_m": distance, "observed": report}


def evaluate(inventory, folder, cache):
    raw = receipts()
    info, measurements = retrieve(inventory, folder)
    facts, images, _times = inputs()
    assert facts == read(PRIOR / "fields.json")
    model, beds, curve = geometry()
    result = {
        k: climate(raw, model, beds, curve, images, obs)
        for k, obs in measurements.items()
    }
    for site, d in result.items():
        print(site, d["0"]["interval_mm_by_start"], d["0"]["renewal_mm"])
        for k, r in d["0"]["changes"].items():
            case = r["majority"]["whole"]
            print(
                k,
                [c["error"] for c in case["combined"].values()],
                [
                    (round(f["net_change_m3_s"], 3), round(f["gross_change_m3_s"], 3))
                    for f in case["folds"]
                ],
            )
    qa = optical(cache, raw)
    proxy = stage(raw, model)
    for k, v in qa["matched_physical"].items():
        print(k, [r["0.0"] for r in v])
    for day, v in proxy["observed"].items():
        print(day, v["valid"], [r["0.0"]["linear_volume"] for r in v["folds"]])
    save(HERE / "rain.json", info)
    save(HERE / "budgets.json", result)
    save(HERE / "refill.json", qa)
    save(HERE / "stage.json", proxy)
    save(
        HERE / "checks.json",
        {
            "area_m2": AREA,
            "prior": {
                k: digest(PRIOR / k)
                for k in ("checks.json", "verified.json", "spectral.json")
            },
            "sha256": {
                k: digest(HERE / k)
                for k in (
                    "plan.md",
                    "precip.py",
                    "forcing.py",
                    "rain.json",
                    "budgets.json",
                    "refill.json",
                    "stage.json",
                )
            },
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    evaluate(*map(Path, sys.argv[2:5]))
