#!/usr/bin/env python3
"""32-vCPU Exhaustive Rolling-Origin Validation Audit for Issue #236 / #267:
Velocity Anomaly Spin-Down in 2-14 Day Tidal-Wind-Outflow Extension (fvcom/extend.py).

Tests decay timescales tau_u in {0, 6, 12, 18, 24, 36, 48, 72, inf} hours
(where inf = current static 72-hour non-tidal velocity anomaly hold, and 12 h =
the declared Csanady 1982 slab friction memory_h in bay.toml and coast.toml)
across BOTH:
  1. Coastal reach (1,507+ active HF-radar cells, 336 hours)
  2. Bay / Near-Gate reach (420 Bay-owned cells inside & outside Golden Gate, 336 hours)

Strict split:
  - Early rolling origins vs Late held-out rolling origins
  - Lead brackets: 1-24h, 25-48h, 49-72h (Day 3), 73-120h (Days 4-5),
    121-168h (Days 6-7), 169-216h (Days 8-9)
  - Full cell-by-cell win/loss share and worst-cell harm disclosure across 6 subregions.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
import io
import json
import math
import os
from pathlib import Path
import tarfile
import time
import numpy as np

os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"

REPO = Path("/srv/fdmr-compute/fdmr")
OUT_DIR = Path("/srv/fdmr-compute/research/extension-velocity-decay-20261208a")

# Schureman (1958) speeds (deg / solar hour) resolvable on short causal pre-origin windows
CONSTITUENTS = (
    ("M2", 28.9841042),
    ("K1", 15.0410686),
    ("S2", 30.0000000),
    ("O1", 13.9430356),
    ("M4", 57.9682084),
)
TAUS_H = (0.0, 6.0, 12.0, 18.0, 24.0, 36.0, 48.0, 72.0, float("inf"))
BLEND_H = 6.0
ANOMALY_H = 72


def load_datasets():
    ev_c = REPO / "tools/validation/coastal_current_contest/evidence"
    locs, times = None, None
    obs_chunks = {}
    for t_path in sorted(ev_c.glob("matched-evidence-0*.tar.gz")):
        with tarfile.open(t_path, "r:gz") as tar:
            for m in tar.getmembers():
                if not m.isfile():
                    continue
                if m.name == "controls/shared/locations.npz":
                    z = np.load(io.BytesIO(tar.extractfile(m).read()))
                    locs = {k: z[k] for k in z.files}
                elif m.name == "controls/restored-pairs/times.npz":
                    z = np.load(io.BytesIO(tar.extractfile(m).read()))
                    times = z["t"]
                elif m.name.startswith("controls/restored-pairs/observations-") and m.name.endswith(".npz"):
                    z = np.load(io.BytesIO(tar.extractfile(m).read()))
                    obs_chunks[m.name] = {k: z[k] for k in z.files}

    n_t = len(times)
    n_c = len(locs["lon"])
    c_obs = np.full((n_t, n_c), np.nan + 1j * np.nan, dtype=np.complex128)
    for k in sorted(obs_chunks):
        ch = obs_chunks[k]
        c_obs[ch["row"], ch["col"]] = ch["observation"]

    c_active = np.flatnonzero(np.isfinite(c_obs).mean(axis=0) >= 0.45)

    ev_b = REPO / "tools/validation/bay_nearshore_current_contest/evidence"
    b_chunks = {}
    b_geom, b_own = None, None
    for t_path in sorted(ev_b.glob("bay-controls-*.tar.gz")):
        with tarfile.open(t_path, "r:gz") as tar:
            for m in tar.getmembers():
                if not m.isfile():
                    continue
                if m.name == "geometry.npz":
                    z = np.load(io.BytesIO(tar.extractfile(m).read()))
                    b_geom = {k: z[k] for k in z.files}
                elif m.name == "ownership.npz":
                    z = np.load(io.BytesIO(tar.extractfile(m).read()))
                    b_own = {k: z[k] for k in z.files}
                elif m.name.startswith("pairs/hours-") and m.name.endswith(".npz"):
                    z = np.load(io.BytesIO(tar.extractfile(m).read()))
                    b_chunks[m.name] = {k: z[k] for k in z.files}

    b_ord = [b_chunks[k] for k in sorted(b_chunks)]
    b_obs = np.concatenate([c["observation"] for c in b_ord], axis=0)
    b_mask = np.concatenate([c["mask"] for c in b_ord], axis=0)
    b_obs = np.where(b_mask, b_obs, np.nan + 1j * np.nan)
    b_ids = np.flatnonzero(b_own["bay_triangle"] >= 0)
    b_lon = b_own["lon"][b_ids]
    b_lat = b_own["lat"][b_ids]
    b_inside = b_geom["bay_inside_gate"][b_own["bay_triangle"][b_ids]]
    b_active = np.flatnonzero(np.isfinite(b_obs).mean(axis=0) >= 0.45)

    return {
        "times": times,
        "coast": {
            "lon": locs["lon"][c_active],
            "lat": locs["lat"][c_active],
            "obs": c_obs[:, c_active],
            "inside": np.zeros(len(c_active), dtype=bool),
        },
        "bay": {
            "lon": b_lon[b_active],
            "lat": b_lat[b_active],
            "obs": b_obs[:, b_active],
            "inside": b_inside[b_active],
        },
    }


def design_harmonic(h: np.ndarray, n_harm: int) -> np.ndarray:
    cols = [np.ones_like(h)]
    for _, spd in CONSTITUENTS[:n_harm]:
        w = np.radians(spd) * h
        cols.extend([np.cos(w), np.sin(w)])
    return np.column_stack(cols)


def classify_subregion(domain: str, lon: float, lat: float, inside: bool) -> str:
    if domain == "bay":
        if inside:
            return "Bay_Inside_Gate"
        if lat >= 37.80 and lon >= -122.58:
            return "Marin_Bonita_Nearshore"
        return "SF_Bar_Outer_Gate"
    if -122.66 <= lon <= -122.47 and 37.70 <= lat <= 37.86:
        return "Coast_Outer_Bar"
    if lon < -122.85:
        return "Farallon_Outer_Shelf"
    if lat >= 37.82:
        return "Northern_Shelf_Reyes"
    return "Southern_Shelf_Montara"


def evaluate_origin_worker(task: dict) -> dict:
    domain = task["domain"]
    origin_idx = task["origin_idx"]
    times = task["times"]
    obs = task["obs"]  # (T, N) complex
    lon = task["lon"]
    lat = task["lat"]
    inside = task["inside"]

    h_all = (times.astype(float) - float(times[0])) / 3600.0
    # Strictly causal pre-origin fit window: [0 .. origin_idx]
    train_slice = slice(0, origin_idx + 1)
    h_tr = h_all[train_slice]
    span_h = float(h_tr[-1] - h_tr[0])
    # Use S2 only if span >= 144 h, else M2, K1, O1, M4
    if span_h >= 168.0:
        harm_idx = (0, 1, 2, 3, 4)
    else:
        harm_idx = (0, 1, 3, 4)

    def build_x(h_vec: np.ndarray) -> np.ndarray:
        cols = [np.ones_like(h_vec)]
        for ci in harm_idx:
            w = np.radians(CONSTITUENTS[ci][1]) * h_vec
            cols.extend([np.cos(w), np.sin(w)])
        return np.column_stack(cols)

    x_tr = build_x(h_tr)
    max_lead = min(216, len(times) - 1 - origin_idx)
    if max_lead < 24:
        return {"empty": True}

    fut_idx = np.arange(origin_idx + 1, origin_idx + 1 + max_lead)
    leads_h = (times[fut_idx].astype(float) - float(times[origin_idx])) / 3600.0
    x_all = build_x(np.concatenate([[h_all[origin_idx]], h_all[fut_idx]]))

    # Recent 72-h window for extend.anomaly
    rec_start = max(0, origin_idx - ANOMALY_H + 1)
    rec_idx = np.arange(rec_start, origin_idx + 1)
    x_rec = build_x(h_all[rec_idx])

    n_cells = obs.shape[1]
    n_taus = len(TAUS_H)
    brackets = (
        ("lead_001_024h", 1.0, 24.0),
        ("lead_025_048h", 25.0, 48.0),
        ("lead_049_072h", 49.0, 72.0),
        ("lead_073_120h", 73.0, 120.0),
        ("lead_121_168h", 121.0, 168.0),
        ("lead_169_216h", 169.0, 216.0),
    )

    # Accumulators: per tau, per bracket: sum_sq_err, count; plus per-cell Days 3-9 (lead >= 49h) sum_sq_err & count
    b_sq = np.zeros((n_taus, len(brackets)), dtype=np.float64)
    b_cnt = np.zeros((n_taus, len(brackets)), dtype=np.int64)
    cell_d39_sq = np.zeros((n_taus, n_cells), dtype=np.float64)
    cell_d39_cnt = np.zeros(n_cells, dtype=np.int64)

    w_join = np.clip(1.0 - leads_h / BLEND_H, 0.0, 1.0)
    hours_after_all = np.concatenate([[0.0], leads_h])

    decay_curves = []
    for tau in TAUS_H:
        if tau == 0.0:
            d = np.zeros_like(hours_after_all)
            d[0] = 0.0
        elif math.isinf(tau):
            d = np.ones_like(hours_after_all)
        else:
            d = np.exp(-hours_after_all / tau)
        decay_curves.append(d)

    for j in range(n_cells):
        y_tr = obs[train_slice, j]
        ok_tr = np.isfinite(y_tr)
        if ok_tr.sum() < 48:
            continue
        # Ridge-stabilized causal harmonic fit on real and imag components
        x_ok = x_tr[ok_tr]
        xtx = x_ok.T @ x_ok + 1e-4 * np.eye(x_ok.shape[1])
        cr = np.linalg.solve(xtx, x_ok.T @ y_tr[ok_tr].real)
        ci = np.linalg.solve(xtx, x_ok.T @ y_tr[ok_tr].imag)

        pred_base = (x_all @ cr) + 1j * (x_all @ ci)
        y_rec = obs[rec_idx, j]
        ok_rec = np.isfinite(y_rec)
        if ok_rec.sum() < 12:
            continue
        pred_rec = (x_rec[ok_rec] @ cr) + 1j * (x_rec[ok_rec] @ ci)
        off = complex(np.mean(y_rec[ok_rec] - pred_rec))

        # Last observed state at or within 3h before origin for join
        last_val = obs[origin_idx, j]
        if not np.isfinite(last_val):
            recent_valid = np.flatnonzero(ok_rec)
            last_val = y_rec[recent_valid[-1]]

        y_fut = obs[fut_idx, j]
        ok_fut = np.isfinite(y_fut)
        if not ok_fut.any():
            continue

        d39_mask = ok_fut & (leads_h >= 49.0)
        d39_n = int(d39_mask.sum())
        if d39_n > 0:
            cell_d39_cnt[j] += d39_n

        for ti, d_curve in enumerate(decay_curves):
            p_all = pred_base + off * d_curve
            joined = p_all[1:] + w_join * (last_val - p_all[0])
            err2 = np.abs(joined - y_fut) ** 2

            for bi, (_, lo, hi) in enumerate(brackets):
                bm = ok_fut & (leads_h >= lo) & (leads_h <= hi)
                if bm.any():
                    b_sq[ti, bi] += float(np.sum(err2[bm]))
                    b_cnt[ti, bi] += int(bm.sum())

            if d39_n > 0:
                cell_d39_sq[ti, j] += float(np.sum(err2[d39_mask]))

    return {
        "empty": False,
        "domain": domain,
        "origin_idx": origin_idx,
        "b_sq": b_sq,
        "b_cnt": b_cnt,
        "cell_d39_sq": cell_d39_sq,
        "cell_d39_cnt": cell_d39_cnt,
        "subregions": [classify_subregion(domain, float(lon[j]), float(lat[j]), bool(inside[j])) for j in range(n_cells)],
    }


def main():
    t0 = time.time()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = load_datasets()
    times = data["times"]

    # Rolling origins every 6 hours starting at hour 96 (4 days causal pre-origin history) through hour 264
    origins = list(range(96, len(times) - 48, 6))
    mid_origin = origins[len(origins) // 2]

    tasks = []
    for domain in ("coast", "bay"):
        d = data[domain]
        for oi in origins:
            tasks.append({
                "domain": domain,
                "origin_idx": oi,
                "times": times,
                "obs": d["obs"],
                "lon": d["lon"],
                "lat": d["lat"],
                "inside": d["inside"],
            })

    print(f"Running {len(tasks)} domain-origin rolling hindcast audits across 28 workers...", flush=True)
    with ProcessPoolExecutor(max_workers=28) as ex:
        results = [r for r in ex.map(evaluate_origin_worker, tasks) if not r.get("empty")]

    brackets = ("lead_001_024h", "lead_025_048h", "lead_049_072h", "lead_073_120h", "lead_121_168h", "lead_169_216h")
    tau_labels = [f"tau_{int(t)}h" if not math.isinf(t) else "static_hold_inf" for t in TAUS_H]

    report = {
        "elapsed_s": round(time.time() - t0, 2),
        "n_origins": len(origins),
        "design_origins_idx": [o for o in origins if o < mid_origin],
        "holdout_origins_idx": [o for o in origins if o >= mid_origin],
        "taus_h": [None if math.isinf(t) else t for t in TAUS_H],
        "domains": {},
    }

    for domain in ("coast", "bay"):
        dom_res = [r for r in results if r["domain"] == domain]
        n_cells = len(data[domain]["lon"])
        subregs = dom_res[0]["subregions"]

        dom_out = {"n_active_cells": n_cells, "cohorts": {}, "subregion_holdout_d39": {}}
        for cohort_name, pred_fn in (
            ("design_origins", lambda r: r["origin_idx"] < mid_origin),
            ("holdout_origins", lambda r: r["origin_idx"] >= mid_origin),
            ("all_origins", lambda r: True),
        ):
            sub = [r for r in dom_res if pred_fn(r)]
            b_sq = sum(r["b_sq"] for r in sub)
            b_cnt = sum(r["b_cnt"] for r in sub)
            c_sq = sum(r["cell_d39_sq"] for r in sub)
            c_cnt = sum(r["cell_d39_cnt"] for r in sub)

            table = {}
            base_idx = len(TAUS_H) - 1  # static_hold_inf
            valid_cells = c_cnt >= 24
            rmse_base_cells = np.sqrt(c_sq[base_idx, valid_cells] / c_cnt[valid_cells])

            for ti, t_lbl in enumerate(tau_labels):
                row = {}
                for bi, b_name in enumerate(brackets):
                    rmse = math.sqrt(b_sq[ti, bi] / b_cnt[ti, bi]) if b_cnt[ti, bi] > 0 else float("nan")
                    row[b_name] = {"rmse_ms": round(rmse, 5), "pairs": int(b_cnt[ti, bi])}
                # Overall Days 3-9 (lead >= 49h)
                d39_sq = float(np.sum(b_sq[ti, 2:]))
                d39_n = int(np.sum(b_cnt[ti, 2:]))
                d39_rmse = math.sqrt(d39_sq / d39_n) if d39_n > 0 else float("nan")
                base_d39_rmse = math.sqrt(float(np.sum(b_sq[base_idx, 2:])) / d39_n) if d39_n > 0 else float("nan")
                rmse_tau_cells = np.sqrt(c_sq[ti, valid_cells] / c_cnt[valid_cells])
                diff_cells = rmse_tau_cells - rmse_base_cells  # negative = improvement over static hold

                row["days_3_to_9_total"] = {
                    "rmse_ms": round(d39_rmse, 5),
                    "skill_gain_pct_vs_static": round(100.0 * (base_d39_rmse - d39_rmse) / base_d39_rmse, 2),
                    "pairs": d39_n,
                    "cells_improved": int(np.sum(diff_cells < -1e-6)),
                    "cells_harmed": int(np.sum(diff_cells > 1e-6)),
                    "cells_total": int(np.sum(valid_cells)),
                    "win_share_pct": round(100.0 * float(np.mean(diff_cells < -1e-6)), 2),
                    "worst_cell_harm_ms": round(float(np.max(diff_cells)), 5) if len(diff_cells) else 0.0,
                    "best_cell_gain_ms": round(float(np.min(diff_cells)), 5) if len(diff_cells) else 0.0,
                }
                table[t_lbl] = row
            dom_out["cohorts"][cohort_name] = table

            if cohort_name == "holdout_origins":
                for sr in sorted(set(subregs)):
                    sr_mask = np.array([s == sr for s in subregs]) & (c_cnt >= 24)
                    if not sr_mask.any():
                        continue
                    sr_table = {}
                    base_sr_rmse = math.sqrt(float(np.sum(c_sq[base_idx, sr_mask])) / float(np.sum(c_cnt[sr_mask])))
                    base_sr_cells = np.sqrt(c_sq[base_idx, sr_mask] / c_cnt[sr_mask])
                    for ti, t_lbl in enumerate(tau_labels):
                        sr_rmse = math.sqrt(float(np.sum(c_sq[ti, sr_mask])) / float(np.sum(c_cnt[sr_mask])))
                        tau_sr_cells = np.sqrt(c_sq[ti, sr_mask] / c_cnt[sr_mask])
                        d_sr = tau_sr_cells - base_sr_cells
                        sr_table[t_lbl] = {
                            "rmse_ms": round(sr_rmse, 5),
                            "gain_pct": round(100.0 * (base_sr_rmse - sr_rmse) / base_sr_rmse, 2),
                            "cells": int(np.sum(sr_mask)),
                            "cells_improved": int(np.sum(d_sr < -1e-6)),
                            "cells_harmed": int(np.sum(d_sr > 1e-6)),
                            "worst_harm_ms": round(float(np.max(d_sr)), 5),
                        }
                    dom_out["subregion_holdout_d39"][sr] = sr_table

        report["domains"][domain] = dom_out

    out_file = OUT_DIR / "summary.json"
    out_file.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"DONE in {report['elapsed_s']}s -> {out_file}", flush=True)


if __name__ == "__main__":
    main()
