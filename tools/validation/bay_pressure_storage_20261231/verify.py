"""Verify the scoped transfer results using standard Python and the prior receipt."""

import json
import math
import re
import sys
from pathlib import Path

METHODS = {"local", "fixed", "bank", "half", "full"}
SITES = {"san_pablo", "transfer", "bay_all", "basin_suisun"}
FIELDS = ["salinity", "temperature"]


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def near(a, b, rel=1e-10, atol=1e-5):
    require(math.isclose(a, b, rel_tol=rel, abs_tol=atol), f"{a} != {b}")


def budget(group):
    items = group["treatments"]
    require(set(items) == METHODS, "missing store")
    supply = group["incoming"]
    loss = group["outgoing"]
    require(min(supply, loss) >= 0, "negative unmatched water")
    for name, v in items.items():
        require(
            set(v) == {"supplied", "overflow", "remaining", "returned", "retained", "capacity"},
            "volume labels",
        )
        require(min(v.values()) >= -1e-9, "negative amount")
        near(v["returned"] + v["supplied"], supply)
        near(v["retained"] + v["overflow"], loss)
        near(v["remaining"] + v["returned"], v["retained"])
        require(v["remaining"] <= v["capacity"] + 1.0e-6, "cap exceeded")
        if name in ("local", "fixed"):
            require(v["capacity"] == v["retained"] == v["returned"] == 0, "unexpected store")
    near(items["half"]["capacity"] * 2, items["full"]["capacity"])
    for method in ("bank", "half"):
        for field in ("capacity", "returned", "retained"):
            require(items[method][field] <= items["full"][field] + 1e-6, "greater than full")


def controls(d):
    for region in SITES:
        prefix = d[region]
        inside = d[region + "_inside"]
        bank = d[region + "_bank"]
        for label in ("outgoing", "incoming"):
            near(inside[label] + bank[label], prefix[label])
        for k, v in prefix["treatments"].items():
            for field in v:
                near(v[field], inside["treatments"][k][field] + bank["treatments"][k][field])
        require(inside["treatments"]["bank"]["capacity"] == 0, "storage in interior")
        for k, x in bank["treatments"]["bank"].items():
            near(x, bank["treatments"]["full"][k])


def check_ledgers(values, steps):
    require(set(values) == METHODS, "missing hypothesis")
    for ledger in values.values():
        require(ledger["steps"] == steps, "changed clock")
        require(0 < ledger["max_fraction"] <= 0.6500000001, "unstable effective flow")
        require(0 <= ledger["water_relative"] < 1e-9, "store mismatch")
        require(re.fullmatch("[0-9a-f]{64}", ledger["final_sha256"]), "unknown concentration")
        require(len(ledger["scalar"]) == 2, "missing scalar")
        for j, q in enumerate(ledger["scalar"]):
            near(q["initial"], values["local"]["scalar"][j]["initial"])
            scale = max(1.0, abs(q["initial"]) + q["absolute_external"])
            diff = q["final"] + q["remaining"] - q["initial"] - q["external"]
            require(abs(diff) / scale < 5e-12, "scalar imbalance")
            require(0 <= q["max_imbalance"] < 5e-12, "intermediate imbalance")
            require(0 <= q["extreme"] < 1e-9, "concentration overshoot")
            require(q["absolute_external"] >= abs(q["external"]) - 1e-5, "signed amount")


def comparison(item, reference, sites, same):
    require(set(item["scores"]) == set(sites), "changed coverage")
    for key, q in item["scores"].items():
        require(set(q) == set(FIELDS), "property pair")
        for name, rows in q.items():
            require(set(rows) == {"hold", *METHODS}, "incomplete method")
            for k, v in rows.items():
                require(
                    v["area_rms"] >= 0 and v["volume_rms"] >= abs(v["volume_bias"]) - 1.0e-10,
                    "impossible concentration range",
                )
                require(
                    v["improved"] >= 0
                    and v["worse"] >= 0
                    and v["improved"] + v["worse"] <= sites[key],
                    "invalid counts",
                )
                if k == "hold" or (same and k == "local"):
                    ctl = reference["scores"][key][name]["hold" if k == "hold" else "net"]
                    for field in ("volume_rms", "area_rms", "volume_bias"):
                        near(v[field], ctl[field], atol=1e-10)


def verify(word, source):
    json.dumps(word, allow_nan=False)
    steps = word["counts"]
    require(len(steps) == 24 and min(steps) > 0, "incomplete clock")
    require(all(x >= y for x, y in zip(steps, source["counts"])), "changed clock")
    sites = word["footprints"]
    require(len(sites) == 23 and sites["bay_all"] == 6916, "coverage")
    require(set(word["windows"]) == {"1", "4"} and word["fields"] == FIELDS, "treatment")
    for key, rows in word["windows"].items():
        require(len(rows) == 4, "duration")
        for i, (start, stop) in enumerate(((0, 24), (0, 8), (8, 16), (16, 24))):
            item = rows[i]
            prior = source["trials"][key]["windows"][i]
            for k in (
                "start",
                "finish",
                "hours",
                "initial_sha256",
                "target_sha256",
                "mean_target_sha256",
            ):
                require(item[k] == prior[k], "changed control " + k)
            require(0 <= item["pressure_relative"] < 1e-9, "external water changed")
            check_ledgers(item["ledger"], sum(steps[start:stop]))
            require(set(item["budgets"]) == {"all_owners", *sites}, "missing footprint")
            for area, values in item["budgets"].items():
                budget(values)
                if key == "4":
                    # Layer treatment preserves the same external water
                    # adjustment on the same clock.
                    single = word["windows"]["1"][i]["budgets"][area]
                    for k in ["incoming", "outgoing"]:
                        near(values[k], single[k], atol=1.0e-4)
                    for method, dd in values["treatments"].items():
                        for k, v in dd.items():
                            near(v, single["treatments"][method][k], atol=1.0e-4)
            controls(item["budgets"])
            comparison(item, prior, sites, steps == source["counts"])
    print(
        "Matched water, time, property, storage and scalar budgets in both depths over all four windows."
    )


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    directory = Path(sys.argv[1]) if len(sys.argv) > 1 else base
    recorded = json.loads((directory / "probe.json").read_bytes())
    previous = json.loads(
        (base.parent / "bay_pressure_march_20261231" / "common.json").read_bytes()
    )
    verify(recorded, previous)
