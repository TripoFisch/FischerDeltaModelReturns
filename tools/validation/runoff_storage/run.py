"""Run frozen continuous-storage sensitivities and strict matched comparisons."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
from itertools import product
import json
import math
from pathlib import Path
from statistics import median
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(HERE))
from fdmr_plugins.river_routing import runoff  # noqa: E402
MODEL_SPEC = importlib.util.spec_from_file_location("runoff_storage_model", HERE / "model.py")
model = importlib.util.module_from_spec(MODEL_SPEC)
MODEL_SPEC.loader.exec_module(model)
simulate = model.simulate

SPEC = importlib.util.spec_from_file_location("storage_scoring", HERE.parent / "storm_runoff/run.py")
scoring = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(scoring)
HOUR = 3600
PRIMARY = "soil_representative_field_capacity_cn"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def routed(excess, plan, lead, base):
    extra = len(runoff.unit_hydrograph(plan["routing_lag_hours"]))
    q = np.asarray(runoff.flow_m3s(list(excess) + [0.] * extra, plan["area_km2"], plan["routing_lag_hours"]))
    generated = float(np.sum(excess) * plan["area_km2"] * 1000)
    if not math.isclose(float(q.sum() * HOUR), generated, rel_tol=1e-12, abs_tol=1e-6):
        raise ValueError("full-tail routing conservation failed")
    return q[lead:len(excess)] + base, {"generated_m3": generated,
            "routed_before_evaluation_m3": float(q[:lead].sum() * HOUR),
            "routed_in_evaluation_m3": float(q[lead:len(excess)].sum() * HOUR),
            "routed_after_evaluation_m3": float(q[len(excess):].sum() * HOUR),
            "routing_residual_m3": float(q.sum() * HOUR) - generated}


def predictions(window, soils, plan, base):
    rain, pet = np.asarray(window["rain_mm"]), np.asarray(window["pet_mm"])
    lead = (window["start"] - window["spin_start"]) // HOUR
    cn = np.asarray(runoff.storm_runoff(rain, lambda _: runoff.retention_mm(plan["baseline_curve_number"])))
    flows, ledgers, stores = {}, {}, {}
    flows["current_cn"], ledgers["current_cn"] = routed(cn, plan, lead, base)
    flows["persistence"] = np.full(len(rain) - lead, base)
    unresolved = soils["unsupported_fraction"]
    if abs(sum(p["weight"] for p in soils["profiles"]) + unresolved - 1) > 1e-10:
        raise ValueError("supported and unknown catchment area do not sum to one")
    for conductivity, initial in product(("low", "representative", "high"), ("wilting", "field_capacity", "saturation")):
        flux, budget = simulate(rain, pet, soils["profiles"], initial, conductivity)
        # Runoff bounds on unsupported area are explicit, not fitted soil properties.
        for unknown in ("zero", "cn", "allrain"):
            name = f"soil_{conductivity}_{initial}_{unknown}"
            unsupported_runoff = unresolved * {"zero": np.zeros(len(rain)), "cn": cn, "allrain": rain}[unknown]
            flows[name], route_budget = routed(flux["runoff_mm"] + unsupported_runoff, plan, lead, base)
            ledgers[name] = {"supported_soils": budget, "unsupported_rain_mm": float(rain.sum() * unresolved),
                             "unsupported_runoff_mm": float(unsupported_runoff.sum()),
                             "unsupported_retention_or_loss_mm": float(rain.sum() * unresolved - unsupported_runoff.sum()),
                             "unknown_fate_note": "No physical soil-storage/deep-loss claim for this residual area.",
                             "routing": route_budget}
            if name == PRIMARY:
                stores = flux
    return flows, ledgers, stores


def run(data_path, plan_path, output):
    if output.exists():
        raise ValueError("result directory must be new")
    data, plan = json.loads(data_path.read_bytes()), json.loads(plan_path.read_bytes())
    if data["plan_sha256"] != sha(plan_path):
        raise ValueError("frozen data/plan mismatch")
    gauge, flags = scoring.hourly_gauge(data["gauge_rows_cfs"])
    nwm = {r["t"]: float(r["value"]) for r in data["nwm_rows_m3s"]
           if r["value"] is not None and math.isfinite(float(r["value"])) and float(r["value"]) >= 0}
    result = {"schema": 1, "classification": plan["classification"], "plan_sha256": sha(plan_path),
              "data_sha256": sha(data_path), "code_sha256": {"run": sha(__file__), "model": sha(HERE / "model.py"),
              "scoring": sha(scoring.__file__), "production_runoff": sha(runoff.__file__)},
              "primary_case": PRIMARY, "soil_summary": {"supported_profiles": len(data["soils"]["profiles"]),
              "unsupported_fraction": data["soils"]["unsupported_fraction"], "units": data["soils"]["units"],
              "sample_points": data["soils"]["sample_points"], "mapunits": data["soils"]["mapunits"]},
              "gauge_excluded_qualifiers": flags, "windows": {}, "limitations": data["limitations"] + [
                  "Known future forcing: this diagnoses runoff response, not issued forecast skill.",
                  "Mapped hydraulic low/high and initial-state bounds are not calibrated ensemble probabilities.",
                  "The unsupported area's unknown water fate prevents a fully specified watershed water budget.",
                  "Fixed pre-origin base flow does not model time-varying groundwater discharge.",
                  "NWM analysis may assimilate observations; independent forecast superiority is not claimed."]}
    arrays = {}
    for w in data["windows"]:
        start, end = w["start"], w["end"]
        before = [gauge[t] for t in range(start - 24 * HOUR, start, HOUR) if t in gauge]
        if len(before) < 18:
            result["windows"][w["name"]] = {"status": "insufficient_preorigin_baseline", "baseline_hours": len(before)}
            continue
        base = median(before)
        flows, accounting, stores = predictions(w, data["soils"], plan, base)
        main = scoring.score_cohort(gauge, {k: v.tolist() for k,v in flows.items()}, start, (end-start)//HOUR, base)
        raw = [nwm.get(t) for t in range(start, end, HOUR)]
        storm = []
        for t in range(start, end, HOUR):
            prior = [nwm.get(t - i * HOUR) for i in range(73)]
            storm.append(base + prior[0] - min(prior) if all(x is not None for x in prior) else None)
        subset = {k: flows[k].tolist() for k in (PRIMARY, "current_cn", "persistence")}
        cohorts = {"all_models": main,
                   "nwm_raw_matched": scoring.score_cohort(gauge, {**subset, "nwm_raw": raw}, start, (end-start)//HOUR, base),
                   "nwm_storm_matched": scoring.score_cohort(gauge, {**subset, "nwm_raw": raw, "nwm_storm": storm}, start, (end-start)//HOUR, base)}
        result["windows"][w["name"]] = {"start": start, "end": end, "requested_end": w["requested_end"],
            "classification": w["classification"], "forcing_tail_excluded_hours": w["forcing_tail_excluded_hours"],
            "preorigin_baseline_m3s": base, "preorigin_supported_hours": len(before),
            "cohorts": cohorts, "water_accounting": accounting}
        arrays[w["name"] + "__time"] = np.arange(start, end, HOUR)
        arrays[w["name"] + "__observed"] = np.array([gauge.get(t, np.nan) for t in range(start, end, HOUR)])
        arrays[w["name"] + "__rain_with_initialization"] = np.asarray(w["rain_mm"])
        arrays[w["name"] + "__pet_with_initialization"] = np.asarray(w["pet_mm"])
        arrays.update({w["name"] + "__" + key: val for key,val in flows.items()})
        arrays.update({w["name"] + "__primary_" + key: val for key,val in stores.items()})
        for key,val in (("nwm_raw", raw), ("nwm_storm", storm)):
            arrays[w["name"] + "__" + key] = np.array([np.nan if x is None else x for x in val])
    output.mkdir(parents=True)
    (output / "results.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", newline="\n")
    np.savez_compressed(output / "trajectories.npz", **arrays)
    print(json.dumps({"output": str(output), "windows": len(result["windows"]), "plan_sha256": result["plan_sha256"]}))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("data", "plan", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    run(args.data, args.plan, args.output)
