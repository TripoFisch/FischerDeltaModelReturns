"""A compact numerical restart receipt on the regression suite's synthetic water.

Run with the test dependencies and normal fdmr_py import available. No native
hydraulic solve, environmental data download or production publication occurs.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import runpy
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))

from fdmr_plugins.dsm2 import qual_driver as qd
from fdmr_plugins.transport import land
from fdmr_plugins.transport.assimilate import snapshot


def delta(a, b) -> float:
    return float(np.max(np.abs(np.asarray(a) - np.asarray(b)), initial=0.))


def measure(fixture, options, steps: int, split: int, kind: str) -> dict:
    water, src, grid = fixture()
    opts = options(kind)
    stations = [("channel", 1, 300.), ("pond", "pool", 0)]
    rec, full_values, full, full_check = qd.run(water, src, grid, 0, steps, stations, 10., **opts)
    _, _, head, _ = qd.run(water, src, grid, 0, split, stations, 10., **opts)
    legacy = snapshot(head)
    del legacy._land_restart
    try:
        qd.run(water, src, grid, split, steps, stations, start=legacy, **opts)
    except ValueError as error:
        rejected, reason = True, str(error)
    else:
        rejected, reason = False, "legacy state was unexpectedly accepted"
    _, tail_values, tail, tail_check = qd.run(water, src, grid, split, steps, stations, start=snapshot(head), **opts)
    fields = {name: delta(getattr(tail, name), getattr(full, name)) for name in ("c", "cn", "cp", "v", "vp")}
    fields.update({name: max((delta(a, b) for a, b in zip(getattr(tail, name), getattr(full, name))), default=0.)
                   for name in ("cb", "vb")})
    a, b = tail._land_restart.model, full._land_restart.model
    names = ("s", "taken", "returned", "added") if isinstance(a, land.SoilStore) else ("taken", "given", "ratio", "ratios", "t")
    land_deltas = {name: delta(getattr(a, name), getattr(b, name)) for name in names}
    result = {"law": kind, "records": steps, "split_record": split, "timestep_s": grid.dt,
              "legacy_state_rejected": rejected, "legacy_rejection": reason,
              "sample_max_abs_difference": delta(tail_values, full_values[rec > split]),
              "transport_max_abs_differences": fields, "land_max_abs_differences": land_deltas,
              "channel_mass_unaccounted_whole": full_check["unaccounted"],
              "channel_mass_unaccounted_tail": tail_check["unaccounted"]}
    if isinstance(a, land.SoilStore):
        result.update({"land_salt_unaccounted_whole": full_check["land_salt_unaccounted"],
                       "land_salt_unaccounted_tail": tail_check["land_salt_unaccounted"],
                       "land_salt_held_end": full_check["land_salt_held_end"],
                       "land_ledger_tolerance": 1e-8,
                       "land_ledger_passed": abs(full_check["land_salt_unaccounted"]) < 1e-8
                       and abs(tail_check["land_salt_unaccounted"]) < 1e-8})
        # Deliberately replace only the land history with a fresh branch at the
        # split. This is a sensitivity case, NOT what the old driver did: the
        # old driver refused stateful continuation rather than silently resetting.
        reset = snapshot(head)
        _, _, fresh, _ = qd.run(water, src, grid, split, split, [], 10., **opts)
        reset._land_restart = fresh._land_restart
        _, reset_values, reset, _ = qd.run(water, src, grid, split, steps, stations, start=reset, **opts)
        result["deliberate_state_loss_sensitivity"] = {
            "interpretation": "discarded land history only; not historical production behavior or forecast skill",
            "sample_max_abs_difference": delta(reset_values, full_values[rec > split]),
            "land_salt_held_end_difference": float(reset._land_restart.model.s.sum() - b.s.sum()),
        }
    else:
        result["shortened_test_window_s"] = a.window_s
    result["restart_passed"] = rejected and result["sample_max_abs_difference"] == 0 and not any(fields.values()) and not any(land_deltas.values())
    return result


def run() -> dict:
    started = time.perf_counter()
    case = runpy.run_path(str(ROOT / "python/tests/test_land_restart.py"))
    results = [measure(case["fixture"], case["options"], case["STEPS"], case["SPLIT"], kind)
               for kind in ("soil-store", "soil-store+groundwater")]
    saved_window = land.WINDOW_S
    try:
        land.WINDOW_S = 9 * case["DT"]  # numerical rollover test, not a physical six-month replay
        results.append(measure(case["fixture"], case["options"], case["STEPS"], case["SPLIT"], "salt-balance"))
    finally:
        land.WINDOW_S = saved_window
    paths = ["python/fdmr_plugins/dsm2/qual_driver.py", "python/fdmr_plugins/transport/land.py",
             "python/fdmr_plugins/transport/assimilate.py", "python/tests/test_land_restart.py",
             "tools/validation/transport/land_restart.py"]
    return {"experiment": "python-transport-land-restart", "schema": 1,
            "scope": "synthetic prescribed water with reversal, a pool and a wet flooded cell; no native hydraulic solve or observational forecast score",
            "concentration_unit": "uS/cm", "land_inventory_unit": "uS/cm m3 (conductance proxy, not kg salt)",
            "water_storage": "fixed soil-store water volume; no dynamic land water closure demonstrated",
            "passed": all(r["restart_passed"] and r.get("land_ledger_passed", True) for r in results),
            "python": platform.python_version(), "native_solver_executed": False,
            "elapsed_s": time.perf_counter() - started,
            "source_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}, "cases": results}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = run()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "cases": len(report["cases"]), "out": str(args.out), "elapsed_s": report["elapsed_s"]}))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
