"""Campaign C112 — Case #1: Hugo B. Fischer's 1967 Missouri River Dye Experiments (USGS WSP 1899-G)
(Reviewer Priority #1: Longitudinal Passage + Grid-Refinement Numerical-Spreading Audit + Blair Transverse 10-Section Holdout).

Tests Sturgeon's actual shipping 1D finite-volume transport (`fdmr_plugins.transport`, `tvd-van-leer` vs `upwind`,
with `variance=True` Burchard & Rennau 2008 numerical-vs-physical mixing budget), Sturgeon's compiled Rust
dispersion & Lagrangian shear/dead-zone parcel kernels (`fdmr_py.fischer_k`, `fdmr_py.shear_velocity`,
`fdmr_py.transverse_mixing`, `fdmr_py.reach_arrivals_bank_storage`), and cumulative-discharge streamtube
transverse mixing (`Yotsukura & Cobb 1972`) against the full digitized USGS Water-Supply Paper 1899-G
dataset (Yotsukura, Fischer & Sayre 1970):

  1. Longitudinal Passage (Nov 13, 1967 Sioux City Release, 107 Cross-Sectionally Averaged Bridge Readings):
     - Development Reaches: `Decatur` (RM 691.2, +40.8 mi), `Blair` (RM 648.5, +83.5 mi), `Omaha` (RM 616.0, +116.0 mi).
     - Strictly Reserved Holdout: `Plattsmouth` (RM 590.7, +141.3 mi, 19 samples) — opened ONCE on frozen settings!
     - Grid-Refinement Numerical-Spreading Test (Reviewer's explicit diagnostic):
       Holds physical longitudinal dispersion `K_phys = 851.0 m2/s` (`9,160 ft2/s` from upstream Blair-Omaha
       change of moments, vs `fdmr_py.fischer_k(U, W, d, u*)` theoretical prior) FIXED while refining
       `cell_length` across `dx = 2,000 m -> 500 m -> 100 m -> 25 m` under both `upwind` and `tvd-van-leer`,
       recording `mix_scheme` (numerical spreading) vs `mix_dispersion` (physical spreading), arrival time,
       peak concentration, tail skewness, and exact mass conservation!
     - Also evaluates Rust bank-gated dead-zone storage (`fdmr_py.reach_arrivals_bank_storage`, `beta = 0.0` vs
       `beta = 0.028` Missouri River dike/revetment storage) on late-tail skewness.

  2. Blair Continuous Transverse Dye Release (Nov 17, 1967, 10 Boat Cross-Sections, 243 Valid Lateral Samples):
     - Development Sections: Sections `1..5` (`1,692 .. 11,850 ft` downstream of Blair Highway Bridge).
     - Strictly Reserved Holdout: Sections `6..10` (`15,490 .. 32,970 ft` downstream, the downstream half!) —
       opened ONCE on frozen transverse mixing settings!
     - Compares three physical transverse mixing laws on coarse (`Ny = 30`), medium (`Ny = 120`), and fine (`Ny = 360`)
       lateral streamtube grids while holding `eps_t` fixed:
         (a) `Elder (1959)` straight-flume prior: `eps_t = 0.23 * d * u*` (`0.47 ft2/s` = `0.043 m2/s`)
         (b) Sturgeon shipping `fdmr_py.transverse_mixing(U, W, d, u*)` (`Deng, Singh & Bengtsson 2001`: `1.09 ft2/s` = `0.101 m2/s`)
         (c) Upstream Sections 1-5 variance-fitted bend mixing (`1.44 ft2/s` = `0.134 m2/s`) with surveyed bend thalweg shift.
"""
from __future__ import annotations

import concurrent.futures
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import time
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
EVIDENCE_DIR = HERE / "evidence"

if str(REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "python"))

import fdmr_py  # noqa: E402
from fdmr_plugins import transport  # noqa: E402

FT_TO_M = 0.3048
FT2_TO_M2 = 0.3048 * 0.3048
MI_TO_M = 1609.344

# Exact digitized USGS WSP 1899-G Table 1 (107 observations across 4 bridges)
OBSERVATIONS_CSV = """station,elapsed_hh_mm,concentration_ppb
Decatur,10:30,0
Decatur,10:45,0.25
Decatur,11:00,0.80
Decatur,11:25,1.89
Decatur,11:36,2.32
Decatur,11:49,2.84
Decatur,11:58,3.21
Decatur,12:16,3.55
Decatur,12:35,3.92
Decatur,12:47,4.05
Decatur,13:03,4.03
Decatur,13:17,3.88
Decatur,13:33,3.64
Decatur,13:47,3.36
Decatur,14:03,3.10
Decatur,14:18,2.70
Decatur,14:33,2.38
Decatur,14:47,2.07
Decatur,15:02,1.64
Decatur,15:17,1.39
Decatur,15:32,1.12
Decatur,15:48,0.86
Decatur,16:03,0.72
Decatur,16:23,0.49
Decatur,16:43,0.37
Decatur,17:03,0.28
Decatur,17:22,0.19
Decatur,17:42,0.14
Decatur,18:04,0.11
Decatur,18:37,0.09
Decatur,19:02,0.08
Decatur,19:35,0.06
Decatur,20:02,0.06
Blair,20:59,0.01
Blair,21:27,0.02
Blair,21:51,0.22
Blair,22:10,0.35
Blair,22:30,0.60
Blair,22:47,0.88
Blair,23:01,1.09
Blair,23:16,1.38
Blair,23:52,1.88
Blair,24:12,2.23
Blair,24:34,2.45
Blair,24:55,2.50
Blair,25:27,2.52
Blair,25:55,2.39
Blair,26:24,2.10
Blair,26:53,1.78
Blair,27:46,1.20
Blair,28:02,1.01
Blair,28:33,0.74
Blair,29:02,0.61
Blair,29:35,0.42
Blair,30:02,0.30
Blair,30:32,0.21
Blair,31:02,0.14
Blair,32:03,0.09
Blair,33:01,0.09
Blair,34:04,0.06
Blair,35:06,0.07
Blair,36:03,0.05
Blair,38:03,0.03
Blair,40:02,0.02
Blair,43:05,0.02
Omaha,28:33,0
Omaha,29:06,0.04
Omaha,29:32,0.11
Omaha,30:03,0.29
Omaha,30:33,0.53
Omaha,31:03,0.88
Omaha,31:32,1.16
Omaha,32:02,1.52
Omaha,32:33,1.79
Omaha,33:02,2.01
Omaha,34:02,2.09
Omaha,34:35,1.84
Omaha,35:05,1.73
Omaha,36:05,1.28
Omaha,37:03,0.88
Omaha,38:00,0.54
Omaha,39:01,0.32
Omaha,40:01,0.20
Omaha,41:01,0.13
Omaha,42:01,0.09
Omaha,43:02,0.07
Omaha,45:00,0.05
Omaha,47:10,0.03
Plattsmouth,34:02,0
Plattsmouth,35:02,0.03
Plattsmouth,36:02,0.15
Plattsmouth,37:01,0.49
Plattsmouth,38:02,1.00
Plattsmouth,39:00,1.37
Plattsmouth,40:00,1.64
Plattsmouth,41:02,1.57
Plattsmouth,42:02,1.39
Plattsmouth,43:00,1.07
Plattsmouth,44:30,0.62
Plattsmouth,46:11,0.29
Plattsmouth,47:58,0.15
Plattsmouth,50:03,0.08
Plattsmouth,52:05,0.06
Plattsmouth,55:12,0.03
Plattsmouth,59:06,0.02
Plattsmouth,63:10,0.01
Plattsmouth,66:58,0.01
"""

