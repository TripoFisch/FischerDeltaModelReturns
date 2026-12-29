"""Score physical responses on established common Bay clocks."""

import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
import prism_levels as levels
import prism_meter as meter
import prism_modes
import prism_sums
import shoal_modes
from prism_mesh import checksum
from shelf_scores import comparison

from native_grid import save
from triangle_modes import PRIOR, SETTINGS, confirm


def cases(year):
    refs = json.loads((shoal_modes.PRISM / f"budget-{year}.json").read_bytes())[
        "variants"
    ]
    selected = {}
    for key in PRIOR:
        old = refs[key]
        path = shoal_modes.PRISM / old["file"]
        assert checksum(path) == old["sha256"]
        selected[key] = dict(np.load(path))
    frozen = confirm()
    for name in SETTINGS:
        row = json.loads(Path(f"trial-{year}-{name}.json").read_bytes())
        assert row["lock"] == frozen
        if row["admissible"]:
            path = Path(row["file"])
            assert checksum(path) == row["sha256"]
            selected[name] = dict(np.load(path))
    assert "native" in selected
    return selected


def acceptance(item, decision, strict):
    summary = {}
    for panel in ("principal", "finite", "disjoint", "delayed", "actual_support"):
        result = item[panel]["decisions"].get(decision, {"supported": False})
        if panel == "actual_support" and not strict:
            summary[panel] = "no common sites"
            continue
        enough = levels.INTERIOR if panel != "actual_support" else strict
        summary[panel] = bool(
            result.get("supported", False)
            and result["stations"] == enough
            and (
                result["gain_test"]
                if panel == "principal"
                else result["average_error_change"]["whole"] <= 0.0
            )
        )
    return {"panels": summary, "passes": all(x is True for x in summary.values())}


def water(year):
    original = levels.paired

    def extra(y, models, sites, shared=False):
        report = original(y, models, sites, shared)
        for name in SETTINGS.keys() & models.keys():
            for ref in ("native", "fine", "published"):
                if name != ref:
                    report["decisions"][name + "_vs_" + ref] = comparison(
                        report["bands"], name, ref
                    )
        return report

    selected = cases(levels.YEARS[year])
    with patch.object(levels, "paired", extra):
        item = levels.phase(year)
    # The pre-existing closest filter describes the rectangular survey.
    # Cross it with the new mapped-water and 150 m triangle requirement.
    sites = shoal_modes.geometry()["parts"]["stations"]
    strict = [
        s
        for i, s in enumerate(levels.INTERIOR, 1)
        if sites[s]["close_and_wet"] and selected["native"]["close"][i]
    ]
    if strict:
        t, obs, _, starts = levels.archive(year)
        idx = np.searchsorted(t, starts)
        y = obs[idx[:, None] + np.arange(1, 337)]
        pred, _ = levels.generate(year, t, obs, starts, levels.curves(year, t), 1)
        item["actual_support"] = levels.trimmed(extra(y, pred, strict), True)
    else:
        item["actual_support"] = {"decisions": {}}
    before = shoal_modes.PRISM / f"levels-{year}.json"
    old = json.loads(before.read_bytes())
    assert item["dates"] == old["dates"]
    for band in levels.BINS:
        left = old["principal"]["bands"][band]["metrics"]
        right = item["principal"]["bands"][band]["metrics"]
        assert left["stations"] == right["stations"]
        for name in PRIOR + ("control", "published", "hold"):
            np.testing.assert_allclose(
                left["models"][name]["rmse"],
                right["models"][name]["rmse"],
                rtol=0.0,
                atol=1.0e-10,
            )
    formal = {}
    for name in SETTINGS.keys() & selected.keys():
        formal[name] = {
            k: acceptance(item, name + "_vs_" + k, strict)
            for k in ("control", "parts", "fine", "native")
            if name != k
        }
    item["formal"] = formal
    item["native_strict_stations"] = strict
    save(f"levels-{year}", item)
    return formal


def currents(year):
    source = np.load(meter.OLDER / f"{meter.LABEL[year]}-inputs.npz")
    solutions = cases("2022")
    findings = {}
    for key in meter.BINS:
        entries = source[key]
        if not len(entries):
            findings[key] = {"failure": "absent bin"}
            continue
        raw, _ = meter.feature_data(
            key.split("_")[0], entries[:, 0].astype(np.int64), solutions
        )
        report = meter.process(year, key, entries, solutions, features=(raw, {}))
        record = {
            name: {
                ref: meter.summary(name, ref, report)
                for ref in ("parts", "mixed", "native", "fine")
                if ref != name
            }
            for name in sorted(SETTINGS.keys() & raw.keys())
        }
        report["formal"] = record
        save(f"vector-{year}-{key}", report)
        findings[key] = record
    return findings


def main():
    registry = shoal_modes.geometry()
    summary = {"lock": confirm(), "water": {}, "currents": {}}
    with (
        patch.object(prism_modes, "registry", return_value=registry),
        patch.object(levels, "registry", return_value=registry),
        patch.object(meter, "registry", return_value=registry),
        patch.object(levels, "transfers", cases),
    ):
        for y in (2023, 2024, 2021):
            summary["water"][y] = water(y)
        for y in (2023, 2024):
            summary["currents"][y] = currents(y)
        prism_sums.main()
    save("formal", summary)


if __name__ == "__main__":
    main()
