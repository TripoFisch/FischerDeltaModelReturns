"""Validate frozen EC replay provenance/parity/ledgers before scoring fixed cases.

The cases, stations, masks and metrics were declared in plan.json before replay.
This script cannot tune the model or replace a failed replay with another case.
"""
from __future__ import annotations

import argparse
from collections import Counter
import importlib.util
import json
from pathlib import Path
import sqlite3
import sys

import numpy as np

_spec = importlib.util.spec_from_file_location("salinity_exchange_replay", Path(__file__).with_name("run.py"))
_replay = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_replay)
digest, sha, stamp = _replay.digest, _replay.sha, _replay.stamp
verify_inputs, write_json = _replay.verify_inputs, _replay.write_json


def residuals(check):
    """Absolute and scale-aware independent control-volume checks, EC*m3."""
    land_start = check.get("land_salt_held_start") or 0.
    land_end = check.get("land_salt_held_end") or 0.
    definitions = {
        "network": (check["unaccounted"], abs(check["mass_start"]) + abs(check["in"]) + abs(check["out"]) + abs(check.get("assimilated", 0.))),
    }
    if "land_salt_unaccounted" in check:
        definitions["land"] = (check["land_salt_unaccounted"], abs(land_start) + abs(check["land_salt_taken"]) + abs(check["land_salt_returned"]) + abs(check["land_salt_added"]))
    if "combined_unaccounted" in check:
        definitions["combined"] = (check["combined_unaccounted"], abs(check["mass_start"]) + abs(land_start) + abs(check["external_in_excluding_land"]) + abs(check["external_out_excluding_land"]) + abs(check["land_salt_added"]) + abs(check.get("assimilated", 0.)))
        # Recompute independently from raw ledger terms, not reported residual.
        independent = check["mass_end"] + land_end - check["mass_start"] - land_start - check["in"] + check["land_network_returned"] + check["out"] - check["land_network_taken"] - check.get("assimilated", 0.) - check["land_salt_added"]
        if not np.isclose(independent, check["combined_unaccounted"], rtol=1e-9,
                          atol=64 * np.finfo(float).eps * max(1., definitions["combined"][1])):
            raise ValueError("reported combined residual disagrees with raw ledger")
    return {name: {"signed_residual": float(value), "scale": max(1., float(scale)),
                   "relative_absolute_residual": abs(float(value)) / max(1., float(scale))}
            for name, (value, scale) in definitions.items()}


def exact_parity(a, b):
    if set(a) != set(b):
        raise ValueError("baseline/current-legacy final state fields differ")
    return {key: {"exact": bool(np.array_equal(a[key], b[key])),
                  "max_absolute_difference": float(np.max(np.abs(a[key] - b[key]), initial=0.))}
            for key in a}


def errors(model, observed):
    if not len(observed):
        return {"n": 0, "mae": None, "rmse": None, "bias": None}
    error = np.asarray(model) - observed
    return {"n": len(error), "mae": float(np.mean(abs(error))),
            "rmse": float(np.sqrt(np.mean(error**2))), "bias": float(np.mean(error))}


