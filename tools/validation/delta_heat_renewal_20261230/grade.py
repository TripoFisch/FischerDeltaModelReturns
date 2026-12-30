"""Cross the predeclared thermal restart and weather clocks without changing prior records."""

import json
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pairing
from judge import checks
from measure import connect
from memory import SITES, digest
from network import FOLDS
from receipts import clocks
from restart import KEYS
from validate import OLD, load, summarize, verify

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "delta_heat_influence_20261230"
TAGS = HERE.parent / "delta_water_tags_20261230"
SOURCES = HERE.parent / "delta_marine_air_20261230" / "sources.json"


def assemble(day, folder, db, old, weather, withheld):
    ref = weather["issues"][day]["meta"]
    previous = old["forecast"]["issues"][day]["meta"]
    early = load(OLD / "initialization.json")["records"][day]
    meta = {k: ref[k] for k in ("issue", "water", "cycle", "full_h", "driver_sha256")}
    meta["clocks"] = clocks(db, early, ref, load(SOURCES)[day])
    meta["runs"] = {}
    with np.load(folder.parent / "heatinfluence" / (day + ".npz")) as a:
        times = a["times"]
        assert list(a["sites"]) == list(SITES)
        output = {k: a[k] for k in (("base", "C", "W") if withheld else ("base", "C"))}
    if withheld:
        output["WL"] = np.full_like(output["base"], np.nan)
    for mode in ("base", "C", "C0", "C1", "C2") if withheld else ("base", "C"):
        p = folder / (day + "-" + mode + ".npz")
        record = load(p.with_suffix(".json"))
        meta["runs"][mode] = record
        original = previous["runs"][mode]
        assert record["budget"]["relative_error"] < 1e-7
        assert digest(p) == record["array"]
        for k in original:
            if k not in ("control", "array", "budget"):
                assert record[k] == original[k]
        with np.load(p) as f:
            assert list(f["sites"]) == list(SITES)
            np.testing.assert_array_equal(f["times"], times)
            if mode == "base":
                assert record["control"] == ref["ledger"]["L"]["digest"]
                output["L"] = f["future"]
            elif mode == "C":
                output["CL"] = f["future"]
            else:
                skip = FOLDS[int(mode[-1])]
                assert list(skip) == record["omit"] and set(skip).isdisjoint(record["donors"])
                for s in skip:
                    j = SITES.index(s)
                    output["WL"][:, j] = f["future"][:, j]
    assert all(np.isfinite(v).all() for v in output.values())
    np.savez(folder / (day + ".npz"), times=times, sites=SITES, **output)
    (folder / (day + ".json")).write_text(json.dumps(meta, allow_nan=False) + "\n")
    return tuple(output)


def main(folder, db, withheld):
    old = load(PRIOR / "results.json")
    verify(old)
    weather = load(TAGS / "paths.json")
    with closing(connect(db)) as conn:
        for day in KEYS:
            modes = assemble(day, folder, conn, old, weather, withheld)
    with patch.object(pairing, "WINDOWS", KEYS), patch.object(pairing, "MODES", modes):
        report = pairing.summary(folder, db)
    assert report["common"]["all"]["n"] == 50345 and report["lead"]["all"]["n"] == 50954
    for day, row in report["issues"].items():
        for band, sites in row["metrics"].items():
            for s, r in sites.items():
                for m in ("base", "C", "W", "L", "hold"):
                    if m == "W" and not withheld:
                        continue
                    prior = weather if m == "L" else old["forecast"]
                    assert prior["issues"][day]["metrics"][band][s].get(m) == r.get(m)
    regions = summarize({d: r["metrics"]["all"] for d, r in report["issues"].items()}, modes)
    report["regions"] = regions
    report["checks"] = {}
    for m in ("CL", "WL") if withheld else ("CL",):
        v = checks(report, m, "L")
        orig = checks(report, m, "base")
        both = all(regions[k]["mean"][m] < regions[k]["mean"]["L"] for k in ("west", "inland"))
        sites = sum(r < 1 for r in v["site"].values())
        safe = max(*orig["site"].values(), *orig["lead"].values(), orig["september_rvb"]) <= 1.05
        report["checks"][m] = {
            "weather": v,
            "original": orig,
            "both": both,
            "sites": sites,
            "passed": bool(v["passed"] and both and sites >= 4 and safe),
        }
    report["passed"] = (
        withheld and old["summary"]["joint_followup"] and all(d["passed"] for d in report["checks"].values())
    )
    name = "results.json" if withheld else "prelim.json"
    (folder / name).write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(report["lead"]["all"]["equal"], report["common"]["all"]["equal"])
    print(report["checks"])


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), "--available" not in sys.argv)
