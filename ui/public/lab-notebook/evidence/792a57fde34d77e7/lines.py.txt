"""Mapped line sensitivity. No network access, excavation or inferred pumping."""

from collections import defaultdict
from pathlib import Path
from statistics import median
import json
import sys

import numpy as np
import rasterio
from rasterio.features import rasterize

from source import obtain, TYPES
from study import (
    HERE,
    root,
    inside,
    z,
    index,
    pixel_area,
    choices,
    states,
    tile,
    Curve,
    passes,
    Sump,
    representation,
    test,
    mark,
    pool,
    equal_volume,
    MIDDLE,
    END,
    TAIL,
    digest,
    receipts,
)

SHIFT = {
    "mapped": (0, 0),
    "north": (-18, 0),
    "south": (18, 0),
    "west": (0, -23),
    "east": (0, 23),
}


def shifted(values, dr, dc):
    # No wrap at the survey edge. Clip to active ground after translating.
    rows, cols = values.shape
    result = np.zeros_like(values)
    rr = slice(max(dr, 0), rows + min(dr, 0))
    cc = slice(max(dc, 0), cols + min(dc, 0))
    result[rr, cc] = values[
        max(-dr, 0) : rows - max(dr, 0), max(-dc, 0) : cols - max(dc, 0)
    ]
    return result & inside


def masks(features):
    layer = defaultdict(list)
    for row in features:
        properties = {k.lower(): v for k, v in row["properties"].items()}
        layer[int(properties["ftype"])].append(row["geometry"])
    output = {}
    count = {}
    with rasterio.open(root / "terrain.tif") as src:
        for key in TYPES:
            lines = layer[key]
            land = (
                rasterize(
                    lines,
                    out_shape=src.shape,
                    transform=src.transform,
                    all_touched=True,
                ).astype(bool)
                if lines
                else np.zeros_like(inside)
            )
            output[key] = land
            count[key] = dict(
                features=len(lines),
                active_pixels=int((inside & land).sum()),
                active_blocks=int(len(np.unique(index[inside & land]))),
            )
    return {
        "ditches": output[336],
        "broad": np.logical_or.reduce(list(output.values())),
    }, count


def evaluate(field, diagonal, inputs, contact, thresh, common, saddles):
    base = {}
    folds = []
    for previous in inputs["folds"]:
        phase = previous["train"]
        lookup = previous["scenarios"]["single"]
        sites = contact.copy()
        sites.ravel()[lookup["drain_minima"]] = True
        key = (diagonal, tuple(lookup["drain_minima"]))
        if key not in saddles:
            saddles[key] = passes(z, inside, sites, diagonal)[inside]
        crest = saddles[key]
        q = Sump(z[inside], crest, previous["start_m"], pixel_area, Curve)
        assert q.fixed <= lookup["fixed_m3"] + 1e-6
        hold = tile != phase
        row = dict(
            floor_m3=q.fixed,
            relieved_m3=lookup["fixed_m3"] - q.fixed,
            train=phase,
            targets={},
            tail={},
        )
        for day, budget in previous["requested_m3"].items():
            control = thresh < common.elevation(budget)
            ref = test(control, states[day][field], hold, control)
            assert ref == previous["control"][day]
            outcome = equal_volume(q, budget, states[day][field], hold, control)
            row["targets"][day] = outcome
            if outcome["scores"] is not None:
                outcome["scores"]["compared_with_basin"] = (
                    outcome["scores"]["error"] - ref["error"]
                )
        for day in TAIL:
            row["tail"][day] = test(
                mark(q.floor > q.z), states[day][field], hold, np.zeros_like(hold)
            )
        folds.append(row)
    for day in (MIDDLE, END):
        base[day] = pool([f["targets"][day]["scores"] for f in folds])
    for day in TAIL:
        base[day] = pool([f["tail"][day] for f in folds])
    return dict(folds=folds, summary=base)


def compare(name, results):
    main = results.get("mapped")
    if not main:
        return dict(supported=False, promising=False)
    failures = []
    for key, case in main["tests"].items():
        for fold in case["folds"]:
            if fold["relieved_m3"] <= 0:
                failures.append([key, fold["train"], "no storage relief"])
            for day in (MIDDLE, END):
                trial = fold["targets"][day]["scores"]
                if not trial:
                    failures.append([key, fold["train"], day, "infeasible"])
                elif (
                    key.startswith("majority")
                    and day == MIDDLE
                    and trial["compared_with_basin"] >= 0
                ):
                    failures.append([key, fold["train"], day, "missing gain"])
        for day in (MIDDLE, END):
            pair = case["summary"][day]
            if pair and pair["compared_with_basin"] > 0:
                failures.append([key, day, "pooled loss"])

    def error(k):
        if not results.get(k):
            return None
        score = results[k]["tests"]["majority_faces"]["summary"][MIDDLE]
        return None if score is None else score["error"]

    shifted_errors = [error(k) for k in SHIFT if k != "mapped"]
    med = median(shifted_errors) if None not in shifted_errors else None
    actual = error("mapped")
    if med is None or actual is None or actual >= med:
        failures.append(["placement", "no demonstrated gain over shifted lines"])
    return dict(
        supported=True,
        mode=name,
        primary_errors=actual,
        offset_errors=shifted_errors,
        median_offset_error=med,
        promising=not failures,
        failures=failures,
    )


def main(folder):
    inputs = receipts()
    raw, source = obtain(folder)
    assert json.loads(json.dumps(source)) == json.loads(
        (HERE / "lines-source.json").read_bytes()
    )
    mask, counts = masks(raw)
    baseline = json.loads((HERE / "results.json").read_bytes())
    assert inputs == baseline["inputs"]
    primary = baseline["suites"]
    thresh, common = representation(True)
    tests = {}
    checks = {}
    for name, geometry in mask.items():
        group = {}
        for label, (dr, dc) in SHIFT.items():
            contact = shifted(geometry, dr, dc)
            if not contact.any():
                group[label] = None
                continue
            runs = {}
            saddles = {}
            for field, marking in enumerate(choices):
                for diagonal in (False, True):
                    tag = marking + ("_diagonal" if diagonal else "_faces")
                    runs[tag] = evaluate(
                        field, diagonal, primary[tag], contact, thresh, common, saddles
                    )
            group[label] = dict(
                contact_pixels=int(contact.sum()), offset_rc=[dr, dc], tests=runs
            )
            report = runs["majority_faces"]
            print(
                name,
                label,
                int(contact.sum()),
                "minimum",
                [round(f["floor_m3"]) for f in report["folds"]],
                "errors",
                {k: v and v["error"] for k, v in report["summary"].items()},
                flush=True,
            )
        tests[name] = group
        checks[name] = compare(name, group)
    body = dict(
        inputs=inputs,
        prior=digest(HERE / "results.json"),
        sources=digest(HERE / "lines-source.json"),
        intersections=counts,
        scenarios=tests,
        gates=checks,
    )
    payload = (json.dumps(body, indent=2, allow_nan=False) + "\n").encode()
    file = HERE / "lines-results.json"
    if file.is_file():
        assert file.read_bytes() == payload
    else:
        with file.open("xb") as stream:
            stream.write(payload)
    print(counts, digest(file))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 3:
        raise SystemExit(
            "Provide the event and ditch cache directories, with ordinary Python assertions"
        )
    main(Path(sys.argv[2]))
