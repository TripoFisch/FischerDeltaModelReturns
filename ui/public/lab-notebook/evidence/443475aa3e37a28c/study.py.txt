"""New Hope 1986. Equal-total-volume tests on separate blocks of ground.

Run from the repository root with the original private event cache as argv[1].
All files in the earlier study are read-only here. A single result is emitted.
"""

from pathlib import Path
import json
import sys
from functools import lru_cache

import numpy as np
import rasterio
from rasterio.features import rasterize

from saddles import Sump, passes, lowpoints, check, report_balance

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "new_hope_events_20261230"
sys.path.insert(0, str(SOURCE))

from imagery import IDS, BLOCK, REGION, digest, labels, scenes, root, cache
from recession import choices, tile, level, states, times, metadata
from storage import Curve, representation
from terrain import geo, index, inside, denominator, pixel_area, z, water_path

BEGIN = "1986-03-21"
MIDDLE = "1986-04-06"
END = "1986-04-22"
TAIL = ["1986-05-08", "1986-05-24"]
MODES = ["single", "four", "waterways"]


def receipts():
    previous = json.loads((SOURCE / "verification.json").read_bytes())
    for group in ("results", "scripts"):
        for path, expected in previous[group].items():
            assert digest(SOURCE / path) == expected, path
    assert digest(cache) == metadata["catalog_sha256"]
    assert metadata["terrain_sha256"] == digest(REGION / "ground/new_hope.json")
    survey = json.loads((SOURCE / "terrain.json").read_bytes())
    assert survey["water_sha256"] == digest(water_path)
    assert survey["survey_sha256"] == digest(root / "terrain.tif")
    data = dict(
        prior=digest(SOURCE / "verification.json"),
        terrain=survey["survey_sha256"],
        polygons_and_lines=survey["water_sha256"],
        matched_images={},
    )
    for key in [BEGIN, MIDDLE, END] + TAIL:
        record = next(
            item for item in metadata["scenes"] if item["acquisition"][:10] == key
        )
        candidate = next(item for item in scenes if item["id"] == record["item"])
        matched, actual = labels(candidate)
        assert matched == record and record["sufficient"]
        np.testing.assert_array_equal(actual, states[key])
        data["matched_images"][key] = record["sha256"]
    return data


def mapped_lines():
    # Burn only existing segments crossing the terrain tile. Their cells are
    # an optimistic bound on access to drainage at their surveyed elevation.
    strokes = []
    with rasterio.open(root / "terrain.tif") as src:
        a, b, c, d = src.bounds
        for segment in geo["waterway_lines"]:
            if len(segment) < 2:
                continue
            x, y = np.array(segment).T
            if x.min() <= c and x.max() >= a and y.min() <= d and y.max() >= b:
                strokes.append({"type": "LineString", "coordinates": segment})
        if not strokes:
            return np.zeros_like(inside)
        return (
            rasterize(
                strokes,
                out_shape=inside.shape,
                transform=src.transform,
                all_touched=True,
            ).astype(bool)
            & inside
        )


def mark(pixels):
    assert len(pixels) == inside.sum()
    count = np.bincount(
        index[inside], weights=pixels.astype(float), minlength=len(BLOCK.bed)
    )[IDS]
    return 2 * count > denominator


def test(markers, y, mask, reference):
    keep = mask & (y >= 0)
    truth = y[keep] == 1
    model = markers[keep]
    base = reference[keep]
    assert np.all(y[keep] >= 0)
    return dict(
        cells=int(keep.sum()),
        water=int(truth.sum()),
        predicted=int(model.sum()),
        false_water=int((model & ~truth).sum()),
        missed=int((~model & truth).sum()),
        error=int((model != truth).sum()),
        corrected=int(((base != truth) & (model == truth)).sum()),
        harmed=int(((base == truth) & (model != truth)).sum()),
    )


def pool(scores):
    if any(x is None for x in scores):
        return None
    totals = {name: sum(r[name] for r in scores) for name in scores[0]}
    assert totals["missed"] + totals["false_water"] == totals["error"]
    union = totals["water"] + totals["false_water"]
    totals["iou"] = (totals["water"] - totals["missed"]) / union if union else None
    return totals


def equal_volume(model, request, state, hold, base):
    result = model.at_volume(request)
    if result is None:
        return dict(infeasible_m3=model.fixed - request, scores=None)
    wet, head, residual = result
    return dict(
        head_m=head, residual_m3=residual, scores=test(mark(wet), state, hold, base)
    )


