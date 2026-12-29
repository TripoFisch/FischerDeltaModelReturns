"""Apply the same 14-day tide and meter benchmarks to frozen survey transfers."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import prism_levels as levels
import prism_meter as meter
import prism_modes
import prism_sums
from prism_mesh import VALID, checksum, dump

import shoal_modes as modes


def readset(epoch):
    prior = json.loads((modes.PRISM / f"budget-{epoch}.json").read_bytes())["variants"]
    methods = {}
    for name in modes.REFS:
        record = prior[name]
        f = modes.PRISM / record["file"]
        assert checksum(f) == record["sha256"]
        methods[name] = dict(np.load(f))
    for name in modes.JOBS:
        record = modes.read_report(f"trial-{epoch}-{name}")
        if not record["admissible"]:
            continue
        f = Path(record["file"])
        assert checksum(f) == record["sha256"]
        data = dict(np.load(f))
        assert data["supported"].all()
        assert list(data["stations"]) == list(VALID)
        methods[name] = data
    return methods


def levels_report(year):
    item = levels.phase(year)
    current = readset(levels.YEARS[year])
    same = json.loads((modes.PRISM / f"levels-{year}.json").read_bytes())
    assert same["dates"] == item["dates"]
    for panel in (
        "principal",
        "inland",
        "simultaneous",
        "delayed",
        "disjoint",
        "closest",
        "finite",
    ):
        orig = same[panel]["bands"]["whole"]["metrics"]
        test = item[panel]["bands"]["whole"]["metrics"]
        assert orig["stations"] == test["stations"]
        for key in orig["models"].keys() & test["models"].keys():
            np.testing.assert_allclose(
                orig["models"][key]["rmse"],
                test["models"][key]["rmse"],
                rtol=0,
                atol=1.0e-11,
            )
    outcome = {}
    for name in current:
        if name not in modes.JOBS:
            continue
        gates = {}
        for base in ("control", "parts"):
            ref = name + "_vs_" + base
            verdict = item["principal"]["decisions"][ref]
            tests = {}
            for panel in ("finite", "delayed", "disjoint"):
                q = item[panel]["decisions"][ref]
                tests[panel] = bool(
                    q.get("supported", False)
                    and q["stations"] == levels.INTERIOR
                    and q["average_error_change"]["whole"] < 0.0
                )
            gates[base] = {
                "core": verdict.get("gain_test", False),
                "robustness": tests,
                "admissible": bool(
                    verdict.get("gain_test", False)
                    and verdict["stations"] == levels.INTERIOR
                    and all(tests.values())
                ),
            }
        outcome[name] = gates
    item["formal"] = outcome
    dump(f"levels-{year}", item)
    return outcome


def meters(year, solutions):
    source = np.load(meter.OLDER / f"{meter.LABEL[year]}-inputs.npz")
    summary = {}
    for loc in meter.BINS:
        data = source[loc]
        if not len(data):
            summary[loc] = {"failure": "no source rows"}
            continue
        site = loc.split("_")[0]
        # Direct model velocities only. No newly fitted point transformations.
        raw, _columns = meter.feature_data(site, data[:, 0].astype(np.int64), solutions)
        row = meter.process(year, loc, data, solutions, features=(raw, {}))
        both = {}
        for k in raw:
            if k in modes.JOBS:
                both[k] = {
                    ref: meter.summary(k, ref, row) for ref in ("parts", "mixed")
                }
        row["formal"] = both
        dump(f"vector-{year}-{loc}", row)
        summary[loc] = both
        out = row["history"]["whole"]
        print(
            year,
            loc,
            out["starts"],
            out["pairs"],
            {
                key: round(100 * v["rmse"], 2)
                for key, v in out.get("models", {}).items()
            },
            flush=True,
        )
    return summary


def main():
    assert not Path("cross-tests.json").exists()
    assert modes.read_report("admissible") == modes.summaries()
    geom = modes.geometry()
    trials = {"levels": {}, "currents": {}}
    # Resolve donor geometry in its own directory and direct all run-specific
    # files to this study. Keep the original clocks and earlier comparisons.
    with (
        patch.object(prism_modes, "registry", return_value=geom),
        patch.object(levels, "registry", return_value=geom),
        patch.object(meter, "registry", return_value=geom),
        patch.object(levels, "transfers", readset),
    ):
        for year in (2023, 2024, 2021):
            trials["levels"][str(year)] = levels_report(year)
        solutions = readset("2022")
        for year in (2023, 2024):
            trials["currents"][str(year)] = meters(year, solutions)
        prism_sums.main()
    dump("cross-tests", trials)


if __name__ == "__main__":
    main()
