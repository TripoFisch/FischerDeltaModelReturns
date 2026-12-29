"""Generate prelaunch currents and stage responses without reading target windows."""

import json
import os
import sys
from contextlib import chdir
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

import numpy as np
import prism_modes as pm
from prism_balance import Basin
from prism_mesh import STORE, VALID, checksum, dump

from shoal_stress import CASES, analytic_checks, closure, modes

PRISM = Path(os.environ["PRISM"])
ATLAS = Path(os.environ["ATLAS"])
FITS = ("2022", "2020")
REFS = ("parts", "light", "heavy", "fine")
JOBS = {
    **{name: (name, "parts") for name in CASES},
    "compound300": ("compound", "fine"),
}


def read_report(name):
    return json.loads(Path(name + ".json").read_bytes())


@lru_cache(maxsize=1)
def geometry():
    with chdir(PRISM):
        return pm.registry()


def survey(mesh):
    item = geometry()[mesh]
    path = ATLAS / f"{mesh}.npz"
    assert item["usable"] and checksum(path) == item["sha256"]
    grid = dict(np.load(path))
    loc = item["stations"]
    probes = [loc[s]["patch"] for s in VALID]
    assert loc[pm.REF]["patch"] == probes[0]
    return grid, loc, probes[0]


def fit(window):
    assert window in FITS
    with chdir(PRISM):
        t, law, _mean, coef, _condition = pm.training(window)
    lat = geometry()["parts"]["stations"][pm.REF]["lat"]
    design = pm.harmonic(t, law, lat)
    assert coef.shape == (56,) and design.shape == (362 * 24, 56)
    return t, law, coef, design


def receipts():
    records = {"steps": {}, "analytic": analytic_checks(), "geometry": {}}
    for mesh in ("parts", "fine"):
        terrain, loc, ref = survey(mesh)
        records["geometry"][mesh] = {
            "patches": len(terrain["cells"]),
            "interfaces": len(terrain["a"]),
            "sf": ref,
            "checksum": geometry()[mesh]["sha256"],
            "stations": loc,
        }
    for yr in FITS:
        t, law, coef, design = fit(yr)
        refs = {}
        budget = json.loads((PRISM / f"budget-{yr}.json").read_bytes())["variants"]
        for name in REFS:
            rec = budget[name]
            path = PRISM / rec["file"]
            assert checksum(path) == rec["sha256"]
            refs[name] = rec["sha256"]
        cards = {}
        for method in CASES:
            test = modes(law, coef, design, ref, method)
            cards[method] = list(test.names)
        records["steps"][yr] = {
            "first": int(t[0]),
            "last": int(t[-1]),
            "terms": cards,
            "references": refs,
        }
    files = [
        "prism_balance.py",
        "prism_mesh.py",
        "prism_modes.py",
        "prism_levels.py",
        "prism_meter.py",
        "prism_sums.py",
        "geometry.json",
        "harbor.json",
        "budget-2022.json",
        "budget-2020.json",
    ]
    records["donor"] = {f: checksum(PRISM / f) for f in files}
    records["antecedents"] = {
        "2022": checksum(pm.OLDER / "fit-inputs.npz"),
        "2020": checksum(pm.SHELF / "inputs.npz"),
    }
    print(
        "survey",
        [(k, v["patches"], v["interfaces"]) for k, v in records["geometry"].items()],
    )
    return records


def marker():
    inputs = read_report("stress-inputs")
    assert inputs["donor"]["prism_balance.py"] == checksum(PRISM / "prism_balance.py")
    for f, v in inputs["donor"].items():
        assert checksum(PRISM / f) == v
    for line in Path("stress.sha256").read_text().splitlines():
        digest, file = line.split("  ", 1)
        assert Path(file).name == file and checksum(Path(file)) == digest, file
    return checksum(Path("stress.sha256"))


def run(window, key):
    mode, mesh = JOBS[key]
    _t, law, coef, history = fit(window)
    grid, loc, ref = survey(mesh)
    forcing = modes(law, coef, history, ref, mode)
    basin = Basin(grid)
    details, scale = closure(basin, forcing, mode)
    print(window, key, len(details["iterations"]), details["admissible"], flush=True)
    if not details["admissible"]:
        return details
    np.savez_compressed(
        STORE / f"rate-{window}-{key}.npz", rate=basin.rate, speed=scale
    )
    # Inject a single frozen physical basin. The untouched donor routine
    # checks all 56 unit tide and rotation budgets independently.
    with patch.object(pm, "Basin", return_value=basin):
        budget, rows = pm.run_mode(
            window, key, mesh, {"method": mode}, grid, loc, coef, law
        )
    details.update(budget)
    dump(f"residual-{window}-{key}", rows)
    details["residual_sha256"] = checksum(Path(f"residual-{window}-{key}.json"))
    return details


def group(window, keys):
    lock = marker()
    for name in keys:
        dest = f"trial-{window}-{name}"
        assert not Path(dest + ".json").exists()
        try:
            result = run(window, name)
        except (AssertionError, RuntimeError, ValueError, KeyError) as exc:
            result = {
                "admissible": False,
                "reason": type(exc).__name__,
                "message": str(exc),
            }
        dump(dest, {**result, "lock": lock, "name": name, "window": window})
        print(name, result.get("reason"), result.get("message", "")[:240], flush=True)


def summaries():
    lock = marker()
    record = {}
    for year in FITS:
        totals = {}
        for name in JOBS:
            item = read_report(f"trial-{year}-{name}")
            assert (
                item["lock"] == lock and item["name"] == name and item["window"] == year
            )
            if item["admissible"]:
                assert checksum(Path(item["file"])) == item["sha256"]
                assert max(item["residuals"].values()) < 1.0e-7
            totals[name] = item
        record[year] = totals
    report = {k: all(y[k]["admissible"] for y in record.values()) for k in JOBS}
    print("eligibility", report)
    return report


if __name__ == "__main__":
    if sys.argv[1] == "inputs":
        dump("stress-inputs", receipts())
    elif sys.argv[1] == "summary":
        dump("admissible", summaries())
    else:
        group(sys.argv[1], sys.argv[2:] or list(JOBS))
