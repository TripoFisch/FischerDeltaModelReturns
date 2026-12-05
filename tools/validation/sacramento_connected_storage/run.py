"""Frozen conditional storage screen, with original-mask and datum limitations."""

import argparse
import gzip
import hashlib
import importlib.util
import itertools
import json
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

import geometry
import model
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "python"))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


prior = load(
    "connected_prior_attribution", HERE.parent / "river_budget_attribution/run.py"
)
storage = load("connected_prior_storage", HERE.parent / "river_storage/model.py")
sha = geometry.sha


def save(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def supported(intervals, series):
    kept, _, values = storage.shared_intervals(intervals, {}, series)
    hours = float(np.diff(kept, axis=1).sum() / 3600)
    original = float(np.diff(np.asarray(intervals), axis=1).sum() / 3600)
    return (
        kept,
        values,
        {
            "covered_hours": hours,
            "original_hours": original,
            "complete_original_mask": abs(hours - original) < 1e-10,
            "omitted_hours": original - hours,
        },
    )


def run(args):
    if args.output.exists():
        raise FileExistsError("Preserve prior results; use a fresh output")
    started = time.process_time()
    plan = json.loads((HERE / "plan.json").read_text())
    freeze = json.loads((HERE / "freeze.json").read_text())
    if sha(HERE / "plan.json") != freeze["plan_sha256"]:
        raise ValueError("Frozen plan changed")
    if (
        sha(args.attribution)
        != "1e9c66a1adfd2a7d6f8c22e9d27eb3c5f34a847be23dc24d90a2f3c1f1ac8855"
    ):
        raise ValueError("Original attribution changed")
    data = json.loads(args.attribution.read_text())
    raw, manifest = prior.bypass.load_raw(args.observations)
    if manifest != data["new_observation_manifest"]:
        raise ValueError("Stage observation manifest changed")
    old = json.loads(
        (HERE.parent / "river_budget_attribution/20261204-diagnostics.json").read_text()
    )
    operations_path = (
        HERE.parent
        / "sacramento_storage_operations/results/20261204-full-results.json.gz"
    )
    operations = json.loads(gzip.decompress(operations_path.read_bytes()))
    geo, partitions = geometry.prepare(
        args.geometry,
        HERE.parent / "river_measurement_audit/source-audit.json",
        HERE.parent / "river_measurement_audit/source-evidence.tar.gz",
        plan,
    )
    inputs = [
        args.attribution,
        operations_path,
        HERE.parent / "river_budget_attribution/20261204-diagnostics.json",
        HERE.parent / "river_measurement_audit/source-audit.json",
        HERE.parent / "river_measurement_audit/source-evidence.tar.gz",
        args.observations / "manifest.json",
        *args.geometry.glob("*"),
    ]
    inputs.extend(args.observations / r["path"] for r in manifest if "path" in r)
    code = [
        *HERE.glob("*.py"),
        HERE / "plan.json",
        HERE / "freeze.json",
        HERE.parent / "river_budget_attribution/run.py",
        HERE.parent / "river_operations/bypass.py",
        HERE.parent / "river_storage/model.py",
        HERE.parent / "river_budget/ledger.py",
        ROOT / "python/fdmr_adapters/cdec.py",
    ]
    hashes = {str(p.resolve()): sha(p) for p in inputs + code if p.is_file()}
    args.output.mkdir(parents=True)
    declaration = {
        "schema": 1,
        "started_utc": datetime.now(UTC).isoformat(),
        "plan": plan,
        "freeze": freeze,
        "input_code_sha256": hashes,
        "source_stage_manifest": manifest,
        "python": sys.version,
        "numpy": np.__version__,
        "geometric_assumption": "Historical footprint only; actual wet area and datum ties unresolved",
    }
    save(args.output / "declaration.json", declaration)
    save(args.output / "geometry.json", geo)
    save(args.output / "partition.geojson", partitions)
    windows = {}
    arrays = {}
    for name in plan["windows"]:
        b = data["windows"][name]["budget"]["all_cases_matched_to_bsl"][
            "sutter_upstream_boundary"
        ]
        intervals = b["covered_intervals_utc_seconds"]
        seconds = b["covered_hours"] * 3600
        period = "november" if name.startswith("november") else "april"
        stage = {}
        quality = {}
        for station in plan["stations"]:
            stage[station], quality[station] = prior.stage_series(
                raw[period + ":" + station + ":1"], station, b["start"], b["end"]
            )
        previous = operations["windows"][name]
        if previous["storage"]["covered_intervals_utc_seconds"] != intervals:
            raise ValueError("Mainstem and connected-storage original masks differ")
        mainstem = previous["storage"]["cases"]
        points = {}
        uniform = {}
        sectors = {}
        for station, series in stage.items():
            kept, values, coverage = supported(intervals, {station: series})
            delta = float(np.diff(values[station], axis=1).sum()) if len(kept) else None
            reference = old["windows"][name]["matched_point_stage_changes"][station]
            if abs(coverage["covered_hours"] - reference["covered_hours"]) > 1e-10 or (
                delta is not None
                and abs(delta - reference["signed_stage_change_on_available_subset_m"])
                > 1e-10
            ):
                raise ValueError("Prior point-stage diagnostics no longer reproduce")
            points[station] = {
                **coverage,
                "stage_change_on_supported_subset_m": delta,
                "stage_change_on_original_mask_m": delta
                if coverage["complete_original_mask"]
                else None,
                "full_mask_parity_passed": True,
            }
            arrays[name + "_" + station + "_intervals"] = kept
            arrays[name + "_" + station + "_stage"] = values[station]
            uniform[station] = {
                "status": "conditional_not_observed_storage"
                if coverage["complete_original_mask"]
                else "missing_original_stage_support",
                "cases": model.scenarios(
                    geo["area_m2_epsg3310"],
                    delta,
                    plan["area_fractions"],
                    mainstem,
                    seconds,
                )
                if coverage["complete_original_mask"]
                else None,
            }
            sectors[station] = {
                "area_m2": geo["nearest_station_partition_area_m2"][station],
                "status": uniform[station]["status"],
                "storage_change_by_fraction_m3": {
                    str(f): model.storage_change(
                        geo["nearest_station_partition_area_m2"][station], delta, f
                    )
                    for f in plan["area_fractions"]
                }
                if coverage["complete_original_mask"]
                else None,
            }
        regional = {"status": "missing_original_stage_support", "cases": None}
        if all(row["complete_original_mask"] for row in points.values()):
            full_change = sum(
                geo["nearest_station_partition_area_m2"][s]
                * points[s]["stage_change_on_original_mask_m"]
                for s in stage
            )
            regional = {
                "status": "conditional_not_observed_storage",
                "cases": model.scenarios(
                    geo["area_m2_epsg3310"],
                    full_change / geo["area_m2_epsg3310"],
                    plan["area_fractions"],
                    mainstem,
                    seconds,
                ),
            }
        pairs = {}
        for a, b_name in itertools.combinations(stage, 2):
            kept, values, coverage = supported(
                intervals, {a: stage[a], b_name: stage[b_name]}
            )
            key = a + "_" + b_name
            pairs[key] = {
                **coverage,
                **model.coherence(kept, values[a], values[b_name]),
                "budget_correction_not_computed_on_subset": True,
            }
            arrays[name + "_" + key + "_intervals"] = kept
            arrays[name + "_" + key + "_a"] = values[a]
            arrays[name + "_" + key + "_b"] = values[b_name]
        windows[name] = {
            "original_covered_hours": seconds / 3600,
            "original_mask_sha256": hashlib.sha256(
                json.dumps(intervals, separators=(",", ":")).encode()
            ).hexdigest(),
            "point_support": points,
            "quality": quality,
            "single_gauge_uniform_footprint": uniform,
            "individual_geographic_sectors": sectors,
            "regional_proxy": regional,
            "paired_temporal_coherence": pairs,
            "unresolved_mainstem_reference": mainstem,
            "physical_gates": {
                "absolute_stage_datum": "unverified",
                "connected_wet_area": "unmeasured",
                "managed_outlet_flows": "unmeasured",
                "all_regional_stage_support": regional["status"]
                != "missing_original_stage_support",
            },
        }
    np.savez_compressed(args.output / "arrays.npz", **arrays)
    result = {
        "schema": 1,
        "plan": plan,
        "declaration_sha256": sha(args.output / "declaration.json"),
        "geometry": geo,
        "windows": windows,
        "arrays_sha256": sha(args.output / "arrays.npz"),
        "cpu_s": time.process_time() - started,
        "physical_storage_inferred": False,
        "production_changes": False,
        "meaning": "All area-fraction scenarios are conditional diagnostics; none is a calibrated source or demonstrated budget closure.",
    }
    for path, digest in hashes.items():
        if sha(path) != digest:
            raise ValueError("Frozen input or code changed during analysis")
    save(args.output / "results.json", result)
    print(
        json.dumps(
            {
                "area_km2": geo["area_m2_epsg3310"] / 1e6,
                "sector_km2": {
                    k: v / 1e6
                    for k, v in geo["nearest_station_partition_area_m2"].items()
                },
                "windows": {
                    k: {
                        "hours": v["original_covered_hours"],
                        "regional_status": v["regional_proxy"]["status"],
                        "paired_change_difference_m": {
                            p: r["cumulative_change_difference_m"]
                            for p, r in v["paired_temporal_coherence"].items()
                        },
                    }
                    for k, v in windows.items()
                },
                "cpu_s": result["cpu_s"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("attribution", "observations", "geometry", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    run(parser.parse_args())