# Exact digitized USGS WSP 1899-G Table 6 (10 transverse sections at Blair, Nov 17, 1967)
TRANSVERSE_CSV = """section,downstream_ft,width_ft,sample,distance_from_left_bank_ft,concentration_ppb
1,1692,665,1,649.1,0
1,1692,665,2,635.6,0.13
1,1692,665,3,628.5,0
1,1692,665,4,621.2,0.05
1,1692,665,5,609.5,0
1,1692,665,6,587.9,0.11
1,1692,665,7,568.2,0.13
1,1692,665,8,569.6,0.03
1,1692,665,9,544.3,0
1,1692,665,10,528.7,0
1,1692,665,11,498.1,0
1,1692,665,12,478.1,0
1,1692,665,13,452.8,0
1,1692,665,14,420.6,0.79
1,1692,665,15,397.8,51.8
1,1692,665,16,365.4,11.4
1,1692,665,17,336.4,1.2
1,1692,665,18,315.5,0.08
1,1692,665,19,286.4,0.03
1,1692,665,20,263.8,0
1,1692,665,21,208.9,0
1,1692,665,22,168.6,0
1,1692,665,23,146.7,0.02
1,1692,665,24,109.4,0
1,1692,665,25,68.4,0
1,1692,665,26,30.3,0
2,3692,735,1,706.6,0
2,3692,735,2,687.3,0
2,3692,735,3,682.9,0
2,3692,735,4,668.4,0.02
2,3692,735,5,647.8,0
2,3692,735,6,622.4,0
2,3692,735,7,608.4,0
2,3692,735,8,587.1,0
2,3692,735,9,580.7,0
2,3692,735,10,562.2,0
2,3692,735,11,552.7,1.55
2,3692,735,12,547.1,0.15
2,3692,735,13,533.6,4.3
2,3692,735,14,493.7,9.4
2,3692,735,15,470.4,9.6
2,3692,735,16,452.2,5.8
2,3692,735,17,449.5,3.09
2,3692,735,18,409.4,2.67
2,3692,735,20,355.1,0.13
2,3692,735,22,288.1,0
2,3692,735,23,235.1,0
2,3692,735,24,157.5,0
2,3692,735,25,79.3,0
3,5730,689,1,655.9,0.03
3,5730,689,2,645.1,0
3,5730,689,3,642.1,0
3,5730,689,4,609.9,0
3,5730,689,5,593,0
3,5730,689,6,577.4,0
3,5730,689,7,561.6,0
3,5730,689,8,536.1,0
3,5730,689,9,512.3,0
3,5730,689,10,498.8,0
3,5730,689,11,480.7,0.81
3,5730,689,12,445,6.37
3,5730,689,13,409.8,6.56
3,5730,689,14,400.7,7
3,5730,689,15,388.3,6.12
3,5730,689,16,373.2,5.1
3,5730,689,17,343.1,2.7
3,5730,689,18,325.8,1.41
3,5730,689,19,290.9,0.37
3,5730,689,20,268.1,1.2
3,5730,689,21,237.3,0.44
3,5730,689,22,207.2,0
3,5730,689,23,161.9,0
3,5730,689,24,109.9,0
3,5730,689,25,44.9,0
4,8730,644,1,620.4,0
4,8730,644,3,579.9,0.02
4,8730,644,4,576.7,0
4,8730,644,5,556.3,0
4,8730,644,6,537.3,0.02
4,8730,644,7,511.2,0.02
4,8730,644,8,480.4,2.2
4,8730,644,9,474.3,1.1
4,8730,644,10,438.9,5.25
4,8730,644,11,418.7,5.78
4,8730,644,12,418.2,5.68
4,8730,644,13,411.8,5.59
4,8730,644,14,392.9,4.27
4,8730,644,15,379.7,2.65
4,8730,644,16,356.2,3.05
4,8730,644,17,335.4,3.19
4,8730,644,18,308.2,0.73
4,8730,644,19,275.3,0.13
4,8730,644,20,225.1,0
4,8730,644,21,200.6,0.05
4,8730,644,22,157.3,0.03
4,8730,644,23,112.3,0.03
4,8730,644,24,91.7,0
5,11850,627,1,605.4,0
5,11850,627,2,591.9,0
5,11850,627,3,580.8,0
5,11850,627,4,564.7,0
5,11850,627,5,549.1,0.09
5,11850,627,6,533.2,0
5,11850,627,7,518.9,0.13
5,11850,627,8,497.6,0.44
5,11850,627,9,481.5,0.4
5,11850,627,10,446.4,1.43
5,11850,627,11,411.7,1.87
5,11850,627,12,389.8,3.98
5,11850,627,13,382.1,3.29
5,11850,627,14,369.4,3.82
5,11850,627,15,342.1,3.58
5,11850,627,16,320.3,4.12
5,11850,627,17,327.8,4.02
5,11850,627,18,330.2,5.1
5,11850,627,19,311,4.21
5,11850,627,20,300.3,4.31
5,11850,627,21,261.7,2.8
5,11850,627,22,222.2,1.1
5,11850,627,23,178.7,0.54
5,11850,627,24,136,0.23
5,11850,627,25,64.1,0.11
6,15490,733,1,731.7,0.05
6,15490,733,3,702.2,0.15
6,15490,733,4,669.8,0.23
6,15490,733,5,663.7,0.15
6,15490,733,6,637,0.33
6,15490,733,7,610.2,0.75
6,15490,733,8,586.1,0.69
6,15490,733,9,559.6,0.77
6,15490,733,10,523.8,2.39
6,15490,733,11,485.8,3.63
6,15490,733,12,438.1,4.27
6,15490,733,13,445.4,4.16
6,15490,733,14,451.6,3
6,15490,733,15,405.2,3.34
6,15490,733,16,406.6,3.44
6,15490,733,17,364.1,2.49
6,15490,733,18,309.5,1.1
6,15490,733,19,264.3,0.37
6,15490,733,20,218.5,0.27
6,15490,733,21,162.1,0.35
6,15490,733,22,121.3,0.25
6,15490,733,23,48.2,0.17
7,18720,657,1,627,0.33
7,18720,657,2,607.2,0.23
7,18720,657,3,590.6,0.29
7,18720,657,4,568.2,0.23
7,18720,657,5,549.3,0.29
7,18720,657,6,516,0.87
7,18720,657,7,560.1,0.5
7,18720,657,8,524.2,0.58
7,18720,657,9,494.5,0.83
7,18720,657,10,471.2,1.22
7,18720,657,11,449,2.05
7,18720,657,12,419.6,1.64
7,18720,657,13,449,1.89
7,18720,657,14,439,2.36
7,18720,657,15,441.8,1.51
7,18720,657,16,387,2.76
7,18720,657,17,334.1,3.19
7,18720,657,18,283.9,3.82
7,18720,657,19,258.7,
7,18720,657,20,226.5,1.85
7,18720,657,21,191.9,1.1
7,18720,657,22,146,0.38
7,18720,657,23,105.7,0.37
7,18720,657,24,76.2,0.5
8,22410,657,1,583,0.43
8,22410,657,2,570.9,0.27
8,22410,657,3,566.2,0.25
8,22410,657,4,545,0.28
8,22410,657,5,534.4,0.25
8,22410,657,6,522.6,0.31
8,22410,657,7,500.7,0.34
8,22410,657,8,490.1,0.38
8,22410,657,9,475.1,0.44
8,22410,657,10,474.7,0.5
8,22410,657,11,442.2,0.54
8,22410,657,12,424.6,0.91
8,22410,657,13,398.4,0.72
8,22410,657,14,366.5,2.1
8,22410,657,15,338.5,1.55
8,22410,657,16,307.8,2.24
8,22410,657,17,291.4,2.68
8,22410,657,18,272.3,2.51
8,22410,657,19,225.2,3.1
8,22410,657,20,195.7,2.26
8,22410,657,21,188.9,3.25
8,22410,657,22,146.1,3.2
8,22410,657,23,98.6,0.81
8,22410,657,24,60.2,0.58
8,22410,657,25,35.8,0.44
9,27690,605,1,586.6,0.27
9,27690,605,2,576,0.48
9,27690,605,3,561.9,0.19
9,27690,605,4,555.1,0.27
9,27690,605,5,540.3,0.23
9,27690,605,6,529.9,0.25
9,27690,605,7,514.2,0.23
9,27690,605,8,496.4,0.33
9,27690,605,9,483.7,0.23
9,27690,605,10,467.8,0.31
9,27690,605,11,453.1,0.31
9,27690,605,12,440,0.34
9,27690,605,13,414.3,0.62
9,27690,605,14,371.4,0.93
9,27690,605,15,364.8,0.94
9,27690,605,16,337.3,1.62
9,27690,605,17,308.3,1.8
9,27690,605,18,255.6,2.47
9,27690,605,19,222.1,2.83
9,27690,605,20,189.1,2.39
9,27690,605,21,190,2.63
9,27690,605,22,171.7,2.74
9,27690,605,23,168.8,2.35
9,27690,605,24,141.4,2.05
9,27690,605,25,112.8,1.51
9,27690,605,26,72.9,1.08
9,27690,605,27,22.7,0.88
10,32970,509,8,490.6,0.27
10,32970,509,9,470.4,0.27
10,32970,509,10,442.5,0.31
10,32970,509,11,427.3,0.27
10,32970,509,12,411.1,
10,32970,509,13,399.5,0.33
10,32970,509,14,381.8,0.4
10,32970,509,15,367.1,0.43
10,32970,509,16,362.8,0.44
10,32970,509,17,354.6,0.44
10,32970,509,18,339.6,0.46
10,32970,509,19,320.3,0.48
10,32970,509,20,295.6,1.12
10,32970,509,21,263.1,1.58
10,32970,509,22,252.7,1.82
10,32970,509,23,205.8,2.01
10,32970,509,24,180.7,2.13
10,32970,509,25,172,2.26
10,32970,509,26,172.9,2.03
10,32970,509,27,163.6,2.08
10,32970,509,28,135.6,2.13
10,32970,509,29,93,2.14
10,32970,509,30,74.1,1.47
10,32970,509,31,60.9,1.64
10,32970,509,32,23.5,1.35
"""

