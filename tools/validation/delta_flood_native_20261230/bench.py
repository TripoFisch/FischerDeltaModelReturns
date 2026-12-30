"""Field-data comparison for the native source, built with no changes to the solver."""

from pathlib import Path
import json
import subprocess
from unittest.mock import patch
import measure

import numpy as np

from measure import LOC, TIMES, RADII, records, digest, SOURCE
from flume import bed
from score import SETUPS, KEEP, metrics

HERE = Path(__file__).resolve().parent
FIELD = HERE.parent / "delta_flood_field_20261230"
NAMES = (
    "steps",
    "water_lost_m3",
    "dye_lost_m3",
    "water_balance_m3",
    "dye_balance_m3",
    "max_cell_balance_m3",
    "minimum_m",
    "max_tracer_overshoot",
    "outlet_difference_m3",
    "cross_strip_m",
    "lake_error",
)
CASES = {**SETUPS, "north": SETUPS["base"], "wide": SETUPS["base"]}


def simulate(binary, scheme, test, radius):
    dx, scale, lag = CASES[test]
    args = [
        str(binary),
        scheme,
        str(dx),
        str(radius),
        "3" if test == "wide" else "1",
        "north" if test == "north" else "east",
        str(scale),
        str(lag),
    ]
    p = subprocess.run(args, capture_output=True, text=True, timeout=50)
    if p.returncode:
        raise ArithmeticError(
            p.stderr.splitlines()[2][:160] if p.stderr else "process failed"
        )
    data = p.stdout.strip().splitlines()
    assert len(data) == len(TIMES) + 1
    array = np.array([np.fromstring(r, sep=" ") for r in data[:-1]])
    info = dict(zip(NAMES, map(float, data[-1].split()), strict=True))
    np.testing.assert_array_equal(array[:, 0], TIMES)
    x = (np.arange(round(6.0 / dx)) + 0.5) * dx
    assert np.isfinite(array).all() and len(x) + 1 == array.shape[1]
    predicted = np.array(
        [
            np.maximum(0.0, np.interp(LOC, x, row) - bed(LOC, radius))
            for row in array[:, 1:]
        ]
    )
    return predicted, info


def compare(m, baseline):
    fields = {
        "mae_mm": 1.0,
        "peak_mae_mm": 1.0,
        "wet_errors": 1,
        "arrival_sample_mae_s": 0.05,
    }
    delta = {
        k: m[k] - baseline[k]
        for k in fields
        if m[k] is not None and baseline[k] is not None
    }
    return dict(
        delta=delta,
        material=any(abs(delta[k]) > fields[k] for k in delta)
        or len(delta) != len(fields),
        extra_wet_error=m["wet_errors"] > baseline["wet_errors"],
    )


def run(binary, cache, source, reference):
    assert "pub const G: f64 = 9.81;" in (SOURCE.parent / "lib.rs").read_text()
    # The historical reduction pins the exact original solver as well as
    # the lab inputs. Verify that reference independently of the candidate.
    with patch.object(measure, "SOURCE", reference):
        raw = records(cache)
    table = json.loads((FIELD / "scores.json").read_bytes())
    controls = json.loads((FIELD / "stations.json").read_bytes())
    data = {}
    saved = {}
    for test in CASES:
        data[test] = {}
        for radius in RADII:
            tag = str(round(radius * 1000))
            y = np.maximum(0.0, raw[radius] - bed(LOC, radius))
            old = table.get(test, table["base"])[tag]
            results = data[test][tag] = {}
            for mode in ("explicit", "implicit"):
                try:
                    a, info = simulate(binary, mode, test, radius)
                except (ArithmeticError, subprocess.TimeoutExpired) as e:
                    results[mode] = dict(
                        failed=str(e) if isinstance(e, ArithmeticError) else "timeout"
                    )
                    continue
                m = metrics(y, a)
                entry = results[mode] = dict(measured=m, ledger=info)
                if "moving" in old[mode]:
                    entry["reduction"] = compare(m, old[mode]["moving"])
                if test == "base":
                    saved[tag, mode] = a
                    entry["stations"] = [
                        dict(
                            cm=round(x * 100),
                            kept=bool(KEEP[i]),
                            level_mae_mm=float(1000 * abs(a[:, i] - y[:, i]).mean()),
                            reduced_mae_mm=controls[tag][mode][i]["mae_mm"],
                            peak_error_mm=float(1000 * (a[:, i].max() - y[:, i].max())),
                        )
                        for i, x in enumerate(LOC)
                    ]
                elif test in ("north", "wide") and (tag, mode) in saved:
                    entry["max_vs_row_mm"] = float(
                        1000 * abs(a - saved[tag, mode]).max()
                    )
            results["hll_prior"] = old["hll"]["moving"]
    return dict(
        source=digest(source),
        input=digest(cache / "water.docx"),
        raw_points=3 * len(TIMES) * len(LOC),
        primary_points=int(3 * len(TIMES) * KEEP.sum()),
        results=data,
    )