def compare(field, phase, diagonal, lines, thresh, control, archived, spill):
    train = tile == phase
    hold = ~train
    start, end = [
        level(thresh[train], states[key][field][train]) for key in (BEGIN, END)
    ]
    assert start > end
    va, vb = map(float, (control.volume(start), control.volume(end)))
    fraction = (times[MIDDLE] - times[BEGIN]).total_seconds() / (
        times[END] - times[BEGIN]
    ).total_seconds()
    request = {MIDDLE: va + fraction * (vb - va), END: vb}
    report_balance(archived["target_m3"], request[MIDDLE])
    roots, counts = lowpoints(z, inside, end, diagonal)
    out = dict(
        train=phase,
        start_m=start,
        end_m=end,
        start_m3=va,
        end_m3=vb,
        requested_m3=request,
        pools=len(counts),
        areas_top_four_m2=(counts[:4] * pixel_area).tolist(),
        control={},
        scenarios={},
    )
    base = {}
    for date, v in request.items():
        h = float(control.elevation(v))
        base[date] = mark(z[inside] < h)
        np.testing.assert_array_equal(base[date], thresh < h)
        out["control"][date] = test(base[date], states[date][field], hold, base[date])
    assert (
        out["control"][MIDDLE]["error"] == archived["scores"]["linear_volume"]["error"]
    )
    for mode in MODES:
        selected = tuple(roots[:4] if mode == "four" else roots[:1])
        extra = mode == "waterways"
        crest = spill(diagonal, selected, extra)
        model = Sump(z[inside], crest, start, pixel_area, Curve)
        # All alternatives start from exactly the same March water mask.
        np.testing.assert_array_equal(model.at_volume(va)[0], z[inside] < start)
        row = dict(
            drain_minima=list(selected),
            line_support=extra and bool(lines.any()),
            fixed_m3=model.fixed,
            fixed_fraction=model.fixed / va,
            unreachable_pixels=int(np.isinf(crest).sum()),
            same_volume={},
            minimum_wet_footprint={},
        )
        for date, v in request.items():
            row["same_volume"][date] = equal_volume(
                model, v, states[date][field], hold, base[date]
            )
        floor_mark = mark(model.floor > model.z)
        for date in TAIL:
            row["minimum_wet_footprint"][date] = test(
                floor_mark, states[date][field], hold, np.zeros_like(train)
            )
        out["scenarios"][mode] = row
    for mode in ("four", "waterways"):
        assert (
            out["scenarios"][mode]["fixed_m3"]
            <= out["scenarios"]["single"]["fixed_m3"] + 1e-6
        )
    return out


def aggregate(folds):
    merged = {}
    for date in (MIDDLE, END):
        baseline = [r["control"][date] for r in folds]
        checks = dict(common=pool(baseline))
        for mode in MODES:
            aligned = [
                r["scenarios"][mode]["same_volume"][date]["scores"] for r in folds
            ]
            checks[mode] = pool(aligned)
            if checks[mode] is None:
                continue
            assert checks[mode]["cells"] == checks["common"]["cells"]
            assert (
                checks[mode]["error"] - checks["common"]["error"]
                == checks[mode]["harmed"] - checks[mode]["corrected"]
            )
            checks[mode]["both_improved"] = all(
                a["error"] < b["error"] for a, b in zip(aligned, baseline)
            )
        merged[date] = checks
    for date in TAIL:
        merged[date] = {
            mode: pool(
                [f["scenarios"][mode]["minimum_wet_footprint"][date] for f in folds]
            )
            for mode in MODES
        }
    return merged


def gates(items, lines):
    summary = {}
    for mode in MODES:
        ok = mode != "waterways" or lines.any()
        failures = []
        for name, suite in items.items():
            for date in (MIDDLE, END):
                day = suite["scores"][date]
                value = day[mode]
                if value is None:
                    failures.append([name, date, "infeasible"])
                elif name.startswith("majority") and date == MIDDLE:
                    if not value["both_improved"]:
                        failures.append(
                            [name, date, "missing gain in one or both halves"]
                        )
                elif value["error"] > day["common"]["error"]:
                    failures.append([name, date, "more errors"])
        summary[mode] = dict(promising=bool(ok and not failures), failures=failures)
    return summary


def main():
    inputs = receipts()
    tests = check(Curve)
    lines = mapped_lines()
    archived = json.loads((SOURCE / "storage.json").read_bytes())
    thresh, control = representation(True)

    @lru_cache(maxsize=16)
    def spill(diagonal, roots, extra):
        outlets = lines.copy() if extra else np.zeros_like(inside)
        outlets.ravel()[list(roots)] = True
        return passes(z, inside, outlets, diagonal)[inside]

    suites = {}
    for field, name in enumerate(choices):
        earlier = archived[name + "_fine"][MIDDLE]
        for diagonal in (False, True):
            tag = name + ("_diagonal" if diagonal else "_faces")
            folds = [
                compare(
                    field,
                    phase,
                    diagonal,
                    lines,
                    thresh,
                    control,
                    earlier["folds"][phase],
                    spill,
                )
                for phase in (0, 1)
            ]
            scores = aggregate(folds)
            assert (
                scores[MIDDLE]["common"]["error"]
                == earlier["scores"]["linear_volume"]["error"]
            )
            suites[tag] = dict(folds=folds, scores=scores)
            print(
                tag,
                "floors",
                [
                    [round(row["fixed_m3"]) for row in f["scenarios"].values()]
                    for f in folds
                ],
                flush=True,
            )
            for date, rows in scores.items():
                print(
                    date,
                    {
                        k: None
                        if v is None
                        else [v["error"], v["false_water"], v["missed"]]
                        for k, v in rows.items()
                    },
                    flush=True,
                )
    report = dict(
        inputs=inputs,
        threshold_tests=tests,
        pixel_area_m2=pixel_area,
        mapped_line_pixels=int(lines.sum()),
        max_residual_m3=max(
            d["residual_m3"]
            for s in suites.values()
            for f in s["folds"]
            for m in f["scenarios"].values()
            for d in m["same_volume"].values()
            if d["scores"] is not None
        ),
        suites=suites,
        checks=gates(suites, lines),
    )
    raw = (json.dumps(report, indent=2, allow_nan=False) + "\n").encode()
    dest = HERE / "results.json"
    if dest.is_file():
        assert dest.read_bytes() == raw
    else:
        with dest.open("xb") as out:
            out.write(raw)
    print(
        "mapped",
        int(lines.sum()),
        "tests",
        tests,
        "residual",
        report["max_residual_m3"],
    )
    print("sha256", digest(dest))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit(
            "Provide only the event cache and use ordinary Python assertions"
        )
    main()