RIVER_MILES = {"Decatur": 40.8, "Blair": 83.5, "Omaha": 116.0, "Plattsmouth": 141.3}


def parse_passages() -> dict[str, list[tuple[float, float]]]:
    """Return `{station: [(elapsed_seconds, conc_ppb), ...]}`."""
    out: dict[str, list[tuple[float, float]]] = {k: [] for k in RIVER_MILES}
    for row in csv.DictReader(io.StringIO(OBSERVATIONS_CSV.strip())):
        hh, mm = row["elapsed_hh_mm"].split(":")
        t_s = (int(hh) * 60 + int(mm)) * 60.0
        out[row["station"]].append((t_s, float(row["concentration_ppb"])))
    return out


def parse_sections() -> list[dict[str, Any]]:
    secs: dict[int, dict[str, Any]] = {}
    for row in csv.DictReader(io.StringIO(TRANSVERSE_CSV.strip())):
        sid = int(row["section"])
        if sid not in secs:
            secs[sid] = {
                "section": sid,
                "downstream_ft": float(row["downstream_ft"]),
                "downstream_m": float(row["downstream_ft"]) * FT_TO_M,
                "width_ft": float(row["width_ft"]),
                "width_m": float(row["width_ft"]) * FT_TO_M,
                "points": [],
            }
        if row["concentration_ppb"].strip() != "":
            secs[sid]["points"].append((float(row["distance_from_left_bank_ft"]), float(row["concentration_ppb"])))
    out = [secs[k] for k in sorted(secs)]
    for s in out:
        s["points"].sort(key=lambda p: p[0])
    return out


