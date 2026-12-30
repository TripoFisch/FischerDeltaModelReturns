"""Check the released evidence with just the Python standard library."""

import hashlib
import json
import math
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
DEVELOPMENT = ("08-19", "09-03", "10-03", "10-18", "11-02", "11-19")
ADDITIONAL = ("09-18",)
FOLDS = (("MAL", "HOL"), ("RVB", "OH4"), ("BDL", "TRN"))
SITES = set().union(*FOLDS)
MODES = ("base", "T", "U", "V", "D", "E")
REFERENCES = (
    "delta_bed_heat_20261230/september.json",
    "delta_tidal_initial_20261230/scores.json",
    "delta_thermal_memory_20261230/network-report.json",
)


def verify_issue(key, regime, case, meta):
    assert set(case["stations"]).isdisjoint(case["missing"])
    assert set(case["stations"]) | set(case["missing"]) == SITES
    assert meta["end"] - meta["issue"] == (332 if key == "11-19" else 336) * 3600
    eligible = set()
    for site, d in meta["donors"].items():
        if "difference" in d:
            assert d["n"] >= 48 and d["first"] >= meta["issue"] - 25 * 3600
            assert meta["issue"] - 4 * 3600 <= d["last"] <= meta["issue"]
            assert d["last"] - d["first"] >= 16 * 3600
            eligible.add(site)
    expected = FOLDS if regime == "paired" else (SITES,)
    assert len(meta["groups"]) == len(expected)
    for i, targets in enumerate(expected):
        fold = meta["groups"][str(i)]
        assert set(fold["targets"]) == set(targets)
        assert set(fold["sources"]) == (eligible - set(targets) if regime == "paired" else eligible)
        for values in fold["modes"].values():
            if "skipped" not in values:
                assert values["peak"] <= 3 and values["restart_relative"] < 1e-7
    for b in meta["budgets"].values():
        assert b["relative_error"] < 1e-7
    for row in case["stations"].values():
        assert ("hold" in row["all"]) == (row["prior"] is not None)
        if row["prior"] is not None:
            assert meta["issue"] - 25 * 3600 <= row["prior"] <= meta["issue"]
        n = row["all"]["base"]["n"]
        assert n >= 48 and all(v["n"] == n for v in row["all"].values())
        assert sum(row[k]["base"]["n"] for k in ("day1", "days2_7", "days8_14") if k in row) == n


def verify_summary(name, regime, dataset, days):
    data = dataset[name]
    records = [list(dataset["cases"][d]["stations"].values()) for d in days]
    for common, which in ((False, "by_lead"), (True, "common")):
        modes = (*MODES, "hold") if common else MODES
        for band in ("all", "day1", "days2_7", "days8_14"):
            groups = [
                [d[band] for d in group if band in d and (not common or "hold" in d[band])]
                for group in records
            ]
            for mode in modes:
                avg = mean(mean(r[mode]["rmse"] for r in group) for group in groups)
                assert math.isclose(avg, data[which][band][mode], rel_tol=1e-12)
            if band == "all":
                count = sum(r["base"]["n"] for group in groups for r in group)
                assert count == data["common_n" if common else "n"]
                print(regime, name, which, count, {m: round(data[which][band][m], 5) for m in modes})
    for station in SITES:
        available = [
            dataset["cases"][day]["stations"][station]["all"]
            for day in days
            if station in dataset["cases"][day]["stations"]
        ]
        if not available:
            assert not data["stations"][station]
        else:
            for mode in MODES:
                assert math.isclose(
                    data["stations"][station][mode], mean(r[mode]["rmse"] for r in available), rel_tol=1e-12
                )


def main():
    scores = json.loads((HERE / "results.json").read_bytes())
    audit = json.loads((HERE / "audit.json").read_bytes())
    for ref in REFERENCES:
        source = HERE.parent / ref
        assert hashlib.sha256(source.read_bytes()).hexdigest() == scores["hashes"][source.name]
    for regime in ("eligible", "paired"):
        dataset = scores[regime]
        assert set(dataset["cases"]) == set(DEVELOPMENT + ADDITIONAL)
        for key, case in dataset["cases"].items():
            verify_issue(key, regime, case, audit[regime][key])
            other = scores["eligible"]["cases"][key]
            for site, row in case["stations"].items():
                assert other["stations"][site]["all"]["base"] == row["all"]["base"]
        verify_summary("development", regime, dataset, DEVELOPMENT)
        verify_summary("september", regime, dataset, ADDITIONAL)
    for mode, checks in scores["checks"].items():
        assert checks["primary"] == (mode == "T")
        assert checks["meets_all"] == all(checks["parts"].values())


if __name__ == "__main__":
    main()