def score_event(t, observed, branches, stations, origin, end):
    """Identical support for every candidate, including daily means and zeros."""
    selection = (t > origin) & (t <= end)
    mask = selection[:, None] & np.isfinite(observed) & (observed >= 0)
    for model in branches.values():
        mask &= np.isfinite(model)
    result = {"stations": {}, "summary": {}}
    daily = {name: [] for name in branches}
    daily_relative = {name: [] for name in branches}
    for j, station in enumerate(stations):
        valid = mask[:, j]
        row = {"available_grid_samples": int(selection.sum()), "common_samples": int(valid.sum()),
               "quarter_hour": {name: errors(values[valid, j], observed[valid, j]) for name, values in branches.items()}, "days": []}
        for day in range((end - origin) // 86400):
            slot = selection & (t > origin + day*86400) & (t <= origin + (day+1)*86400)
            kept = valid & slot
            n = int(kept.sum())
            d = {"window_day": day + 1, "available_grid_samples": int(slot.sum()),
                 "common_samples": n, "expected_samples": 96, "accepted": n >= 48, "branches": {}}
            if n >= 48:
                mean = float(observed[kept, j].mean())
                d["observed_mean"] = mean
                for name, values in branches.items():
                    predicted = float(values[kept, j].mean())
                    error = predicted - mean
                    d["branches"][name] = {"mean": predicted, "absolute_error": abs(error),
                        "signed_error": error, "relative_absolute_error": abs(error)/mean if mean > 0 else None}
                    daily[name].append(error)
                    if mean > 0:
                        daily_relative[name].append(abs(error)/mean)
            row["days"].append(d)
        result["stations"][station] = row
    for name, values in branches.items():
        result["summary"][name] = {"quarter_hour": errors(values[mask], observed[mask]),
            "daily_mean": errors(np.asarray(daily[name]), np.zeros(len(daily[name]))),
            "daily_relative_n": len(daily_relative[name]),
            "daily_relative_mae": float(np.mean(daily_relative[name])) if daily_relative[name] else None}
    return result, mask


def missing_source_treatments(grid, stores, raw_volumes):
    """A missing prescribed series is not necessarily a zero-EC actual inflow.

    The corrected land law fills all modeled positive ports from its store;
    legacy fills only the drain, leaving positive diversion/seepage exterior.
    """
    from fdmr_plugins.dsm2 import qual_driver as qd
    drains, ports = set(), set()
    for _, drain, takes in qd.land_units(grid):
        suffix = grid.qext_names[drain][len("dicu_drain_"):]
        if suffix.isdigit() and stores.get(int(suffix), 0.) > 0:
            drains.add(grid.qext_names[drain])
            ports.update(grid.qext_names[i] for i in [drain] + takes)
    return {name: {"positive_inflow_m3": volume, "prescribed_series": "absent",
        "actual_positive_flow_treatment": {
            "baseline_soil": "soil store return" if name in drains else "exterior zero concentration",
            "legacy_soil": "soil store return" if name in drains else "exterior zero concentration",
            "integrated_soil": "internal soil store return" if name in ports else "exterior zero concentration",
            "prescribed": "exterior zero concentration"}}
        for name, volume in raw_volumes.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    config = json.loads((args.out / "declaration.json").read_text())
    signature = digest(config)
    plan = config["plan"]
    loaded, receipts, balances = {}, {}, {}
    failures = []
    for branch in plan["branches"]:
        verify_inputs(config, branch)
        folder = args.out / branch
        receipt = json.loads((folder / "complete.json").read_text())
        if receipt["signature"] != signature or sha(folder / "arrays.npz") != receipt["arrays_sha256"]:
            raise ValueError(f"branch provenance mismatch: {branch}")
        with np.load(folder / "arrays.npz") as values:
            loaded[branch] = {key: values[key] for key in values.files}
        receipts[branch] = receipt
        balances[branch] = [residuals(check) for check in receipt["checks"]]
        for segment, rows in enumerate(balances[branch]):
            for quantity, row in rows.items():
                if quantity == "combined" and branch == "legacy_soil":
                    continue  # This is the defect being measured, not hidden by a gate.
                if row["relative_absolute_residual"] > 1e-6:
                    failures.append(f"{branch} segment {segment} {quantity} ledger fails")
    parity = exact_parity(loaded["baseline_soil"], loaded["legacy_soil"])
    if any(not row["exact"] for row in parity.values()):
        failures.append("current legacy does not reproduce baseline exactly")
    records = loaded["baseline_soil"]["records"]
    expected = np.arange(config["first"] + 900//config["dt"], config["last"] + 1, 900//config["dt"])
    for branch, values in loaded.items():
        if not np.array_equal(values["records"], expected):
            failures.append(f"{branch} timestamp/sample coverage changed")
        if not np.isfinite(values["samples"]).all():
            failures.append(f"{branch} has nonfinite gauge values")
    gates = {"signature": signature, "parity": parity, "balances": balances, "failures": failures,
             "passed": not failures}
    write_json(args.out / "gates.json", gates)
    if failures:
        raise ValueError("skill interpretation blocked: " + "; ".join(failures))
    sys.path.insert(0, str(Path(config["current_code"]) / "python"))
    from fdmr_plugins.dsm2 import qual_driver as qd
    from fdmr_plugins.transport.land import load_units
    from fdmr_runner import assimilation as a
    from fdmr_store import Value
    db = sqlite3.connect(Path(config["frozen"]).joinpath("gauges.sqlite").as_uri() + "?mode=ro&immutable=1", uri=True)
    class Readings:
        def values(self, source, site, parameter, start, end):
            return [Value(*row) for row in db.execute(
                "SELECT o.t,o.value,o.qualifier FROM obs o JOIN series s ON s.id=o.series_id "
                "WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>=? AND o.t<? ORDER BY o.t",
                (source, site, parameter, start, end))]
    grid = qd.grid(Path(config["tidefile"]))
    readings = Readings()
    observed = a.observed(readings, config["entries"], grid, config["last"])[records]
    t = config["t0"] + config["dt"] * records
    branches = {name: values["samples"] for name, values in loaded.items()}
    results, masks, qualifiers = {}, {}, {}
    for event in plan["events"]:
        origin, end = stamp(event["origin"]), stamp(event["end"])
        result, mask = score_event(t, observed, branches, plan["stations"], origin, end)
        results[event["name"]] = result
        masks[event["name"]] = mask
        qualifiers[event["name"]] = {entry["name"]: dict(Counter(str(v.qualifier) for v in readings.values(
            entry["source"], entry["site"], entry["parameter"], origin+1, end+1))) for entry in config["entries"]}
    db.close()
    np.savez_compressed(args.out / "matched.npz", times=t, observed=observed,
                        **{f"model_{key}": value for key, value in branches.items()},
                        **{f"mask_{key}": value for key, value in masks.items()})
    result = {"schema": 1, "signature": signature, "scorer_sha256": sha(__file__),
        "classification": plan["classification"], "units": plan["units"],
        "limitations": plan["limitations"], "gates_sha256": sha(args.out / "gates.json"),
        "matched_sha256": sha(args.out / "matched.npz"), "events": results,
        "qualifier_counts": qualifiers, "quality_rule": "Finite nonnegative EC; approval status recorded, not interpreted as complete measurement-quality screening.",
        "resources": {key: {k: receipt[k] for k in ("cpu_s", "wall_s")} for key, receipt in receipts.items()},
        "missing_source_audit": missing_source_treatments(grid, load_units(Path(config["land_region"])),
            receipts["integrated_soil"]["unspecified_concentration_inflow_m3"])}
    write_json(args.out / "results.json", result)
    print(json.dumps({key: row["summary"] for key, row in results.items()}, indent=2))


if __name__ == "__main__":
    main()