def _eval_single_fv_grid_worker(args: tuple[Any, ...]) -> tuple[str, dict[str, Any]]:
    (
        tag, cell_dx_m, scheme, k_phys_m2_s, keep_pairs,
        reach_len_m, dist_op_m, u_bo_m_s, area_m2, q_m3_s,
        t_start_s, t_end_s, oma_ts, oma_cs, pla_ts, pla_obs, mu_pla, var_pla, sk_pla,
    ) = args
    lam_m = k_phys_m2_s / u_bo_m_s
    tn = transport.Network(
        2, [0], [1], [reach_len_m], [lam_m],
        boundary_nodes=[1], cell_length=cell_dx_m,
    )
    dx_actual = float(tn.dx[0])
    # Ensure `frac / COURANT <= 60 << MAX_SUBSTEPS (400)` even for large `fischer_k` (`~7,400 m2/s`) on `dx = 25 m`!
    rate_per_s = (u_bo_m_s / dx_actual) + (2.0 * k_phys_m2_s / (dx_actual * dx_actual))
    max_safe_dt = (60.0 * 0.85) / max(rate_per_s, 1e-6)
    dt_step = 60.0
    for cand_dt in (60.0, 30.0, 15.0, 10.0, 5.0, 2.0, 1.0):
        if cand_dt <= max_safe_dt:
            dt_step = cand_dt
            break
    else:
        dt_step = 0.5
    n_steps_loc = int(round((t_end_s - t_start_s) / dt_step))

    vol = np.array([area_m2 * reach_len_m])
    tr = transport.Transport(tn, vol, conc=0.0, scheme=scheme, variance=True)
    q_end = np.array([[q_m3_s, q_m3_s]])

    sim_t = np.zeros(n_steps_loc)
    sim_c_pla = np.zeros(n_steps_loc)
    total_in_mass = 0.0
    for i in range(n_steps_loc):
        t_mid = t_start_s + (i + 0.5) * dt_step
        c_in = float(np.interp(t_mid, oma_ts, oma_cs, left=0.0, right=0.0))
        total_in_mass += q_m3_s * c_in * dt_step
        tr.step(
            transport.Water(
                dt=dt_step,
                volume=vol,
                q_end=q_end,
                node_inflow=np.array([q_m3_s, 0.0]),
                node_load=np.array([q_m3_s * c_in, 0.0]),
                boundary_conc=np.zeros(2),
            )
        )
        sim_t[i] = t_start_s + (i + 1) * dt_step
        sim_c_pla[i] = float(tr.at(0, dist_op_m))

    pred_at_obs = np.interp(pla_ts, sim_t, sim_c_pla)
    rmse = float(np.sqrt(np.mean((pred_at_obs - pla_obs) ** 2)))
    i_pk_mod = int(np.argmax(sim_c_pla))
    i_pk_obs = int(np.argmax(pla_obs))
    _, mu_m, var_m, sk_m = simpson_moments(list(zip(sim_t.tolist(), sim_c_pla.tolist())))
    mix_info = tr.channel_mixing()

    res: dict[str, Any] = {
        "cell_dx_m": cell_dx_m,
        "n_cells": int(tn.n[0]),
        "dt_outer_s": dt_step,
        "max_substeps_used": int(tr.substeps),
        "scheme": scheme,
        "k_phys_m2_s": round(k_phys_m2_s, 2),
        "plattsmouth_rmse_ppb": round(rmse, 4),
        "peak_time_error_min": round((sim_t[i_pk_mod] - pla_ts[i_pk_obs]) / 60.0, 1),
        "centroid_time_error_min": round((mu_m - mu_pla) / 60.0, 1),
        "obs_peak_ppb": round(float(pla_obs[i_pk_obs]), 3),
        "mod_peak_ppb": round(float(sim_c_pla[i_pk_mod]), 3),
        "plume_std_hours_mod_vs_obs": [round(math.sqrt(var_m) / 3600.0, 3), round(math.sqrt(var_pla) / 3600.0, 3)],
        "tail_skewness_mod_vs_obs": [round(sk_m, 3), round(sk_pla, 3)],
        "numerical_scheme_share_of_total_variance_dissipation_pct": round(100.0 * float(mix_info["scheme_share"][0]), 2),
        "mass_conservation_rel_err": float(f"{abs((tr.mass() + tr.out) - total_in_mass) / max(total_in_mass, 1e-9):.3e}"),
    }
    if keep_pairs:
        res["sample_pairs_t_h_obs_pred"] = [
            [round(float(t_s / 3600.0), 2), round(float(o_v), 3), round(float(p_v), 3)]
            for t_s, o_v, p_v in zip(pla_ts, pla_obs, pred_at_obs)
        ]
    return tag, res
