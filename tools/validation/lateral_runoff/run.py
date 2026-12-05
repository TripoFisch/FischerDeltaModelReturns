"""Score declared rainfall supply and loss cases, without downstream truth input."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path

import numpy as np
from model import daily_allocation_bounds, event_losses


def stamp(value):
    return int(datetime.fromisoformat(value).timestamp())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def matrix(rows, n):
    return np.asarray([r.get("mm", [np.nan] * n) for r in rows], dtype=float)


def result_case(rain, areas, initial, rate, impervious):
    if not np.isfinite(rain).all():
        return {"status": "missing forcing", "missing_basin_hours": int((~np.isfinite(rain)).sum())}
    calculated = event_losses(rain, 1., initial, rate, impervious)
    volume = lambda x: float((x @ areas).sum() / 1000)
    return {"status": "complete", "rain_volume_m3": volume(rain),
            "excess_volume_m3": volume(calculated["excess_mm"]),
            "initial_loss_volume_m3": volume(calculated["initial_loss_mm"]),
            "constant_loss_volume_m3": volume(calculated["constant_loss_mm"]),
            "ending_initial_deficit_volume_m3": float(calculated["remaining_initial_deficit_mm"] @ (areas * (1 - impervious)) / 1000),
            "maximum_water_balance_error_mm": calculated["maximum_water_balance_error_mm"]}


def run(prepared, plan_path):
    data, plan = json.loads(prepared.read_text()), json.loads(plan_path.read_text())
    if data["plan_sha256"] != sha(plan_path):
        raise ValueError("prepared input belongs to another plan")
    basins = data["basins"]
    areas = np.array([b["area_m2"] for b in basins])
    initial = np.array([b["initial_mm"] for b in basins])
    rate = np.array([b["constant_mm_h"] for b in basins])
    imp = np.array([b["impervious_fraction"] for b in basins])
    daily = data["daily"]
    daily_ends = np.array([d["end"] for d in daily])
    rain_daily = matrix(daily, len(basins))
    volumes = rain_daily @ areas / 1000
    full_hours = np.repeat(rain_daily / 24, 24, axis=0)
    hourly_ends = np.concatenate([np.arange(t - 86400 + 3600, t + 3600, 3600) for t in daily_ends])
    if len(daily_ends) < 2 or not np.all(np.diff(daily_ends) == 86400):
        raise ValueError("daily forcing does not retain every declared slot")
    budget = []
    for window in plan["budget_windows"]:
        start, end = stamp(window["start"]), stamp(window["end"])
        selected = (hourly_ends > start) & (hourly_ends <= end)
        if selected.sum() != (end - start) // 3600:
            raise ValueError("budget window outside prepared forcing")
        event_rain = full_hours[selected]
        cases = {"cvhs_dry": result_case(event_rain, areas, initial, rate, imp),
                 "cvhs_wet": result_case(event_rain, areas, initial * 0, rate, imp)}
        before = full_hours[hourly_ends <= start]
        if np.isfinite(before).all():
            remaining = np.maximum(initial - before.sum(axis=0), 0)
            cases["cvhs_antecedent_no_recovery"] = result_case(event_rain, areas, remaining, rate, imp)
        else:
            cases["cvhs_antecedent_no_recovery"] = {"status": "missing antecedent forcing"}
        budget.append({**window, "rainfall_supply_bounds": daily_allocation_bounds(daily_ends, volumes, start, end),
                       "antecedent_rainfall_supply_bounds": daily_allocation_bounds(daily_ends, volumes, int(hourly_ends[0] - 3600), start),
                       "uniform_stage_iv_event_loss_cases": cases})
    experiments = []
    for window in plan["hourly_windows"]:
        start, end = stamp(window["start"]), stamp(window["end"])
        native_rows = data["hourly"][window["name"]]
        if [r["end"] for r in native_rows] != list(range(start + 3600, end + 3600, 3600)):
            raise ValueError("MRMS does not retain every native slot")
        rain = matrix(native_rows, len(basins))
        spread = np.repeat(rain.reshape(-1, 24, len(basins)).sum(axis=1) / 24, 24, axis=0)
        stage = full_hours[(hourly_ends > start) & (hourly_ends <= end)]
        if len(stage) != (end - start) // 3600:
            raise ValueError("hourly comparison outside prepared Stage IV window")
        forcing_cases = {"mrms_hourly": rain, "mrms_daily_spread": spread, "stage_iv_daily_spread": stage}
        experiments.append({**window, "cases": {
            name: {"cvhs_dry": result_case(forcing, areas, initial, rate, imp),
                   "cvhs_wet": result_case(forcing, areas, initial * 0, rate, imp)}
            for name, forcing in forcing_cases.items()}})
    return {"schema": 1, "classification": plan["classification"], "plan_sha256": sha(plan_path),
            "input_sha256": sha(prepared), "geometry": data["geometry"],
            "stage_grid": data["stage_grid"], "mrms_grid": data["mrms_grid"],
            "budget_windows": budget, "hourly_intensity_experiments": experiments,
            "daily_basin_rainfall_mm": [{"end": int(t), "mean_mm": None if not np.isfinite(v) else float(v / areas.sum() * 1000),
                                           "volume_m3": None if not np.isfinite(v) else float(v)} for t, v in zip(daily_ends, volumes)],
            "code_sha256": {p.name: sha(p) for p in Path(__file__).parent.glob("*.py")},
            "limitations": plan["gates"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prepared", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--plan", type=Path, default=Path(__file__).with_name("plan.json"))
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("output must be new")
    answer = run(args.prepared, args.plan)
    args.output.write_text(json.dumps(answer, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"output_sha256": sha(args.output)}))
