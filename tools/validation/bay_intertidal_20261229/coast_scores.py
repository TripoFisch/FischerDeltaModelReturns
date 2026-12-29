"""Recheck shared tide and instrument clocks on the fixed geometry trials."""

from pathlib import Path
from unittest.mock import patch

import numpy as np
import prism_levels as levels
import prism_meter as meter
import prism_modes
import prism_sums
from shelf_scores import comparison

from route import PAIR, PREVIOUS, WORK, YEAR, frozen, old, read, save, sha
from shore_modes import CONFIG


def archive(epoch):
    assert epoch in YEAR
    inherited = read(old.PRISM / f"budget-{epoch}.json")["variants"]
    lock = frozen("waves")
    result = {}
    for k in (*old.REFS, *PAIR.values(), *CONFIG):
        if k in old.REFS:
            r = inherited[k]
            home = old.PRISM
        elif k in CONFIG:
            r = read(f"trial-{epoch}-{k}.json")
            home = Path()
            assert r["admissible"] and r["lock"] == lock
        else:
            r = read(PREVIOUS / f"trial-{epoch}-{k}.json")
            home = PREVIOUS
            assert r["admissible"]
        p = home / r["file"]
        assert sha(p) == r["sha256"]
        data = dict(np.load(p, allow_pickle=False))
        assert data["supported"].all()
        result[k] = data
    return result


def references(tag, choice, local):
    keys = [PAIR[tag], tag, local]
    suffix = "" if tag == "parts" else "300"
    if choice in ("wet", "delay", "joint", "direct"):
        keys.append("drain" + suffix)
    if choice in ("delay", "joint", "direct"):
        keys.append("wet" + suffix)
    if choice == "joint":
        keys.extend(["delay" + suffix, "direct" + suffix])
    return keys


def stage(year):
    basic = levels.paired

    def compare(y, models, sites, shared=False):
        report = basic(y, models, sites, shared)
        for name, (tag, choice) in CONFIG.items():
            for base in [*references(tag, choice, "control"), "published"]:
                report["decisions"][name + "_vs_" + base] = comparison(
                    report["bands"], name, base
                )
        return report

    with patch.object(levels, "paired", compare):
        item = levels.phase(year)
    known = read(PREVIOUS / f"levels-{year}.json")
    assert item["dates"] == known["dates"] and item["inputs"] == known["inputs"]
    for band in levels.BINS:
        x, y = [r["principal"]["bands"][band]["metrics"] for r in (known, item)]
        assert x["stations"] == y["stations"] == levels.INTERIOR
        assert x["pairs"] == y["pairs"]
        for k in ("parts", "fine", "hold", "control", "published", *PAIR.values()):
            np.testing.assert_allclose(
                x["models"][k]["rmse"], y["models"][k]["rmse"], atol=1.0e-10, rtol=0.0
            )
    strict = [
        s
        for s in levels.INTERIOR
        if levels.registry()["parts"]["stations"][s]["close_and_wet"]
    ]
    trial = {}
    for name, (tag, choice) in CONFIG.items():
        grade = {}
        for ref in [*references(tag, choice, "control"), "published"]:
            panels = {}
            for p in ("principal", "finite", "delayed", "disjoint", "closest"):
                scored = item[p]["decisions"][name + "_vs_" + ref]
                needed = levels.INTERIOR if p != "closest" else strict
                panels[p] = bool(
                    scored.get("supported", False)
                    and scored["stations"] == needed
                    and (
                        scored["gain_test"]
                        if p == "principal"
                        else scored["average_error_change"]["whole"] <= 0.0
                    )
                )
            grade[ref] = {"passes": all(panels.values()), "panels": panels}
        trial[name] = grade
    item["formal"] = trial
    save(f"levels-{year}", item)
    return trial


def velocity(year):
    assert meter.STORE == WORK
    source = np.load(
        meter.OLDER / f"{meter.LABEL[year]}-inputs.npz", allow_pickle=False
    )
    response = archive("2022")
    all_sites = {}
    for name in meter.BINS:
        data = source[name]
        assert len(data) > 0
        instrument = name.split("_")[0]
        raw, _ = meter.feature_data(instrument, data[:, 0].astype(np.int64), response)
        report = meter.process(year, name, data, response, features=(raw, {}))
        tag = f"vector-{year}-{name}"
        before = read(PREVIOUS / (tag + ".json"))
        for label in ("1", "5"):
            assert report[label] == before[label]
        for key, panel in report["history"].items():
            tested = before["history"][key]
            assert panel["pairs"] == tested["pairs"]
            if "models" in panel:
                for k in ("parts", "fine", "hold", "mixed", *PAIR.values()):
                    np.testing.assert_allclose(
                        panel["models"][k]["rmse"],
                        tested["models"][k]["rmse"],
                        rtol=0.0,
                        atol=1.0e-10,
                    )
        fields = {}
        for proposal, (grid, choice) in CONFIG.items():
            fields[proposal] = {
                k: meter.summary(proposal, k, report)
                for k in references(grid, choice, "mixed")
            }
        report["formal"] = fields
        save(tag, report)
        all_sites[name] = fields
    return all_sites


def run():
    assert meter.STORE == prism_sums.STORE == WORK
    assert WORK.name == "intertidal" and not Path("grade.json").exists()
    assert not list(WORK.glob("observed-*.npz")) and not list(
        Path().glob("levels-*.json")
    )
    result = {"identity": frozen("score"), "water": {}, "currents": {}}
    registry = old.geometry()
    with (
        patch.object(prism_modes, "registry", return_value=registry),
        patch.object(levels, "registry", return_value=registry),
        patch.object(meter, "registry", return_value=registry),
        patch.object(levels, "transfers", archive),
    ):
        for year in (2023, 2024, 2021):
            result["water"][year] = stage(year)
        for year in (2023, 2024):
            result["currents"][year] = velocity(year)
        prism_sums.main()
    save("grade", result)


if __name__ == "__main__":
    run()