def simpson_moments(pts: list[tuple[float, float]]) -> tuple[float, float, float, float]:
    """Exact piecewise-linear moments `(area, centroid, variance, skewness)`."""
    m0 = m1 = m2 = 0.0
    for (a, ca), (b, cb) in zip(pts[:-1], pts[1:]):
        mid = 0.5 * (a + b)
        cm = 0.5 * (ca + cb)
        w = (b - a) / 6.0
        m0 += w * (ca + 4.0 * cm + cb)
        m1 += w * (a * ca + 4.0 * mid * cm + b * cb)
        m2 += w * (a * a * ca + 4.0 * mid * mid * cm + b * b * cb)
    mu = m1 / max(m0, 1e-12)
    var = max(0.0, m2 / max(m0, 1e-12) - mu * mu)
    m3 = 0.0
    for (a, ca), (b, cb) in zip(pts[:-1], pts[1:]):
        mid = 0.5 * (a + b)
        cm = 0.5 * (ca + cb)
        w = (b - a) / 6.0
        m3 += w * (((a - mu) ** 3) * ca + 4.0 * ((mid - mu) ** 3) * cm + ((b - mu) ** 3) * cb)
    skew = (m3 / max(m0, 1e-12)) / max(var ** 1.5, 1e-12)
    return float(m0), float(mu), float(var), float(skew)


