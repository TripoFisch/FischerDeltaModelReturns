"""Replay the actual river engine; export a conservative spill's boundary hydrograph.

python tools/validation/river_hydrograph/run.py PUBLICATION OUTPUT.json
    --reach river --start 2026-12-03T18:15:00Z --days 14 --parcels 4000

This uses the changing published hydraulics and the engine's own mixing/storage
rules. It is a transport diagnostic on those fields, not independent validation
against a measured tracer release or an as-issued weather reforecast.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path


def summarize(outflow, balance, start, end, planned_mass):
    """Mass-weighted arrivals, retaining censored mass in every denominator."""
    outflow = sorted(outflow)
    total = sum(m for _, m in outflow)
    tolerance = max(1e-8, planned_mass * 1e-8)
    if abs(total - balance["past_end"]) > tolerance:
        raise ValueError("outflow mass differs from engine past_end budget")
    residual = balance["released"] - sum(balance[k] for k in
        ("in_water", "past_end", "decayed", "to_air", "recovered"))
    if abs(residual) > tolerance:
        raise ValueError("river mass budget does not close")
    if any(not math.isfinite(t + m) or m < 0 or t < start or t > end for t, m in outflow):
        raise ValueError("invalid outflow time or mass")
    bins = [0.0] * math.ceil((end - start) / 3600)
    quantiles = {f"p{p}": None for p in (5, 50, 95, 99)}
    cumulative = 0.0
    for t, mass in outflow:
        bins[min(int((t - start) // 3600), len(bins) - 1)] += mass
        cumulative += mass
        for p in (5, 50, 95, 99):
            if quantiles[f"p{p}"] is None and cumulative + tolerance >= planned_mass * p / 100:
                quantiles[f"p{p}"] = t - start
    hydrograph = [{"start": start + i * 3600, "end": min(end, start + (i + 1) * 3600),
                   "mass_kg": m, "kg_per_s": m / min(3600, end - start - i * 3600)}
                  for i, m in enumerate(bins)]
    return {"mass_balance_kg": balance, "planned_mass_kg": planned_mass,
            "mass_residual_kg": residual, "arrived_fraction": total / planned_mass,
            "not_yet_released_kg": max(0.0, planned_mass - balance["released"]),
            "arrival_seconds": quantiles,
            "arrived_mass_mean_seconds": sum((t - start) * m for t, m in outflow) / total if total else None,
            "peak_kg_per_s": max(r["kg_per_s"] for r in hydrograph),
            "hydrograph": hydrograph}


def replay(publication, reach, start, days=14, parcels=4000, seed=20261203,
           x=100.0, mass=1000.0, duration=0.0, step_seconds=60):
    import fdmr_py
    import numpy as np

    root = Path(publication).resolve()
    end = start + days * 86400
    if days <= 0 or not 0 < step_seconds <= 60 or not 0 <= duration < days * 86400:
        raise ValueError("positive horizon, step 0..60 seconds and release within horizon required")
    geometry = root / "geometry" / f"{reach}.json"
    geo = json.loads(geometry.read_text())
    elements = geo["elements"]
    tracer = fdmr_py.RiverParcels([e["start_m"] for e in elements],
        [e["end_m"] for e in elements], [e["width_m"] for e in elements], start, seed)
    hashes = {str(geometry.relative_to(root)): hashlib.sha256(geometry.read_bytes()).hexdigest()}
    files = []
    for t in range(int(start // 86400 * 86400), math.ceil(end), 86400):
        day = datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%d")
        path = root / reach / f"{day}.fdf"
        if not path.exists():
            raise ValueError(f"missing daily hydraulics: {path}")
        _, dims, n, layers, steps, t0, step, fields = fdmr_py.read_field_file(str(path))
        if dims != 1 or n != len(elements) or layers != 1 or t0 > max(t, start) or t0 + steps * step < min(t + 86400, end):
            raise ValueError(f"daily hydraulics do not cover the requested interval: {path}")
        by = {name: np.asarray(values) for name, _, values in fields}
        required = ("velocity", "volume", "dispersion")
        if any(k not in by for k in required):
            raise ValueError(f"missing flow field: {path}")
        for name in (*required, "lateral_mixing", "storage_ratio"):
            if name in by and (not np.isfinite(by[name]).all() or (name != "velocity" and (by[name] < 0).any())):
                raise ValueError(f"invalid {name} field: {path}")
        if (by["volume"] <= 0).any():
            raise ValueError(f"nonpositive river volume: {path}")
        tracer.load_day(str(path))
        hashes[str(path.relative_to(root))] = hashlib.sha256(path.read_bytes()).hexdigest()
        files.append({"day": day, "lateral_mixing": "lateral_mixing" in by,
                      "storage_ratio": "storage_ratio" in by})
    if len({(f["lateral_mixing"], f["storage_ratio"]) for f in files}) != 1:
        raise ValueError("mixed physics fields across days would change engine mode")
    tracer.add_release(x, start, mass, parcels, duration)
    outflow = []
    t = start
    while t < end:
        t = min(end, t + step_seconds)
        tracer.step_to(t)
        outflow.extend(tracer.take_outflow())
    result = summarize(outflow, tracer.mass_balance(), start, end, mass)
    result.update({"schema": 1, "engine": "fdmr_compute::river::RiverTracer", "publication": str(root),
        "reach": reach, "start": start, "end": end, "source_chainage_m": x,
        "boundary_chainage_m": elements[-1]["end_m"], "parcels": parcels, "seed": seed,
        "step_seconds": step_seconds, "duration_seconds": duration, "inputs_sha256": hashes,
        "daily_physics": files, "outflow_time_mass": outflow,
        "limitations": ["Published flow diagnostic; forcing may include revised observations.",
            "Conservative plane source; no withdrawals, reactions or density effects.",
            "Storage only where the publication supplies a sourced storage_ratio.",
            "Export ends at this river boundary; it is not a Delta concentration forecast."]})
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("publication", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--reach", default="river")
    p.add_argument("--start", required=True, help="ISO timestamp with timezone")
    p.add_argument("--days", type=float, default=14)
    p.add_argument("--parcels", type=int, default=4000)
    p.add_argument("--seed", type=int, default=20261203)
    p.add_argument("--x", type=float, default=100)
    p.add_argument("--mass", type=float, default=1000)
    p.add_argument("--duration", type=float, default=0)
    p.add_argument("--step-seconds", type=float, default=60)
    a = p.parse_args()
    dt = datetime.fromisoformat(a.start.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        p.error("--start must include a timezone")
    result = replay(a.publication, a.reach, dt.timestamp(), a.days, a.parcels,
        a.seed, a.x, a.mass, a.duration, a.step_seconds)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: result[k] for k in ("arrived_fraction", "arrival_seconds", "peak_kg_per_s", "mass_residual_kg")}))


if __name__ == "__main__":
    main()
