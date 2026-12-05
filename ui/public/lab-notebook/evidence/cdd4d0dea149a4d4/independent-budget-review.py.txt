"""Independent Cartesian-polynomial review of the frozen interval ledger.

No producer Ledger/Inputs/elements/topology imports. Fit Cartesian gradients
from local coordinates; integrate time-polynomial coefficients analytically.
Use separate tensor-product linear-basis integrals for boundary fluxes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np


def sha(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def boundaries(geo):
    xy = np.column_stack([geo["x"], geo["y"]])
    triangles = np.asarray(geo["triangles"], int)
    owners = {}
    for cell, nodes in enumerate(triangles):
        for i in range(3):
            edge = tuple(sorted((int(nodes[i]), int(nodes[(i+1) % 3]))))
            owners.setdefault(edge, []).append((cell, int(nodes[(i+2) % 3])))
    result = {}
    for edge, adjacent in owners.items():
        if len(adjacent) != 1:
            continue
        cell, opposite = adjacent[0]
        a, b = edge
        direction = xy[b]-xy[a]
        normal = np.array([direction[1], -direction[0]])
        if normal @ (xy[opposite]-xy[a]) > 0:
            normal = -normal
        result[edge] = (normal, cell)
    return xy, triangles, result


MASS = np.array([[1/3, 1/6], [1/6, 1/3]])


def boundary_integral(h0, h1, u0, u1, edges, normal, seconds):
    h = np.stack([h0[edges], h1[edges]])
    u = np.stack([u0[edges], u1[edges]])
    return seconds*np.einsum("tei,sejd,ts,ij,ed->e", h, u, MASS, MASS, normal)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("series", type=Path)
    ap.add_argument("audit", type=Path)
    ap.add_argument("out", type=Path)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    results = json.loads((args.audit/"results.json").read_text())
    if sha(args.series) != results["input_sha256"]:
        raise ValueError("Source identity mismatch")
    geo_path = args.series.parent/"branches/control/geometry/coast.json"
    bay_path = args.series.parent/"branches/control/geometry/bay.json"
    for name, path in [("coast", geo_path), ("bay", bay_path)]:
        if sha(path) != results["geometry_sha256"][name]:
            raise ValueError("Geometry identity mismatch")
    geo, bay = json.loads(geo_path.read_text()), json.loads(bay_path.read_text())
    xy, triangles, boundary = boundaries(geo)
    by, _, bay_boundary = boundaries(bay)
    local = xy[triangles[:, 1:]]-xy[triangles[:, :1]]
    inverse = np.linalg.inv(local)
    area = abs(np.linalg.det(local))/2
    bed, bay_bed = np.asarray(geo["depth_m"], float), np.asarray(bay["depth_m"], float)
    edges = np.array(sorted(boundary), int)
    normals = np.array([boundary[tuple(edge)][0] for edge in edges])
    join = {tuple(sorted(edge)) for edge in geo["edges"]["bay"]}
    opened = {tuple(sorted(edge)) for edge in geo["edges"]["open"]}
    kinds = {name: np.array([tuple(edge) in group for edge in edges])
             for name, group in [("join", join), ("open", opened)]}
    kinds["land"] = ~(kinds["join"] | kinds["open"])
    seam = np.zeros(len(triangles), bool)
    for edge in join:
        seam[boundary[edge][1]] = True
    masks = {"all": np.ones(len(triangles), bool), "seam": seam, "uncapped": (bed[triangles] < 100).all(axis=1)}
    masks["cap_touching"] = ~masks["uncapped"]
    published_geo = json.loads((args.audit/"geometry.json").read_text())
    for name, mask in masks.items():
        np.testing.assert_array_equal(np.flatnonzero(mask), published_geo["masks"][name])
    np.testing.assert_allclose(area, published_geo["area_m2"], rtol=1e-12, atol=1e-6)
    key = lambda pos: tuple(sorted(map(tuple, pos)))
    donor = {key(by[list(edge)]): (edge, bay_boundary[tuple(sorted(edge))][0]) for edge in map(tuple, bay["edges"]["coast"])}
    receiver = edges[kinds["join"]]
    if {key(xy[edge]) for edge in receiver} != donor.keys():
        raise ValueError("Exact coordinate seam bijection failed")
    bay_edges = np.array([donor[key(xy[edge])][0] for edge in receiver])
    bay_normals = np.array([donor[key(xy[edge])][1] for edge in receiver])
    with np.load(args.series) as z:
        data = {k: z[k] for k in z.files if k.startswith(("coast_", "bay_control_")) or k in ("t", "bay_used")}
    t = data["t"]
    if len(t) != 337 or not np.all(np.diff(t) == 3600):
        raise ValueError("Expected full336hour support")
    outcome = {"pass": True, "source_sha256": sha(__file__), "producer_results_sha256": sha(args.audit/"results.json"),
               "series_sha256": sha(args.series), "intervals": 336, "cells": len(triangles),
               "seam_cells": int(seam.sum()), "branches": {},
               "interpretation": "Mathematical consistency of the retained P1 carrier and level, not observed ocean continuity. The100m cap requires unmodeled vertical exchange to infer a full-column budget. Divergence-free curl increments preserve these existing cell residuals."}
    for branch in ["raw", "control"]:
        h = bed+np.asarray(data[f"coast_{branch}_level"], float)
        u = np.stack([np.asarray(data[f"coast_{branch}_u"], float), np.asarray(data[f"coast_{branch}_v"], float)], axis=-1)
        if np.min(h) < .1 or not np.isfinite(h).all() or not np.isfinite(u).all():
            raise ValueError("Invalid field support")
        # Direct Cartesian least-degree fits; no producer shape gradients.
        hc, uc = h[:, triangles], u[:, triangles]
        gh = np.einsum("cij,tcj->tci", inverse, hc[:, :, 1:]-hc[:, :, :1])
        gu = np.einsum("cij,tcjv->tciv", inverse, uc[:, :, 1:]-uc[:, :, :1])
        divergence = gu[:, :, 0, 0]+gu[:, :, 1, 1]
        hm, um = hc.mean(axis=2), uc.mean(axis=2)
        dh, du, dgh, dd = np.diff(hm, axis=0), np.diff(um, axis=0), np.diff(gh, axis=0), np.diff(divergence, axis=0)
        c0 = hm[:-1]*divergence[:-1]+np.sum(um[:-1]*gh[:-1], axis=-1)
        c1 = hm[:-1]*dd+dh*divergence[:-1]+np.sum(um[:-1]*dgh+du*gh[:-1], axis=-1)
        c2 = dh*dd+np.sum(du*dgh, axis=-1)
        flux = area[None, :]*3600*(c0+c1/2+c2/3)
        storage = area[None, :]*dh
        residual = (storage+flux)/area[None, :]/3600
        published = {name: [] for name in ["residual_m_s", "storage_m3", "outward_flux_m3"]}
        for path in sorted(args.audit.glob(branch+"-cells-*.npz")):
            with np.load(path) as z:
                for name, parts in published.items():
                    parts.append(z[name])
        error = {}
        for name, calculated in [("residual_m_s", residual), ("storage_m3", storage), ("outward_flux_m3", flux)]:
            old = np.concatenate(published[name])
            error[name] = float(np.max(abs(old-calculated)))
            np.testing.assert_allclose(calculated, old, rtol=1e-9, atol=1e-11 if name == "residual_m_s" else .01)
        rows = json.loads((args.audit/(branch+"-intervals.json")).read_text())
        maximum_boundary_error = 0.
        bh = bay_bed+np.asarray(data["bay_control_level"][:, data["bay_used"]], float)
        bu = np.stack([np.asarray(data["bay_control_u"][:, data["bay_used"]], float), np.asarray(data["bay_control_v"][:, data["bay_used"]], float)], axis=-1)
        for i, row in enumerate(rows):
            integrated = boundary_integral(h[i], h[i+1], u[i], u[i+1], edges, normals, 3600)
            donor_flux = boundary_integral(bh[i], bh[i+1], bu[i], bu[i+1], bay_edges, bay_normals, 3600)
            mismatch = integrated[kinds["join"]]+donor_flux
            check = {name+"_outflow_m3": float(integrated[mask].sum()) for name, mask in kinds.items()}
            check.update(land_absolute_edge_outflow_m3=float(abs(integrated[kinds["land"]]).sum()),
                         seam_signed_mismatch_m3=float(mismatch.sum()), seam_absolute_edge_mismatch_m3=float(abs(mismatch).sum()),
                         storage_change_m3=float(storage[i].sum()), residual_m3=float((storage[i]+flux[i]).sum()),
                         absolute_cell_residual_m3=float(abs(storage[i]+flux[i]).sum()))
            for name, value in check.items():
                e = abs(value-row[name])
                maximum_boundary_error = max(maximum_boundary_error, e)
                if e > .01:
                    raise ValueError(f"Boundary/storage ledger mismatch {branch}/{i}/{name}: {e}")
        rms = {name: float(np.sqrt(np.mean(np.sum(residual[:, mask]**2*area[mask], axis=1)/area[mask].sum())))
               for name, mask in masks.items()}
        for name, value in rms.items():
            if abs(value-results["branches"][branch]["masks"][name]["area_weighted_rms_m_s"]) > 1e-12:
                raise ValueError("Mask RMS mismatch")
        outcome["branches"][branch] = {"maximum_errors": error, "maximum_boundary_aggregate_error_m3": maximum_boundary_error,
                                        "area_weighted_rms_m_s": rms, "cell_interval_comparisons": int(residual.size)}
    outcome["same_raw_control_levels"] = bool(np.array_equal(data["coast_raw_level"], data["coast_control_level"]))
    (args.out/"results.json").write_text(json.dumps(outcome, indent=2, allow_nan=False)+"\n")
    print(json.dumps(outcome), flush=True)


if __name__ == "__main__":
    main()