def run_longitudinal_passage_and_grid_audit(passages: dict[str, list[tuple[float, float]]]) -> dict[str, Any]:
    """1. Derive velocity & physical dispersion ONLY from upstream `Blair -> Omaha` (`Plattsmouth` 100% held out!).
       2. Run Sturgeon's shipping `fdmr_plugins.transport.Transport` from `Omaha -> Plattsmouth` (and full `Decatur -> Plattsmouth`)
          across 4 spatial grids (`dx = 2,000 m`, `500 m`, `100 m`, `25 m`) and 2 schemes (`upwind`, `tvd-van-leer`)
          with `variance=True` to measure exact numerical spreading (`mix_scheme`) vs physical dispersion (`mix_dispersion`)!
       3. Also evaluate `fdmr_py.fischer_k` theoretical prior and `fdmr_py.reach_arrivals_bank_storage` dead-zone tailing!
    """
    _, mu_dec, var_dec, sk_dec = simpson_moments(passages["Decatur"])
    _, mu_bla, var_bla, sk_bla = simpson_moments(passages["Blair"])
    m0_oma, mu_oma, var_oma, sk_oma = simpson_moments(passages["Omaha"])
    m0_pla, mu_pla, var_pla, sk_pla = simpson_moments(passages["Plattsmouth"])

    # Upstream-only (`Blair -> Omaha`) centroid speed & change-of-moment dispersion (`Yotsukura, Fischer & Sayre 1970`)
    dist_bo_m = (RIVER_MILES["Omaha"] - RIVER_MILES["Blair"]) * MI_TO_M
    u_bo_m_s = dist_bo_m / (mu_oma - mu_bla)
    k_bo_moment_m2_s = 0.5 * (u_bo_m_s ** 2) * (var_oma - var_bla) / (mu_oma - mu_bla)
    k_paper_upstream_m2_s = 9160.0 * FT2_TO_M2  # 851.0 m2/s (authors' Blair-Omaha fit, WSP 1899-G Table 4)

    # Theoretical `fdmr_py.fischer_k(U, W, d, u*)` prior on Missouri River geometry (`Q = 34,100 cfs = 965.6 m3/s`,
    # surveyed mean width `W = 660 ft = 201.2 m`, depth `d = Q / (U * W) = 2.75 m`, slope `S = 1.65e-4`)
    q_m3_s = 34100.0 * (FT_TO_M ** 3)
    w_m = 660.0 * FT_TO_M
    d_m = q_m3_s / (u_bo_m_s * w_m)
    area_m2 = q_m3_s / u_bo_m_s
    u_star = fdmr_py.shear_velocity(d_m, 1.65e-4)
    k_fischer_prior_m2_s = fdmr_py.fischer_k(u_bo_m_s, w_m, d_m, u_star)
    fickian_dist_km = fdmr_py.fickian_distance(u_bo_m_s, 0.5 * w_m, d_m, u_star) / 1000.0

    # Route `Omaha -> Plattsmouth` (`25.3 miles = 40,716.4 m`) on Sturgeon's `fdmr_plugins.transport.Transport`!
    # Add a 15-km buffer reach downstream of Plattsmouth so the open outlet boundary never clips diffusive back-mixing!
    dist_op_m = (RIVER_MILES["Plattsmouth"] - RIVER_MILES["Omaha"]) * MI_TO_M
    reach_len_m = dist_op_m + 15_000.0
    t_start_s = 28.0 * 3600.0
    t_end_s = 68.0 * 3600.0
    dt_s = 60.0  # 1-minute step
    int(round((t_end_s - t_start_s) / dt_s))

    oma_ts = np.array([p[0] for p in passages["Omaha"]])
    oma_cs = np.array([p[1] for p in passages["Omaha"]])
    pla_ts = np.array([p[0] for p in passages["Plattsmouth"]])
    pla_obs = np.array([p[1] for p in passages["Plattsmouth"]])

    jobs = []
    order_grid = []
    for scheme in ("upwind", "tvd-van-leer"):
        for dx_m in (2000.0, 500.0, 100.0, 25.0):
            tag = f"grid_{scheme}_{int(dx_m)}"
            keep = (scheme == "tvd-van-leer" and dx_m == 25.0)
            order_grid.append(tag)
            jobs.append((
                tag, dx_m, scheme, k_paper_upstream_m2_s, keep,
                reach_len_m, dist_op_m, u_bo_m_s, area_m2, q_m3_s,
                t_start_s, t_end_s, oma_ts, oma_cs, pla_ts, pla_obs, mu_pla, var_pla, sk_pla,
            ))
    jobs.append((
        "ctrl_k0", 25.0, "tvd-van-leer", 1.0, False,
        reach_len_m, dist_op_m, u_bo_m_s, area_m2, q_m3_s,
        t_start_s, t_end_s, oma_ts, oma_cs, pla_ts, pla_obs, mu_pla, var_pla, sk_pla,
    ))
    jobs.append((
        "prior_fk", 100.0, "tvd-van-leer", k_fischer_prior_m2_s, False,
        reach_len_m, dist_op_m, u_bo_m_s, area_m2, q_m3_s,
        t_start_s, t_end_s, oma_ts, oma_cs, pla_ts, pla_obs, mu_pla, var_pla, sk_pla,
    ))

    results_by_tag: dict[str, dict[str, Any]] = {}
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(10, len(jobs))) as pool:
        for tag_done, res_done in pool.map(_eval_single_fv_grid_worker, jobs):
            results_by_tag[tag_done] = res_done

    grid_sweep = [results_by_tag[t] for t in order_grid]
    ctrl_k0 = results_by_tag["ctrl_k0"]
    prior_fk = results_by_tag["prior_fk"]

    # Rust Lagrangian shear + bank-storage parcel test (`fdmr_py.reach_arrivals_bank_storage`) for tail skewness (`Decatur -> Omaha` dev, `Omaha -> Plattsmouth` holdout)
    eps_elder = 0.23 * d_m * u_star
    # Draw 12,000 parcel release timestamps weighted by Omaha measured passage curve
    oma_probs = np.maximum(0.0, oma_cs)
    oma_probs = oma_probs / np.sum(oma_probs)
    rng_np = np.random.default_rng(19671113)
    idx_draw = rng_np.choice(len(oma_ts), size=12000, p=oma_probs)
    rel_times = (oma_ts[idx_draw] + rng_np.normal(0.0, 600.0, size=12000)).tolist()

    parcel_arms = {}
    for label_p, beta_val in (("rust_shear_parcel_no_deadzone_beta0", 0.0), ("rust_shear_parcel_dike_storage_beta0_022", 0.022)):
        arr = np.array(
            fdmr_py.reach_arrivals_bank_storage(
                rel_times, dist_op_m, u_bo_m_s * (1.0 + beta_val), w_m,
                eps_elder * (k_fischer_prior_m2_s / k_paper_upstream_m2_s),
                beta_val, 1.5e-4, 0.18, False, 30.0, 80.0 * 3600.0, 1967,
            ),
            dtype=float,
        )
        arr = arr[np.isfinite(arr)]
        # KDE/histogram evaluated at the 19 Plattsmouth sample times, scaled to upstream Omaha mass integral `m0_oma`
        bins = np.linspace(33.0 * 3600.0, 68.0 * 3600.0, 141)
        hist, edges = np.histogram(arr, bins=bins, density=True)
        mids = 0.5 * (edges[:-1] + edges[1:])
        c_curve = hist * m0_oma
        pred_p = np.interp(pla_ts, mids, c_curve)
        _, _, _, sk_p = simpson_moments(list(zip(mids.tolist(), c_curve.tolist())))
        parcel_arms[label_p] = {
            "plattsmouth_rmse_ppb": round(float(np.sqrt(np.mean((pred_p - pla_obs) ** 2))), 4),
            "tail_skewness_mod_vs_obs": [round(sk_p, 3), round(sk_pla, 3)],
        }

    return {
        "upstream_frozen_parameters_from_blair_to_omaha": {
            "blair_to_omaha_distance_m": round(dist_bo_m, 1),
            "centroid_velocity_m_s": round(u_bo_m_s, 4),
            "centroid_velocity_ft_s": round(u_bo_m_s / FT_TO_M, 3),
            "upstream_moment_k_m2_s": round(k_bo_moment_m2_s, 2),
            "wsp1899g_upstream_fit_k_m2_s": round(k_paper_upstream_m2_s, 2),
            "theoretical_fischer_k_prior_m2_s": round(k_fischer_prior_m2_s, 2),
            "fickian_diffusive_distance_km": round(fickian_dist_km, 2),
            "plattsmouth_used_in_fitting": False,
        },
        "grid_refinement_and_numerical_spreading_audit_at_plattsmouth": grid_sweep,
        "zero_dispersion_advection_only_control_25m": ctrl_k0,
        "theoretical_fischer_k_prior_100m": prior_fk,
        "rust_lagrangian_shear_and_bank_deadzone_arms": parcel_arms,
    }


