"""Apply the unchanged common temperature and event tests to new energy ledgers."""

import json
import math
import sys
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "heat216_optics_20261230"
sys.path.insert(0, str(OLD))

import audit_optics


def read(path):
    return json.loads(path.read_bytes())


def check_pools(effect, source):
    assert source["digest"] == effect["table"]
    assert effect["skipped"] == 0
    assert -2.0 <= effect["low_C"] <= effect["high_C"] <= 45.0
    assert 1 <= effect["peak_substeps"] <= 1000
    pool = effect["energy_J"]
    assert pool.keys() == source["curves"].keys()
    balance = 0.0
    throughput = 0.0
    for gain, loss, change in pool.values():
        assert gain >= 0.0 >= loss
        scale = max(1.0, gain - loss)
        assert abs(gain + loss - change) <= 1.0e-7 * scale
        balance += change
        throughput += gain - loss
    assert abs(balance - effect["net_J"]) < 1.0e-7 * throughput
    assert math.isclose(throughput, effect["gross_J"])


def accounting(study, mode, effect):
    assert 0 <= effect["closure"] < 1.0e-7
    if study == "pondflux":
        check_pools(effect, read(ROOT / "ponds.json"))
    elif study.startswith("donor"):
        assert effect["start_lag_s"] == 300
        geom = read(ROOT / "pondchannels.json")["details"]
        original = effect["original"]
        available = effect["registered"]
        assert available.keys() == {
            s for s, x in geom.items() if x["eligible"] and x["channel"] not in original
        }
        count = 0
        for s, x in available.items():
            assert x["channel"] == geom[s]["channel"] and x["channel"] not in original
            assert 0 <= x["hours"] <= 25 and x["hours"] <= x["n"] <= 100
            use = x["n"] >= 48 if study == "donorheat" else x["hours"] >= 20
            available_now = use and x["span"] >= 16 * 3600 and 0 <= x["lag"] <= 4 * 3600
            assert ("delta" in x) == available_now
            if available_now:
                count += 1
                assert 0 <= x["consistency"] <= 1 and x["cells"] > 0
                q = 1 if mode in ("uniformreach", "fullhour") else x["consistency"]
                assert math.isclose(x["delta"], q * x["mean"])
        assert abs(effect["source_J"] - effect["inventory_J"]) <= 1e-7 * max(
            1.0, effect["gross_J"]
        )
        if count:
            assert effect["volume"] > 0 and effect["cells"] > 0
            assert -2 <= effect["bounds_C"][0] <= effect["bounds_C"][1] <= 45
        else:
            assert (
                effect["cells"] == effect["gross_J"] == 0 and effect["bounds_C"] is None
            )
    elif study == "pondlayers":
        check_pools(effect, read(ROOT / "ponds.json"))
        layer = effect["layers"]
        assert 0 <= layer["convective"] <= layer["stratifiable"] <= 10 * effect["steps"]
        for x, y in (layer["upper_C"], layer["lower_C"]):
            assert -2 <= x <= y <= 45
        assert 0 <= layer["decay"] <= 1
    elif study == "pondmemory":
        assert effect["table"] == read(ROOT / "ponds.json")["digest"]
        assert effect["earlier_steps"] > 0
        if effect["fallback"] is not None:
            assert mode == "noexport" and effect["adjustment_J"] == 0
        else:
            earlier = effect["earlier_J"]
            assert abs(
                effect["adjustment_J"] + earlier["export"] - earlier["net"]
            ) <= 1e-7 * max(1.0, earlier["gross"] + abs(earlier["export"]))
        if mode != "launchheat":
            check_pools(effect["future"], read(ROOT / "ponds.json"))
    else:
        raise ValueError(study)


def inspect(folder, study):
    # Reuse the original station, launch, event and support checks unmodified.
    # Only the physical accounting callback changes for these new test types.
    with patch.object(audit_optics, "accounting", accounting):
        report = audit_optics.inspect(folder, study)
    levels = read(folder / (study + "-levels.json"))
    source = read(ROOT / "ponds.json")["issues"]
    for day, r in levels["issues"].items():
        meta = r["meta"]
        prior = source[day]
        assert meta["water"] == prior["water"] and meta["issue"] == prior["issue"]
        for entry in meta["ledgers"].values():
            effect = entry["source"]["effect"]
            assert effect["steps"] == prior["steps"]
            if study.startswith("donor"):
                if effect["cells"] == 0:
                    assert entry["hash"] == meta["restored"]["array"]
            else:
                assert math.isclose(effect["mean_area_m2"], prior["open_m2"])
    if study in ("pondmemory", "pondlayers"):
        cold = read(ROOT / "pondflux-checks.json")["pondflux"]
        for key, value in report.items():
            c = value["criteria"]
            c["cold"] = (
                value["channel"] < cold["channel"]
                and value["station"] < cold["station"]
            )
            if study == "pondmemory":
                c["bounded"] = all(
                    r["meta"]["ledgers"][key]["source"]["effect"]["fallback"] is None
                    for r in levels["issues"].values()
                )
            value["passes"] = all(c.values())
    return report


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for path in sorted(ROOT.glob("*-levels.json")):
        study = path.name.removesuffix("-levels.json")
        checks = inspect(ROOT, study)
        assert checks == read(ROOT / (study + "-checks.json"))
        print(study, {k: v["passes"] for k, v in checks.items()})
