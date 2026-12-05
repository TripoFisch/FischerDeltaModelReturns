"""Run the frozen interval audit: python -m tools.validation.coastal_water_budget.run HROOT OUT."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import time

import numpy as np

from tools.validation.coastal_flux_e3.probe import Inputs
from tools.validation.coastal_flux_e3.method import exact_product_flux
from .ledger import Ledger

HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def describe(values, area):
    x = np.asarray(values)
    return {"cells": len(area), "area_m2": float(area.sum()),
            "area_weighted_rms_m_s": float(np.sqrt(np.mean(np.sum(x*x*area, axis=1) / area.sum()))),
            "area_weighted_mean_abs_m_s": float(np.mean(np.sum(np.abs(x)*area, axis=1) / area.sum())),
            "max_abs_m_s": float(np.max(np.abs(x))),
            "signed_mean_m_s": float(np.mean(np.sum(x*area, axis=1) / area.sum()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    start = time.time()
    write(args.output / "declaration.json", {
        "plan": json.loads((HERE / "plan.json").read_text()),
        "source_sha256": {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}})
    try:
        inputs = Inputs(args.root)
        model = inputs.model
        ledger = Ledger(model.xy, model.tri)
        assert np.array_equal(ledger.edges, model.edges)
        seam = np.zeros(len(model.tri), dtype=bool)
        seam[[model.owners[k][0] for k in model.join]] = True
        uncapped = (inputs.bed[model.tri] < 100).all(axis=1)
        masks = {"all": np.ones(len(seam), bool), "seam": seam,
                 "uncapped": uncapped, "cap_touching": ~uncapped}
        boundary_sign = np.array([sign[0] for sign in model.signs])
        write(args.output / "geometry.json", {
            "triangles": model.tri.tolist(), "area_m2": model.area.tolist(),
            "masks": {k: np.flatnonzero(v).tolist() for k, v in masks.items()},
            "reference_depth_range_m": [float(inputs.bed.min()), float(inputs.bed.max())]})
        summary = {}
        for branch in ("raw", "control"):
            def field(i):
                h = inputs.bed + inputs.values[f"coast_{branch}_level"][i].astype(float)
                u = np.c_[inputs.values[f"coast_{branch}_u"][i].astype(float),
                          inputs.values[f"coast_{branch}_v"][i].astype(float)]
                return h, u
            rows, residuals, volumes, fluxes = [], [], [], []
            max_cartesian, max_cancel = 0., 0.
            for index in range(len(inputs.times) - 1):
                seconds = float(inputs.times[index + 1] - inputs.times[index])
                h0, u0 = field(index)
                h1, u1 = field(index + 1)
                out = ledger.interval(h0, u0, h1, u1, seconds)
                edge = out["edge_outflow_m3"]
                bay_flux = []
                for f in (0., .5, 1.):
                    _, _, bh, bu = inputs.fields(index, f)
                    bay_flux.append(exact_product_flux(inputs.bay_xy, inputs.bay_edges,
                                                       inputs.bay_sign, bh, bu))
                bay = seconds * (bay_flux[0] + 4 * bay_flux[1] + bay_flux[2]) / 6
                seam_mismatch = edge[model.join] * boundary_sign[model.join] + bay
                row = {"index": index, "start_unix": int(inputs.times[index]),
                       "end_unix": int(inputs.times[index + 1]),
                       "storage_change_m3": float(out["storage_change_m3"].sum()),
                       "residual_m3": float(out["residual_m3"].sum()),
                       "absolute_cell_residual_m3": float(np.abs(out["residual_m3"]).sum()),
                       "land_absolute_edge_outflow_m3": float(np.abs(edge[model.land]).sum()),
                       "seam_signed_mismatch_m3": float(seam_mismatch.sum()),
                       "seam_absolute_edge_mismatch_m3": float(np.abs(seam_mismatch).sum()),
                       "maximum_cell_product_rule_error_m3": float(np.abs(out["cartesian_check_error_m3"]).max()),
                       "internal_cancellation_error_m3": out["global_internal_cancellation_m3"]}
                for name in ("join", "open", "land"):
                    indices = getattr(model, name)
                    row[name + "_outflow_m3"] = float(np.sum(edge[indices] * boundary_sign[indices]))
                rows.append(row)
                residuals.append(out["mean_residual_m_s"])
                volumes.append(out["storage_change_m3"])
                fluxes.append(out["cell_outflow_m3"])
                max_cartesian = max(max_cartesian, row["maximum_cell_product_rule_error_m3"])
                max_cancel = max(max_cancel, abs(row["internal_cancellation_error_m3"]))
            r, v, q = map(np.asarray, (residuals, volumes, fluxes))
            for first in range(0, len(rows), 48):
                np.savez_compressed(args.output / f"{branch}-cells-{first:03d}.npz",
                                    interval_indices=np.arange(first, min(first + 48, len(rows))),
                                    residual_m_s=r[first:first+48], storage_m3=v[first:first+48],
                                    outward_flux_m3=q[first:first+48])
            write(args.output / f"{branch}-intervals.json", rows)
            summary[branch] = {"masks": {name: describe(r[:, mask], model.area[mask])
                                        for name, mask in masks.items()},
                "max_cartesian_identity_error_m3": max_cartesian,
                "max_interior_cancellation_error_m3": max_cancel,
                "cumulative": {key: sum(row[key] for row in rows) for key in (
                    "storage_change_m3", "residual_m3", "absolute_cell_residual_m3",
                    "join_outflow_m3", "open_outflow_m3", "land_outflow_m3",
                    "land_absolute_edge_outflow_m3", "seam_signed_mismatch_m3", "seam_absolute_edge_mismatch_m3")}}
            # Roundoff consistency only. It is not a physical residual threshold.
            if max(max_cartesian, max_cancel) > .01:
                raise AssertionError("Independent mathematical ledger identities failed")
        write(args.output / "results.json", {"completed": True, "intervals": 336,
            "input_sha256": digest(inputs.path), "geometry_sha256": {
                "bay": digest(inputs.geo_path), "coast": digest(inputs.coast_geo_path)},
            "branches": summary, "elapsed_s": time.time() - start,
            "scope": json.loads((HERE / "plan.json").read_text())["interpretation"]})
        files = [{"name": p.name, "bytes": p.stat().st_size, "sha256": digest(p)}
                 for p in sorted(args.output.iterdir()) if p.is_file()]
        if any(p["bytes"] >= 8_000_000 for p in files):
            raise AssertionError("Public artifact exceeds8MB")
        write(args.output / "manifest.json", {"files": files})
        print(json.dumps({"completed": True, "elapsed_s": time.time() - start,
                          "branches": summary}), flush=True)
    except Exception as error:
        write(args.output / "failed.json", {"error": str(error), "type": type(error).__name__})
        raise


if __name__ == "__main__":
    main()