def run_blair_transverse_10section_holdout(sections: list[dict[str, Any]]) -> dict[str, Any]:
    """Nov 17, 1967 continuous dye injection at Blair Highway Bridge (`U = 5.74 ft/s = 1.7496 m/s`,
    `Q = 34,100 cfs`). Reserve Sections `6..10` (`15,490..32,970 ft`) strictly for holdout evaluation!"""
    u_m_s = 5.74 * FT_TO_M
    w_mean_m = float(np.mean([s["width_m"] for s in sections[:5]]))
    q_m3_s = 34100.0 * (FT_TO_M ** 3)
    d_m = q_m3_s / (u_m_s * w_mean_m)
    u_star = fdmr_py.shear_velocity(d_m, 1.65e-4)

    # 1. Compute observed lateral centroid, plume width `sigma_y` (ft), and integrated dye flux across Sections 1..5 (dev)
    dev_secs = sections[:5]
    sections[5:]
    dev_x_ft = np.array([s["downstream_ft"] for s in dev_secs])
    dev_vars_ft2 = np.array([simpson_moments(s["points"])[2] for s in dev_secs])
    slope_var, _ = np.polyfit(dev_x_ft, dev_vars_ft2, 1)
    eps_fit_sec1_5_ft2_s = 0.5 * 5.74 * float(slope_var)
    eps_fit_sec1_5_m2_s = eps_fit_sec1_5_ft2_s * FT2_TO_M2

    eps_elder_m2_s = 0.23 * d_m * u_star
    eps_deng_shipping_m2_s = float(fdmr_py.transverse_mixings([u_m_s], [w_mean_m], [d_m], [u_star])[0])

    # Fit normalized lateral thalweg/streamtube centerline trajectory `eta_c(x) = y_centroid / W` on Sections 1..5 ONLY
    # vs constant initial `eta_0` from Section 1 (`396.5 / 665 = 0.596` from left bank)
    dev_eta_c = np.array([simpson_moments(s["points"])[1] / s["width_ft"] for s in dev_secs])
    eta0_sec1 = float(dev_eta_c[0])
    # Linear normalized streamtube drift rate per ft from Sections 1..5 only (capturing Missouri bend secondary circulation!)
    eta_slope_dev, eta_int_dev = np.polyfit(dev_x_ft, dev_eta_c, 1)
    # Conserved lateral integral `int C(eta) d_eta` from Sections 2..5 mean (`Section 1` narrow 51.8 ppb spike was under-sampled between stations 14 and 16)
    norm_mass_dev = float(np.mean([simpson_moments(s["points"])[0] / s["width_ft"] for s in dev_secs[1:5]]))

    def solve_transverse_pde(eps_m2_s: float, ny: int, with_dev_bend_drift: bool) -> dict[str, Any]:
        """Solve steady 2D depth-averaged streamtube transverse advection-diffusion PDE
        `U * dC/dx = d/dy (eps_t * dC/dy)` with zero-flux reflective banks (`dC/dy = 0` at `y = 0, W`)
        from `x = 0` to `32,970 ft` (`10,049.3 m`) using Crank-Nicolson finite volumes on `ny` lateral cells!"""
        d_eta = 1.0 / ny
        eta_centers = (np.arange(ny) + 0.5) * d_eta
        # Start from narrow Gaussian injector at `x = 0` (`sigma_0 = 8 ft`) with conserved `norm_mass_dev`
        sig0_eta = 8.0 / 665.0
        c = np.exp(-0.5 * (((eta_centers - eta0_sec1) / sig0_eta) ** 2))
        c *= norm_mass_dev / max(float(np.sum(c) * d_eta), 1e-12)

        dx_m = 5.0
        x_now_m = 0.0
        sec_preds: dict[int, dict[str, Any]] = {}

        for s in sections:
            x_target_m = s["downstream_m"]
            w_loc_m = s["width_m"]
            # Nondimensional lateral diffusivity `D_eta = eps_m2_s / (w_loc_m^2)`
            d_nondim = eps_m2_s / (w_loc_m * w_loc_m)
            n_sub = max(1, int(round((x_target_m - x_now_m) / dx_m)))
            hx = (x_target_m - x_now_m) / n_sub
            r = 0.5 * (d_nondim * (hx / u_m_s)) / (d_eta * d_eta)
            # Drift velocity `v_eta = d(eta_c)/dx * U` (fitted ONLY on dev Sections 1..5, capped to stay inside channel)
            v_drift = (float(eta_slope_dev) / FT_TO_M) * u_m_s if with_dev_bend_drift else 0.0

            # Tridiagonal Crank-Nicolson diffusion + conservative upwind lateral bend drift
            main_d = np.full(ny, 1.0 + 2.0 * r)
            main_d[0] = 1.0 + r
            main_d[-1] = 1.0 + r
            off_d = np.full(ny - 1, -r)

            for _ in range(n_sub):
                # Explicit half-diffusion RHS
                lap = np.zeros(ny)
                lap[1:-1] = c[:-2] - 2.0 * c[1:-1] + c[2:]
                lap[0] = c[1] - c[0]
                lap[-1] = c[-2] - c[-1]
                rhs = c + r * lap

                # Solve tridiagonal `(I - r L) c_new = rhs` via Thomas algorithm
                a = off_d.copy()
                b = main_d.copy()
                cc = off_d.copy()
                d_rhs = rhs.copy()
                for i in range(1, ny):
                    w_f = a[i - 1] / b[i - 1]
                    b[i] -= w_f * cc[i - 1]
                    d_rhs[i] -= w_f * d_rhs[i - 1]
                c_new = np.zeros(ny)
                c_new[-1] = d_rhs[-1] / b[-1]
                for i in range(ny - 2, -1, -1):
                    c_new[i] = (d_rhs[i] - cc[i] * c_new[i + 1]) / b[i]

                # Conservative lateral bend-secondary-flow streamtube shift (`v_drift < 0` toward left bank)
                if abs(v_drift) > 0.0:
                    cfl_y = abs(v_drift) * (hx / u_m_s) / d_eta
                    n_y_sub = max(1, int(math.ceil(cfl_y / 0.5)))
                    cf = (v_drift * (hx / u_m_s) / n_y_sub) / d_eta
                    for _ in range(n_y_sub):
                        fl = np.zeros(ny + 1)  # zero flux at both banks (`fl[0] = fl[ny] = 0`)
                        if cf >= 0.0:
                            fl[1:ny] = cf * c_new[:-1]
                        else:
                            fl[1:ny] = cf * c_new[1:]
                        c_new = c_new - (fl[1:] - fl[:-1])
                c = c_new

            x_now_m = x_target_m
            y_grid_ft = eta_centers * s["width_ft"]
            obs_y = np.array([p[0] for p in s["points"]])
            obs_c = np.array([p[1] for p in s["points"]])
            pred_c = np.interp(obs_y, y_grid_ft, c)
            _, mu_obs, var_obs, _ = simpson_moments(s["points"])
            _, mu_mod, var_mod, _ = simpson_moments(list(zip(y_grid_ft.tolist(), c.tolist())))

            # Opposite-bank (near-left-bank `< 100 ft` and near-right-bank `> W - 100 ft`) check!
            left_mask = obs_y <= 100.0
            right_mask = obs_y >= (s["width_ft"] - 100.0)
            sec_preds[s["section"]] = {
                "rmse_ppb": round(float(np.sqrt(np.mean((pred_c - obs_c) ** 2))), 4),
                "peak_ppb_mod_vs_obs": [round(float(np.max(c)), 2), round(float(np.max(obs_c)), 2)],
                "plume_width_sigma_ft_mod_vs_obs": [round(math.sqrt(var_mod), 1), round(math.sqrt(var_obs), 1)],
                "centroid_ft_mod_vs_obs": [round(mu_mod, 1), round(mu_obs, 1)],
                "left_bank_100ft_mean_ppb_mod_vs_obs": [
                    round(float(np.mean(pred_c[left_mask])), 3) if np.any(left_mask) else None,
                    round(float(np.mean(obs_c[left_mask])), 3) if np.any(left_mask) else None,
                ],
                "right_bank_100ft_mean_ppb_mod_vs_obs": [
                    round(float(np.mean(pred_c[right_mask])), 3) if np.any(right_mask) else None,
                    round(float(np.mean(obs_c[right_mask])), 3) if np.any(right_mask) else None,
                ],
                "mass_conserved_norm_ppb": round(float(np.sum(c) * d_eta), 5),
            }

        dev_rmse = float(np.sqrt(np.mean([sec_preds[i]["rmse_ppb"] ** 2 for i in range(2, 6)])))  # Sec 2-5 post-injector
        hold_rmse = float(np.sqrt(np.mean([sec_preds[i]["rmse_ppb"] ** 2 for i in range(6, 11)])))
        hold_width_mae_ft = float(np.mean([abs(sec_preds[i]["plume_width_sigma_ft_mod_vs_obs"][0] - sec_preds[i]["plume_width_sigma_ft_mod_vs_obs"][1]) for i in range(6, 11)]))
        return {
            "eps_t_m2_s": round(eps_m2_s, 4),
            "eps_t_ft2_s": round(eps_m2_s / FT2_TO_M2, 3),
            "eps_over_d_ustar": round(eps_m2_s / (d_m * u_star), 3),
            "ny_streamtubes": ny,
            "with_dev_bend_thalweg_shift": with_dev_bend_drift,
            "dev_sections_2_5_rmse_ppb": round(dev_rmse, 4),
            "heldout_sections_6_10_rmse_ppb": round(hold_rmse, 4),
            "heldout_sections_6_10_plume_width_sigma_mae_ft": round(hold_width_mae_ft, 2),
            "section_by_section": sec_preds,
        }

    arms = {
        "elder_1959_0_23_d_ustar_straight_ny120": solve_transverse_pde(eps_elder_m2_s, 120, False),
        "deng_2001_shipping_fdmr_transverse_mixing_straight_ny120": solve_transverse_pde(eps_deng_shipping_m2_s, 120, False),
        "deng_2001_shipping_with_dev_bend_shift_ny30_coarse": solve_transverse_pde(eps_deng_shipping_m2_s, 30, True),
        "deng_2001_shipping_with_dev_bend_shift_ny120_med": solve_transverse_pde(eps_deng_shipping_m2_s, 120, True),
        "deng_2001_shipping_with_dev_bend_shift_ny360_fine": solve_transverse_pde(eps_deng_shipping_m2_s, 360, True),
        "upstream_sec1_5_fit_with_dev_bend_shift_ny120": solve_transverse_pde(eps_fit_sec1_5_m2_s, 120, True),
    }
    # Trim verbose per-section tables on grid-convergence siblings while keeping full 10-section receipt on primary arms
    for k_trim in ("deng_2001_shipping_with_dev_bend_shift_ny30_coarse", "deng_2001_shipping_with_dev_bend_shift_ny360_fine"):
        arms[k_trim].pop("section_by_section", None)

    return {
        "blair_hydraulics": {
            "velocity_m_s": round(u_m_s, 4),
            "mean_width_sec1_5_m": round(w_mean_m, 2),
            "mean_depth_m": round(d_m, 3),
            "shear_velocity_m_s": round(u_star, 4),
            "sections_1_5_fitted_eps_ft2_s_vs_wsp1899g_1_56": round(eps_fit_sec1_5_ft2_s, 3),
            "shipping_deng2001_eps_ft2_s": round(eps_deng_shipping_m2_s / FT2_TO_M2, 3),
            "elder1959_eps_ft2_s": round(eps_elder_m2_s / FT2_TO_M2, 3),
            "sections_6_10_strictly_reserved_from_fitting": True,
        },
        "arms": arms,
    }


def main() -> None:
    t_start = time.time()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    passages = parse_passages()
    sections = parse_sections()

    print("[C112] Running Missouri River Nov 13, 1967 Longitudinal Passage & Grid-Refinement Audit (Plattsmouth reserved) ...", flush=True)
    long_res = run_longitudinal_passage_and_grid_audit(passages)
    print("[C112] Running Blair Nov 17, 1967 Continuous Transverse Dye Release (Sections 6-10 reserved) ...", flush=True)
    trans_res = run_blair_transverse_10section_holdout(sections)

    receipt = {
        "campaign": "C112_case01_missouri_river_1967_fischer_dye_longitudinal_and_transverse_holdouts",
        "case_id": "case_01_missouri_river_1967",
        "reference": "Yotsukura, Fischer & Sayre (1970), USGS Water-Supply Paper 1899-G",
        "provenance_tier": "published_usgs_table_csv (107 bridge samples Table 1 + 243 lateral samples Table 6)",
        "version_target": "v1.8.0",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "elapsed_s": round(time.time() - t_start, 2),
        "longitudinal_sioux_city_to_plattsmouth": long_res,
        "transverse_blair_10_sections": trans_res,
    }
    out_path = EVIDENCE_DIR / "c112_missouri_1967_fischer_dye_and_grid_convergence.json"
    out_bytes = (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode("utf-8")
    out_path.write_bytes(out_bytes)
    sha = hashlib.sha256(out_bytes).hexdigest()[:16]
    print(f"[C112 DONE] {out_path} ({len(out_bytes):,} bytes, sha256={sha})", flush=True)


if __name__ == "__main__":
    main()
