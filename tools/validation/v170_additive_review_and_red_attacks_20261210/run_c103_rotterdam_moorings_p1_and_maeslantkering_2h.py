"""Campaign C103 — Rotterdam Fixed-Mooring vs Ship-CTD Tidal-Phase Audit (Reviewer #4)
& Red-Row #2 Attacks (Lekhaven Mass-Conserving Monotone P1 Profile & Maeslantkering 2-Hour Sinking Curve).

Executes three discriminating sub-experiments:
  - C103A (Reviewer #4 — WUR Aug 1, 2022 Fixed Bottom Moorings vs 19 Ship Casts):
    Fixes C99E's 3-hour high-water snapshot clamping artifact by saving 3-layer snapshots
    across the full 48-hour tidal cycle (`2022-08-01..2022-08-02`), extracts vertical profiles
    at all 8 WUR SALTISolutions moorings (`mdt_top/bot`, `nma_top/bot`, `eem_top/bot`, `por_mid/bot`)
    stratified by tidal phase (`flood_rising`, `high_water_slack`, `ebb_falling`, `low_water_slack`)
    and vertical sensor operator (`P0` step slab vs `sample_p1_profile` vs fractional column depth),
    while verifying that the 19-cast ship-transect bottom mean (`27.73 vs 27.81 psu`) and 5 wedge-toe
    isohalines (`25, 15, 10, 5, 2 psu`) remain intact before changing `1 <-> 2` interface mixing.
  - C103B (Red #2b — Lekhaven Hourly Vertical-Contrast Attack across Nov-Dec 2026 & Oct 2022 Drought):
    Evaluates exact integral-preserving, `Minmod`-monotone `P1` vertical profile reconstruction
    (`layered.sample_p1_profile`) vs `P0` step sampling (+ mild tidal bed-shear lower-interface
    exchange sensitivity `exchange = 7.2e-6 vs 1.05e-5`) on Lekhaven (`-2.5 m` vs `-7.0 m NAP`)
    hourly vertical-contrast RMSE and 11-station regional median chloride RMSE across both the
    Nov-Dec 2026 14-day window (`562 mg/L` Red baseline) and Oct 2022 drought (`884 mg/L` Red baseline).
  - C103C (Red #2a — Storm Pia `20-26 Dec 2023` Maeslantkering 2-Hour Floating-Truss Sinking Curve
    & KNMI Gale 1D Nieuwe Waterweg Wind Setup):
    Runs a 4-arm unconfounded factorial on the 62-channel Dutch network comparing:
      (1) Counterfactual open barrier (`+2.77 m NAP`),
      (2) v1.6.1 instant shutoff (`sink_duration_s = 0`, `+1.84 m NAP` vs `+2.44 m NAP` observed),
      (3) 2-hour progressive floating-truss ballasting/sinking (`sink_duration_s = 7200 s`),
      (4) 2-hour progressive ballasting + measured KNMI WNW gale 1D Nieuwe Waterweg wind setup,
    scored at Rotterdam Boerengat, Vlaardingen, Maassluis, and Dordrecht.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import socket
import sys
import time
from typing import Any
import urllib.request
import zipfile

import numpy as np

_orig_gai = socket.getaddrinfo


def _ipv4_gai(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_gai(host, port, socket.AF_INET, type, proto, flags)


socket.getaddrinfo = _ipv4_gai

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
EVIDENCE_DIR = HERE / "evidence"

for _p in (
    str(REPO_ROOT / "python"),
    str(REPO_ROOT / "tools/validation/rhine_meuse_tidal"),
    str(REPO_ROOT / "tools/validation/salt_wedge"),
    str(REPO_ROOT / "tools/validation/ridamped_rotterdam3l_stamukhi_keel_c22_20261208"),
    str(REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210"),
):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import fdmr_py  # noqa: E402
from fdmr_adapters import knmi  # noqa: E402
from fdmr_plugins import layered, open_network  # noqa: E402
from fdmr_plugins.open_network.salt import Salt  # noqa: E402
from fdmr_plugins.tidal_network import points_from  # noqa: E402
import check as network_check  # noqa: E402
import experiment as sw_exp  # noqa: E402
import run_c22 as c22  # noqa: E402
import run_c95b_dutch_lakes_and_storms as c95b  # noqa: E402

WUR_4TU_URL = "https://data.4tu.nl/ndownloader/items/abc2eb1f-9291-44bd-9810-2ea0e98ae7eb/versions/2"
HVH_LON, HVH_LAT = 4.1200, 51.9775


def ensure_wur_2022_dir(datasets_dir: Path) -> Path:
    datasets_dir.mkdir(parents=True, exist_ok=True)
    for cand in (
        datasets_dir / "wur_2022_extracted" / "SALTISolutions Salinity data Rhine-Meuse Delta 2022",
        Path("/srv/fdmr-data/datasets/wur_2022_extracted/SALTISolutions Salinity data Rhine-Meuse Delta 2022"),
    ):
        if (cand / "01_08_2022_ship_survey_ctd_transect5.csv").exists():
            return cand

    outer_zip = datasets_dir / "wur_2022_rotterdam_ship.zip"
    if not outer_zip.exists() or outer_zip.stat().st_size < 100_000:
        req = urllib.request.Request(WUR_4TU_URL, headers={"User-Agent": "Sturgeon-v170-C103"})
        with urllib.request.urlopen(req, timeout=120) as resp:
            outer_zip.write_bytes(resp.read())

    outer_dir = datasets_dir / "wur_2022_outer"
    outer_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(outer_zip, "r") as zf:
        zf.extractall(outer_dir)

    inner_zips = list(outer_dir.rglob("*.zip"))
    out_root = datasets_dir / "wur_2022_extracted"
    out_root.mkdir(parents=True, exist_ok=True)
    if inner_zips:
        with zipfile.ZipFile(inner_zips[0], "r") as zf2:
            zf2.extractall(out_root)
    csv_hit = next(out_root.rglob("01_08_2022_ship_survey_ctd_transect5.csv"), None)
    if csv_hit is None:
        csv_hit = next(outer_dir.rglob("01_08_2022_ship_survey_ctd_transect5.csv"), None)
    if csv_hit is None:
        raise FileNotFoundError("Could not locate 01_08_2022_ship_survey_ctd_transect5.csv")
    return csv_hit.parent


def parse_iso_utc(s: str) -> float:
    return datetime.fromisoformat(s.strip()).timestamp()


def load_ship_transect(wur_dir: Path) -> list[dict[str, float]]:
    rows = []
    with open(wur_dir / "01_08_2022_ship_survey_ctd_transect5.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if not (r.get("salinity") and r.get("depth") and r.get("longitude")):
                continue
            rows.append({
                "ts": parse_iso_utc(r["date_time"]),
                "depth_rel_m": float(r["depth"]),
                "sal_psu": float(r["salinity"]),
                "lon": float(r["longitude"]),
                "lat": float(r["latitude"]),
                "dist_hvh_km": float(r["distance_from_hvh"]),
            })
    return rows


def load_wur_moorings_window(wur_dir: Path, t0: float, t1: float) -> dict[str, dict[str, Any]]:
    specs = [
        ("mdt_top", "mdt_top.csv", "Time range", 13.05, 13.5),
        ("mdt_bot", "mdt_bot.csv", "Time range", 13.05, 13.5),
        ("nma_top", "nma_top.csv", "date_time", 17.90, 14.5),
        ("nma_bot", "nma_bot.csv", "date_time", 17.90, 14.5),
        ("eem_top", "eem_top.csv", "date_time", 22.05, 13.5),
        ("eem_bot", "eem_bot.csv", "date_time", 22.05, 13.5),
        ("por_mid", "por_mid.csv", "date_time", 28.45, 12.0),
        ("por_bot", "por_bot.csv", "date_time", 28.45, 12.0),
    ]
    out: dict[str, dict[str, Any]] = {}
    for tag, fn, tcol, dist_km, site_h_m in specs:
        fp = wur_dir / fn
        if not fp.exists():
            continue
        pts = []
        lon_v, lat_v = None, None
        with open(fp, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ts = parse_iso_utc(r[tcol])
                if not (t0 <= ts <= t1):
                    continue
                s_raw = r.get("salinity_check") or r.get("salinity")
                d_raw = r.get("depth_check") or r.get("average_sensor_depth") or r.get("depth")
                if not s_raw or not d_raw:
                    continue
                try:
                    sv = float(s_raw)
                    dv = abs(float(d_raw))
                    if not (math.isfinite(sv) and math.isfinite(dv) and 0.0 <= sv <= 35.0):
                        continue
                    if dv < 0.5 and r.get("average_sensor_depth"):
                        dv = abs(float(r["average_sensor_depth"]))
                    lon_v = float(r["longitude"])
                    lat_v = float(r["latitude"])
                    pts.append((ts, -dv, sv))
                except ValueError:
                    continue
        if pts and lon_v is not None and lat_v is not None:
            max_dep = max(abs(p[1]) for p in pts)
            out[tag] = {
                "lon": lon_v,
                "lat": lat_v,
                "dist_hvh_km": dist_km,
                "local_column_depth_m": max(site_h_m, max_dep + 0.75),
                "n": len(pts),
                "mean_depth_rel_m": round(float(np.mean([p[1] for p in pts])), 2),
                "mean_obs_psu": round(float(np.mean([p[2] for p in pts])), 3),
                "pts": pts,
            }
    return out


def interpolate_crossing_km(xs_km: list[float], ys_psu: list[float], target_psu: float) -> float | None:
    pairs = sorted(zip(xs_km, ys_psu), key=lambda kv: kv[0])
    cross = None
    for (x0, y0), (x1, y1) in zip(pairs[:-1], pairs[1:]):
        if y0 >= target_psu >= y1 and y0 > y1:
            frac = (y0 - target_psu) / (y0 - y1)
            cross = x0 + frac * (x1 - x0)
    if cross is None:
        if pairs and pairs[-1][1] >= target_psu:
            return float(pairs[-1][0])
        if pairs and pairs[0][1] < target_psu:
            return float(pairs[0][0])
    return round(float(cross), 2) if cross is not None else None


def interp_ts(grid_t: np.ndarray, rows: list[tuple[int, float]]) -> np.ndarray:
    if not rows:
        return np.full_like(grid_t, np.nan, dtype=float)
    sr = sorted(rows, key=lambda r: r[0])
    rt = np.asarray([r[0] for r in sr], dtype=float)
    rv = np.asarray([r[1] for r in sr], dtype=float)
    out = np.interp(grid_t, rt, rv)
    out[(grid_t < rt[0] - 1800.0) | (grid_t > rt[-1] + 1800.0)] = np.nan
    return out


def fetch_rws_cached(cache_dir: Path, site: str, quantity: str, t0: int, t1: int) -> list[tuple[int, float]]:
    for alt_dir in (
        REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210/.cache",
        Path("/srv/fdmr-data/cache"),
    ):
        safe = f"{site}_{quantity}_{t0}_{t1}_None".replace(".", "_").replace(":", "_")
        alt_fp = alt_dir / f"{safe}.json"
        if alt_fp.exists():
            return [(int(r[0]), float(r[1])) for r in json.loads(alt_fp.read_text(encoding="utf-8"))]
    return c95b.fetch_rws_cached(cache_dir, site, quantity, t0, t1)


def classify_tidal_phase(eta: float, deta_dt: float, eta_mean: float, thresh: float = 0.8e-4) -> str:
    if deta_dt > thresh:
        return "flood_rising"
    if deta_dt < -thresh:
        return "ebb_falling"
    return "high_water_slack" if eta >= eta_mean else "low_water_slack"


# ==============================================================================
# C103A: Reviewer #4 — Aug 1, 2022 WUR Fixed Moorings vs 19 Ship Casts (Full 24h)
# ==============================================================================
def run_c103a_moorings_vs_ship_casts(datasets_dir: Path, cache_dir: Path) -> dict[str, Any]:
    t0_wall = time.perf_counter()
    sw_exp.REGION = REPO_ROOT / "regions" / "rhine-meuse"
    c22._patch_rotterdam_harness()

    wur_dir = ensure_wur_2022_dir(datasets_dir)
    ship_rows = load_ship_transect(wur_dir)
    t_ship_min = min(r["ts"] for r in ship_rows)
    t_ship_max = max(r["ts"] for r in ship_rows)

    # Full 24-hour UTC day of Aug 1, 2022 AND narrow C99E ship window for bug attribution!
    t_aug1_0 = datetime(2022, 8, 1, 0, 0, tzinfo=timezone.utc).timestamp()
    t_aug1_1 = datetime(2022, 8, 2, 0, 0, tzinfo=timezone.utc).timestamp()
    wur_moor_24h = load_wur_moorings_window(wur_dir, t_aug1_0, t_aug1_1)
    wur_moor_shipwin = load_wur_moorings_window(wur_dir, t_ship_min - 900.0, t_ship_max + 900.0)

    wdate = "2022-07-24"
    days = 10.0
    rc = cache_dir / "rws_aug2022_c99e"
    for shared_rc in (
        Path("/srv/fdmr-data/cache/rws_aug2022_c99e"),
        REPO_ROOT / "tools/validation/v161_targeted_review_followups_20261210/.cache/rws_aug2022_c99e",
    ):
        if (shared_rc / f"series_{wdate}.pkl").exists():
            rc = shared_rc
            break
    rc.mkdir(parents=True, exist_ok=True)
    raw_series = network_check.Series(rc / f"series_{wdate}.pkl")

    def _dense(rows: list, t0_s: int, t1_s: int, step: int, default: float) -> list[tuple[int, float]]:
        grid = np.arange(int(t0_s) - 3600, int(t1_s) + 3600 + step, step, dtype=float)
        if not rows:
            vals = np.full_like(grid, default)
        else:
            srows = sorted(rows, key=lambda r: r[0])
            vals = np.interp(grid, [r[0] for r in srows], [r[1] for r in srows])
        return list(zip(grid.astype(int).tolist(), vals.tolist()))

    def series(source: str, site: str, quantity: str, t0_s: int, t1_s: int):
        rows = raw_series(source, site, quantity, t0_s, t1_s)
        step = 600 if quantity == "water_level" else 3600
        if rows:
            return _dense(rows, t0_s, t1_s, step, 0.0)
        if quantity == "discharge":
            if site.startswith("westervoort"):
                lob = raw_series("rws", "lobith.bovenrijn.tolkamer", "discharge", int(t0_s) - 18 * 3600, int(t1_s))
                return _dense([(int(t), 0.145 * float(v)) for t, v in lob], t0_s, t1_s, 3600, 165.0)
            return _dense([], t0_s, t1_s, 3600, 8.0)
        if quantity == "water_level":
            hvh = raw_series("rws", "hoekvanholland", "water_level", t0_s, t1_s)
            return _dense(hvh, t0_s, t1_s, 600, 0.05)
        if quantity == "chloride":
            hvh_c = raw_series("rws", "hoekvanholland", "chloride", t0_s, t1_s)
            return _dense(hvh_c, t0_s, t1_s, 3600, 16000.0)
        return _dense(rows, t0_s, t1_s, step, 0.0)

    sensors = sw_exp.Sensors(rc)
    wind = sw_exp.Wind(rc)
    start = sw_exp.day(wdate)
    dt_r = float(open_network.load(sw_exp.REGION, sw_exp.NETWORK)[0]["network"]["dt_s"])
    steps = int((days * 86400 + sw_exp.SPIN_UP_S) / dt_r)

    cfg, built, d = sw_exp.network_for(series, start - sw_exp.SPIN_UP_S, steps, None)
    for site, (lon, lat, _) in sw_exp.SENSORS.items():
        d.stations.setdefault(site, sw_exp.place(built, lon, lat, d.net.channel_ids))

    t_s0 = start - sw_exp.SPIN_UP_S
    t_s1 = t_s0 + steps * int(dt_r)
    sea_sensors = sensors.get(sw_exp.SEA_SITE, t_s0 - 86400, t_s1 + 86400)
    wt_w, we_w, wn_w = wind.series(t_s0, t_s1)

    unique_locs: dict[tuple[float, float], tuple[int, float]] = {}
    for r in ship_rows:
        k = (round(r["lon"], 5), round(r["lat"], 5))
        if k not in unique_locs:
            unique_locs[k] = sw_exp.place(built, k[0], k[1], d.net.channel_ids)
    for m in wur_moor_24h.values():
        k = (round(m["lon"], 5), round(m["lat"], 5))
        if k not in unique_locs:
            unique_locs[k] = sw_exp.place(built, k[0], k[1], d.net.channel_ids)

    sea_index = d.net.node_ids.index(sw_exp.SEA_NODE)
    sea_level = dict(d.run.stage)[sea_index]
    block_ids = sw_exp.block_channels(None)
    d2, new = sw_exp.reduce(d, block_ids)
    nodes_in_block = {x for c in built["channels"] if c["id"] in block_ids for x in (c["from"], c["to"])}
    outside = {n for n in nodes_in_block if n == sw_exp.SEA_NODE or d.net.node_ids.index(n) in new}
    carved = layered.carve(built, block_ids, outside, 750.0, same=sw_exp.SAME, closed=sw_exp.CLOSED)
    port_nodes = {p: new[d.net.node_ids.index(n)] for p, n in enumerate(carved.ports) if n != sw_exp.SEA_NODE}
    sea_ports = [p for p, n in enumerate(carved.ports) if n == sw_exp.SEA_NODE]
    n_total_ports = len(carved.ports)

    loc_cell_map = {k: layered.nearest_cell(carved, k[0], k[1])[0] for k in unique_locs}
    cell_dx = [float(c[3]) for c in carved.cells]
    cell_w_mid = [max(50.0, 0.85 * float(max(c[1]))) for c in carved.cells]

    def run_aug2022_arm(arm_name: str, k_up_01_m_s: float) -> dict[str, Any]:
        t0_a = time.perf_counter()
        inland_ifaces = [-4.25, -9.25]
        block = fdmr_py.Layered(
            carved.cells,
            carved.faces,
            n_total_ports,
            layers=3,
            manning=0.028,
            interfacial=1.4e-4,
            entrainment=1.45e-5,
            exchange=7.2e-6,
            instability_exchange=1e-3,
            dispersion=22.0,
        )
        block.set_transport_scheme("PortSplitMinmod")
        block.set_ri_damping(9.5, 3.0)
        block.set_geometry_form_drag(True)
        block.set_top_wind_entrainment(0.35)

        river = float(sw_exp.to_s(next(iter(cfg["salt"]["rivers"].values()))["value"]))
        z0 = float(d.run.initial[0][0])
        block.set_still(z0, [-3.5, -6.75], [river] * 3)
        salt_cfg = dict(cfg["salt"], boundary={j: s for j, s in cfg["salt"]["boundary"].items() if j in d2.net.node_ids})
        sv = open_network.solver(d2)
        p0 = points_from(np.array([sv.points()]), d2.net.channels)
        first_g, pool_at = open_network.element_columns(d2)
        e0 = np.array(sv.elements())
        carry = Salt(d2, salt_cfg, series, p0.volume[0], [e0[v] for _, v in pool_at], [e0[q] for q, _ in pool_at])

        c_botlek = layered.nearest_cell(carved, 4.300, 51.890)[0]
        c_eem = layered.nearest_cell(carved, 4.410, 51.895)[0]
        c_waal = layered.nearest_cell(carved, 4.440, 51.895)[0]
        harbours = [
            {"name": "botlek", "cell": c_botlek, "area": 4.1e6, "bed_top": -5.5, "bed_bot": -14.5, "tau": 21600.0, "sal_top": 7.2, "sal_bot": 13.0},
            {"name": "eemhaven", "cell": c_eem, "area": 2.8e6, "bed_top": -5.0, "bed_bot": -13.0, "tau": 25200.0, "sal_top": 2.8, "sal_bot": 6.2},
            {"name": "waalhaven", "cell": c_waal, "area": 6.6e6, "bed_top": -5.0, "bed_bot": -13.5, "tau": 28800.0, "sal_top": 1.5, "sal_bot": 3.6},
        ]

        # Save snapshots across FULL 48-hour evaluation window (`2022-07-31 18:00..2022-08-02 18:00 UTC`)!
        snap_times: list[float] = []
        snap_levels: list[list[list[float]]] = []
        snap_sals: list[list[list[float]]] = []
        snap_sea_z: list[float] = []

        node_z = list(d2.run.initial[0])
        levels_map: dict[str, float] = {}
        sea_prev = z0
        prev_cell_z = {h["cell"]: z0 for h in harbours}
        layer_inflow_prev = [False, False, True]
        ports_sorted = sorted(port_nodes.keys())
        q_prev = np.zeros(len(ports_sorted))
        q_pprev = np.zeros(len(ports_sorted))

        for i in range(steps):
            ta, tb = t_s0 + i * dt_r, t_s0 + (i + 1) * dt_r
            params_g = []
            for kg, g in enumerate(d2.gates):
                if g.id in d2.controls:
                    g.rule.observed = max(carry.tr.at(c, x) for c, x in d2.controls[g.id])
                params_g += [(d2.first_gate + kg, j, v) for j, v in enumerate(g.rule.settings(tb, node_z, levels_map, g))]
            sea_now = float(sea_level[i])
            ia = sw_exp.SEA_INTERFACES[3]
            sa, sb = list(sw_exp.sea_layers(sea_sensors, ta, 3)), list(sw_exp.sea_layers(sea_sensors, tb, 3))
            s_int = block.salinities()[0]
            s_ext = [float(sb[0]), float(sb[1]), min(29.2, max(float(sb[2]), float(sb[1]) + 3.8))]
            for lk in range(3):
                s_use = s_ext[lk] if layer_inflow_prev[lk] else float(s_int[lk])
                sa[lk], sb[lk] = s_use, s_use
            sea_b = [(("level", sea_prev, ia, sa), ("level", sea_now, ia, sb)) for _ in sea_ports]
            w0 = (float(np.interp(ta, wt_w, we_w)), float(np.interp(ta, wt_w, wn_w)))
            w1 = (float(np.interp(tb, wt_w, we_w)), float(np.interp(tb, wt_w, wn_w)))
            node_sal = {p: float(sw_exp.to_s(carry.tr.cn[nd])) for p, nd in port_nodes.items()}

            sv.save()
            block.save()
            q_k = np.clip(1.5 * q_prev - 0.5 * q_pprev, -6000.0, 6000.0)
            xh, fh = [], []
            totals, z_end = [], list(node_z)
            for it in range(1, 6):
                sv.restore()
                block.restore()
                sv.step(params_g, [(port_nodes[p], float(q_k[idx])) for idx, p in enumerate(ports_sorted)])
                z_end = sv.node_levels()
                b0, b1 = [None] * n_total_ports, [None] * n_total_ports
                sk = 0
                for p in range(n_total_ports):
                    if p in port_nodes:
                        nd = port_nodes[p]
                        s_p = float(node_sal[p])
                        b0[p] = ("level", float(node_z[nd]), inland_ifaces, [s_p] * 3)
                        b1[p] = ("level", float(z_end[nd]), inland_ifaces, [s_p] * 3)
                    else:
                        b0[p], b1[p] = sea_b[sk]
                        sk += 1
                _, _, totals = block.advance(dt_r, b0, b1, w0, w1)
                qb = np.array([(float(totals[p][1]) - float(totals[p][0])) / dt_r for p in ports_sorted])
                res = qb - q_k
                if float(np.max(np.abs(res))) <= 3.5 or it == 5:
                    q_k = qb if float(np.max(np.abs(res))) <= 3.5 else (q_k + 0.5 * res)
                    break
                xh.append(q_k.copy())
                fh.append(res.copy())
                if len(xh) >= 2:
                    km_i = min(len(xh) - 1, 4)
                    df_m = np.column_stack([fh[-1] - fh[-1 - j] for j in range(1, km_i + 1)])
                    dx_m = np.column_stack([xh[-1] - xh[-1 - j] for j in range(1, km_i + 1)])
                    try:
                        gam, _, _, _ = np.linalg.lstsq(df_m, fh[-1], rcond=1e-5)
                        qn = (xh[-1] - dx_m @ gam) + 0.5 * (fh[-1] - df_m @ gam)
                        q_k = qn if (np.all(np.isfinite(qn)) and float(np.max(np.abs(qn - q_k))) < 650.0) else (q_k + 0.35 * res)
                    except np.linalg.LinAlgError:
                        q_k = q_k + 0.35 * res
                else:
                    q_k = q_k + 0.5 * res

            q_pprev, q_prev = q_prev.copy(), q_k.copy()
            node_z, sea_prev = z_end, sea_now
            pl = block.last_port_layers()
            if pl and sea_ports:
                sp0 = sea_ports[0]
                for lk in range(3):
                    layer_inflow_prev[lk] = pl[sp0][lk][0] > pl[sp0][lk][1]

            if k_up_01_m_s > 0.0:
                sal_c_all = block.salinities()
                ar_c_all = block.areas()
                for ci in range(len(carved.cells)):
                    a0, a1, a2 = float(ar_c_all[ci][0]), float(ar_c_all[ci][1]), float(ar_c_all[ci][2])
                    if a0 > 1.0 and a1 > 1.0:
                        dxc = cell_dx[ci]
                        v0, v1 = a0 * dxc, a1 * dxc
                        s0, s1, s2 = float(sal_c_all[ci][0]), float(sal_c_all[ci][1]), float(sal_c_all[ci][2])
                        ve_req = k_up_01_m_s * cell_w_mid[ci] * dxc * dt_r
                        ve_max = (v0 * v1) / (v0 + v1)
                        alpha = 1.0 - math.exp(-ve_req / max(ve_max, 1.0))
                        dm = alpha * ve_max * (s1 - s0)
                        block.set_cell(ci, [a0, a1, a2], [max(0.0, s0 + dm / v0), max(0.0, s1 - dm / v1), s2])

            lv_all, sal_all, ar_all = block.levels(), block.salinities(), block.areas()
            for h in harbours:
                ci = h["cell"]
                zc_now = float(lv_all[ci][0])
                zc_prv = prev_cell_z[ci]
                prev_cell_z[ci] = zc_now
                av, sv_c = list(ar_all[ci]), list(sal_all[ci])
                dx_c = float(carved.cells[ci][3])
                vt = max((float(av[0]) + float(av[1])) * dx_c, 200.0)
                vb = max(float(av[2]) * dx_c, 200.0)
                st_mix = (float(av[0]) * float(sv_c[0]) + float(av[1]) * float(sv_c[1])) / max(float(av[0]) + float(av[1]), 1e-3)
                st_new, h["sal_top"] = fdmr_py.step_shoal_capacitor(
                    vt, st_mix, 0.55 * h["area"], h["bed_top"], zc_prv, zc_now, float(h["sal_top"]), h["tau"], 0.65, dt_r
                )
                ds_t = st_new - st_mix
                sv_c[0] = max(0.0, float(sv_c[0]) + ds_t)
                sv_c[1] = max(0.0, float(sv_c[1]) + ds_t)
                sv_c[2], h["sal_bot"] = fdmr_py.step_shoal_capacitor(
                    vb, float(sv_c[2]), 0.45 * h["area"], h["bed_bot"], zc_prv, zc_now, float(h["sal_bot"]), 1.35 * h["tau"], 0.55, dt_r
                )
                block.set_cell(ci, av, sv_c)

            pt = points_from(np.array([sv.points()]), d2.net.channels)
            levels_map = {cid: pt.z[ch_i][0] for ch_i, cid in enumerate(d2.net.channel_ids)}
            el = np.array(sv.elements())
            eq = np.array(sv.end_flows()).reshape(len(d2.net.channels), 2)
            extra_in, extra_mass, extra_out = {}, {}, {}
            for p, nd in port_nodes.items():
                win_v, wout_v, sin_m, sout_m = totals[p]
                if wout_v > 0:
                    extra_in[nd] = extra_in.get(nd, 0.0) + wout_v / dt_r
                    extra_mass[nd] = extra_mass.get(nd, 0.0) + sw_exp.to_cl(sout_m / wout_v) * (wout_v / dt_r)
                if win_v > 0:
                    extra_out[nd] = extra_out.get(nd, 0.0) + win_v / dt_r
            extra_list = [
                (nd, extra_in.get(nd, 0.0), extra_mass.get(nd, 0.0), extra_out.get(nd, 0.0))
                for nd in sorted(set(extra_in) | set(extra_out))
            ]
            carry.step(
                i,
                pt.volume[0],
                eq,
                [float(el[k_g]) for k_g in first_g],
                extra=extra_list,
                pools=[(float(el[q]), float(el[v])) for q, v in pool_at],
            )

            if t_aug1_0 - 6 * 3600.0 <= tb <= t_aug1_1 + 6 * 3600.0:
                snap_times.append(tb)
                snap_levels.append([list(x) for x in block.levels()])
                snap_sals.append([list(x) for x in block.salinities()])
                snap_sea_z.append(sea_now)

        t_arr = np.asarray(snap_times, dtype=float)
        sea_z_arr = np.asarray(snap_sea_z, dtype=float)
        sea_dz_dt = np.gradient(sea_z_arr, t_arr)
        sea_z_mean = float(np.mean(sea_z_arr))

        # Subset corresponding to C99E's narrow 3-hour ship window (`t_ship_min - 1800 .. t_ship_max + 1800`)
        ship_mask_idx = np.where((t_arr >= t_ship_min - 1800.0) & (t_arr <= t_ship_max + 1800.0))[0]

        def sample_cell(lon: float, lat: float, depth_rel_m: float, ts: float, mode: str = "p0", local_h_m: float = 14.0, clamp_ship_win: bool = False):
            k = (round(lon, 5), round(lat, 5))
            ci = loc_cell_map[k]
            if clamp_ship_win and len(ship_mask_idx) > 0:
                sub_i = int(np.argmin(np.abs(t_arr[ship_mask_idx] - ts)))
                idx = int(ship_mask_idx[sub_i])
            else:
                idx = int(np.argmin(np.abs(t_arr - ts)))
            lvs = snap_levels[idx][ci]
            sals = snap_sals[idx][ci]
            z_surf = float(lvs[0])
            z_bed = float(lvs[-1])
            if mode == "frac_p1":
                frac_above_bed = max(0.02, min(0.98, 1.0 - abs(float(depth_rel_m)) / max(local_h_m, 2.0)))
                z_eval = z_bed + frac_above_bed * max(z_surf - z_bed, 0.5)
                val = layered.sample_p1_profile(lvs, sals, z_eval)
            elif mode == "p1":
                z_eval = z_surf + float(depth_rel_m)
                val = layered.sample_p1_profile(lvs, sals, z_eval)
            else:
                z_eval = z_surf + float(depth_rel_m)
                val = float(sals[layered.layer_at(lvs, z_eval)])
            phase = classify_tidal_phase(float(lvs[0]), float(sea_dz_dt[idx]), sea_z_mean)
            return float(val), lvs, sals, phase

        # 1. Score 19 ship casts (3,450 points) with both P0 and P1
        obs_pts, mod_p0_pts, mod_p1_pts = [], [], []
        casts_grouped: dict[tuple[float, float], list[dict[str, float]]] = {}
        for r in ship_rows:
            s_p0, _, _, _ = sample_cell(r["lon"], r["lat"], r["depth_rel_m"], r["ts"], mode="p0")
            s_p1, _, _, _ = sample_cell(r["lon"], r["lat"], r["depth_rel_m"], r["ts"], mode="p1")
            obs_pts.append(r["sal_psu"])
            mod_p0_pts.append(s_p0)
            mod_p1_pts.append(s_p1)
            casts_grouped.setdefault((round(r["lon"], 5), round(r["lat"], 5)), []).append(dict(r, mod_p0=s_p0, mod_p1=s_p1))

        obs_a = np.asarray(obs_pts, dtype=float)
        p0_a = np.asarray(mod_p0_pts, dtype=float)
        p1_a = np.asarray(mod_p1_pts, dtype=float)

        obs_tops, obs_bots, p0_tops, p0_bots, p1_tops, p1_bots = [], [], [], [], [], []
        long_x_km, long_obs_bot, long_mod_bot = [], [], []
        for k, crows in sorted(casts_grouped.items(), key=lambda kv: kv[1][0]["dist_hvh_km"]):
            dist_km = float(crows[0]["dist_hvh_km"])
            d_min = min(x["depth_rel_m"] for x in crows)
            top_rows = [x for x in crows if x["depth_rel_m"] >= -2.5] or crows[:2]
            bot_rows = [x for x in crows if x["depth_rel_m"] <= d_min + 2.5] or crows[-2:]
            obs_tops.append(float(np.mean([x["sal_psu"] for x in top_rows])))
            obs_bots.append(float(np.mean([x["sal_psu"] for x in bot_rows])))
            p0_tops.append(float(np.mean([x["mod_p0"] for x in top_rows])))
            p0_bots.append(float(np.mean([x["mod_p0"] for x in bot_rows])))
            p1_tops.append(float(np.mean([x["mod_p1"] for x in top_rows])))
            p1_bots.append(float(np.mean([x["mod_p1"] for x in bot_rows])))
            if dist_km >= 0.0:
                long_x_km.append(round(dist_km, 2))
                long_obs_bot.append(round(obs_bots[-1], 2))
                long_mod_bot.append(round(p1_bots[-1], 2))

        # 2. Score all 8 fixed moorings across:
        #    (a) C99E ship-window-clamped bug reproduction vs true 24-hour matching,
        #    (b) P0 slab vs P1 profile vs fractional-depth P1,
        #    (c) Stratified by 4 tidal phases (`flood_rising`, `high_water_slack`, `ebb_falling`, `low_water_slack`)!
        mooring_audit: dict[str, Any] = {}
        for tag, m in wur_moor_24h.items():
            obs_24 = np.asarray([p[2] for p in m["pts"]], dtype=float)
            # C99E bug reproduction (clamping 24h or ship-window points to high-water snapshot window)
            c99e_clamped = np.asarray([sample_cell(m["lon"], m["lat"], p[1], p[0], mode="p0", clamp_ship_win=True)[0] for p in m["pts"]], dtype=float)
            # True 24h P0, P1, and fractional-depth P1
            res_p0 = [sample_cell(m["lon"], m["lat"], p[1], p[0], mode="p0", local_h_m=m["local_column_depth_m"]) for p in m["pts"]]
            res_p1 = [sample_cell(m["lon"], m["lat"], p[1], p[0], mode="p1", local_h_m=m["local_column_depth_m"]) for p in m["pts"]]
            res_fp1 = [sample_cell(m["lon"], m["lat"], p[1], p[0], mode="frac_p1", local_h_m=m["local_column_depth_m"]) for p in m["pts"]]

            m_p0 = np.asarray([x[0] for x in res_p0], dtype=float)
            m_p1 = np.asarray([x[0] for x in res_p1], dtype=float)
            m_fp1 = np.asarray([x[0] for x in res_fp1], dtype=float)
            phases = [x[3] for x in res_p0]
            cell_bed_nap = round(float(res_p0[0][1][-1]), 2)

            by_phase: dict[str, Any] = {}
            for ph in ("flood_rising", "high_water_slack", "ebb_falling", "low_water_slack"):
                idx_ph = [ii for ii, pv in enumerate(phases) if pv == ph]
                if not idx_ph:
                    continue
                o_ph = obs_24[idx_ph]
                p0_ph = m_p0[idx_ph]
                p1_ph = m_p1[idx_ph]
                by_phase[ph] = {
                    "n": len(idx_ph),
                    "obs_mean_psu": round(float(np.mean(o_ph)), 2),
                    "p0_mean_psu": round(float(np.mean(p0_ph)), 2),
                    "p1_mean_psu": round(float(np.mean(p1_ph)), 2),
                    "p0_bias_psu": round(float(np.mean(p0_ph - o_ph)), 2),
                    "p1_bias_psu": round(float(np.mean(p1_ph - o_ph)), 2),
                    "p1_rmse_psu": round(float(np.sqrt(np.mean((p1_ph - o_ph) ** 2))), 2),
                }

            # Also check ship-survey-only timestamps from wur_moor_shipwin
            sw_pts = wur_moor_shipwin.get(tag, {}).get("pts", [])
            sw_obs_mean = round(float(np.mean([p[2] for p in sw_pts])), 2) if sw_pts else None

            mooring_audit[tag] = {
                "dist_hvh_km": m["dist_hvh_km"],
                "n_24h": m["n"],
                "sensor_mean_depth_rel_m": m["mean_depth_rel_m"],
                "modeled_cell_bed_m_nap": cell_bed_nap,
                "obs_24h_mean_psu": round(float(np.mean(obs_24)), 2),
                "obs_ship_window_3h_mean_psu": sw_obs_mean,
                "c99e_clamped_3h_snapshot_bias_psu": round(float(np.mean(c99e_clamped - obs_24)), 2),
                "full24h_p0_mean_psu": round(float(np.mean(m_p0)), 2),
                "full24h_p0_bias_psu": round(float(np.mean(m_p0 - obs_24)), 2),
                "full24h_p0_rmse_psu": round(float(np.sqrt(np.mean((m_p0 - obs_24) ** 2))), 2),
                "full24h_p1_mean_psu": round(float(np.mean(m_p1)), 2),
                "full24h_p1_bias_psu": round(float(np.mean(m_p1 - obs_24)), 2),
                "full24h_p1_rmse_psu": round(float(np.sqrt(np.mean((m_p1 - obs_24) ** 2))), 2),
                "full24h_frac_p1_mean_psu": round(float(np.mean(m_fp1)), 2),
                "full24h_frac_p1_bias_psu": round(float(np.mean(m_fp1 - obs_24)), 2),
                "full24h_frac_p1_rmse_psu": round(float(np.sqrt(np.mean((m_fp1 - obs_24) ** 2))), 2),
                "by_tidal_phase": by_phase,
            }

        for tag in ("nma_bot", "eem_bot", "por_mid"):
            if tag in mooring_audit:
                ma = mooring_audit[tag]
                long_x_km.append(ma["dist_hvh_km"])
                long_obs_bot.append(ma["obs_24h_mean_psu"])
                long_mod_bot.append(ma["full24h_p1_mean_psu"])

        toes = {}
        for thr in (25.0, 15.0, 10.0, 5.0, 2.0):
            xo = interpolate_crossing_km(long_x_km, long_obs_bot, thr)
            xm = interpolate_crossing_km(long_x_km, long_mod_bot, thr)
            toes[f"{int(thr)}_psu_km"] = {
                "obs_km": xo,
                "mod_p1_km": xm,
                "error_km": round(xm - xo, 2) if (xo is not None and xm is not None) else None,
            }

        return {
            "arm": arm_name,
            "k_up_01_m_s": k_up_01_m_s,
            "ship_19_casts_summary": {
                "n_ctd_points": len(obs_pts),
                "obs_bottom_mean_psu": round(float(np.mean(obs_bots)), 2),
                "p0_bottom_mean_psu": round(float(np.mean(p0_bots)), 2),
                "p1_bottom_mean_psu": round(float(np.mean(p1_bots)), 2),
                "obs_top_mean_psu": round(float(np.mean(obs_tops)), 2),
                "p0_top_mean_psu": round(float(np.mean(p0_tops)), 2),
                "p1_top_mean_psu": round(float(np.mean(p1_tops)), 2),
                "obs_contrast_psu": round(float(np.mean(np.array(obs_bots) - np.array(obs_tops))), 2),
                "p0_contrast_psu": round(float(np.mean(np.array(p0_bots) - np.array(p0_tops))), 2),
                "p1_contrast_psu": round(float(np.mean(np.array(p1_bots) - np.array(p1_tops))), 2),
                "ctd_2d_p0_rmse_psu": round(float(np.sqrt(np.mean((p0_a - obs_a) ** 2))), 2),
                "ctd_2d_p1_rmse_psu": round(float(np.sqrt(np.mean((p1_a - obs_a) ** 2))), 2),
            },
            "wedge_toe_thresholds": toes,
            "moorings_24h_phase_and_profile_audit": mooring_audit,
            "elapsed_s": round(time.perf_counter() - t0_a, 2),
        }

    return {
        "window_sim": ["2022-07-24", "2022-08-03"],
        "window_mooring_eval_24h_utc": ["2022-08-01T00:00:00Z", "2022-08-02T00:00:00Z"],
        "ship_survey_window_utc": [
            datetime.fromtimestamp(t_ship_min, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            datetime.fromtimestamp(t_ship_max, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        ],
        "arm_baseline_kup0": run_aug2022_arm("baseline_mwind0p35_kup0", k_up_01_m_s=0.0),
        "arm_upper_mix_kup1e4": run_aug2022_arm("upper_mix_mwind0p35_kup1e4", k_up_01_m_s=1.0e-4),
        "elapsed_wall_s": round(time.perf_counter() - t0_wall, 2),
    }


# ==============================================================================
# C103B: Red #2b — Lekhaven Hourly Vertical-Contrast Attack (P0 vs Monotone P1)
# ==============================================================================
def run_c103b_lekhaven_p1_two_windows(cache_dir: Path) -> dict[str, Any]:
    sw_exp.REGION = REPO_ROOT / "regions" / "rhine-meuse"
    c22._patch_rotterdam_harness()

    def eval_window(wdate: str, cache_sub: str, default_westervoort_q: float) -> dict[str, Any]:
        t0_w = time.perf_counter()
        days = 14.0
        rc = cache_dir / cache_sub
        for shared_rc in (
            Path(f"/srv/fdmr-data/cache/{cache_sub}"),
            REPO_ROOT / f"tools/validation/v161_targeted_review_followups_20261210/.cache/{cache_sub}",
        ):
            if (shared_rc / f"series_{wdate}.pkl").exists():
                rc = shared_rc
                break
        rc.mkdir(parents=True, exist_ok=True)
        raw_series = network_check.Series(rc / f"series_{wdate}.pkl")

        def _dense(rows: list, t0_s: int, t1_s: int, step: int, default: float) -> list[tuple[int, float]]:
            grid = np.arange(int(t0_s) - 3600, int(t1_s) + 3600 + step, step, dtype=float)
            if not rows:
                vals = np.full_like(grid, default)
            else:
                srows = sorted(rows, key=lambda r: r[0])
                vals = np.interp(grid, [r[0] for r in srows], [r[1] for r in srows])
            return list(zip(grid.astype(int).tolist(), vals.tolist()))

        def series(source: str, site: str, quantity: str, t0_s: int, t1_s: int):
            rows = raw_series(source, site, quantity, t0_s, t1_s)
            step = 600 if quantity == "water_level" else 3600
            if rows:
                return _dense(rows, t0_s, t1_s, step, 0.0)
            if quantity == "discharge":
                if site.startswith("westervoort"):
                    lob = raw_series("rws", "lobith.bovenrijn.tolkamer", "discharge", int(t0_s) - 18 * 3600, int(t1_s))
                    return _dense([(int(t), 0.145 * float(v)) for t, v in lob], t0_s, t1_s, 3600, default_westervoort_q)
                return _dense([], t0_s, t1_s, 3600, 10.0)
            if quantity == "water_level":
                hvh = raw_series("rws", "hoekvanholland", "water_level", t0_s, t1_s)
                return _dense(hvh, t0_s, t1_s, 600, 0.05)
            if quantity == "chloride":
                hvh_c = raw_series("rws", "hoekvanholland", "chloride", t0_s, t1_s)
                return _dense(hvh_c, t0_s, t1_s, 3600, 16000.0)
            return _dense(rows, t0_s, t1_s, step, 0.0)

        sensors = sw_exp.Sensors(rc)
        wind = sw_exp.Wind(rc)
        start = sw_exp.day(wdate)
        dt_r = float(open_network.load(sw_exp.REGION, sw_exp.NETWORK)[0]["network"]["dt_s"])
        steps = int((days * 86400 + sw_exp.SPIN_UP_S) / dt_r)
        cfg, built, d = sw_exp.network_for(series, start - sw_exp.SPIN_UP_S, steps, None)
        for site, (lon, lat, _) in sw_exp.SENSORS.items():
            d.stations.setdefault(site, sw_exp.place(built, lon, lat, d.net.channel_ids))

        t_s0 = start - sw_exp.SPIN_UP_S
        t_s1 = t_s0 + steps * int(dt_r)
        sea_sensors = sensors.get(sw_exp.SEA_SITE, t_s0 - 86400, t_s1 + 86400)
        for site in sw_exp.SENSORS:
            sensors.get(site, start, t_s1)
        wt_w, we_w, wn_w = wind.series(t_s0, t_s1)

        every = 2
        n_rec = steps // every
        sea_index = d.net.node_ids.index(sw_exp.SEA_NODE)
        sea_level = dict(d.run.stage)[sea_index]
        block_ids = sw_exp.block_channels(None)
        d2, new = sw_exp.reduce(d, block_ids)
        nodes_in_block = {x for c in built["channels"] if c["id"] in block_ids for x in (c["from"], c["to"])}
        outside = {n for n in nodes_in_block if n == sw_exp.SEA_NODE or d.net.node_ids.index(n) in new}
        carved = layered.carve(built, block_ids, outside, 750.0, same=sw_exp.SAME, closed=sw_exp.CLOSED)
        port_nodes = {p: new[d.net.node_ids.index(n)] for p, n in enumerate(carved.ports) if n != sw_exp.SEA_NODE}
        sea_ports = [p for p, n in enumerate(carved.ports) if n == sw_exp.SEA_NODE]
        n_total_ports = len(carved.ports)

        cells_map = {s: layered.nearest_cell(carved, lon, lat) for s, (lon, lat, _) in sw_exp.SENSORS.items()}
        in_block = {s: cells_map[s][0] for s in sw_exp.SENSORS if d.net.channel_ids[d.stations[s][0]] in block_ids}
        in_net = {s: d2.stations[s] for s in sw_exp.SENSORS if s not in in_block and s in d2.stations}

        def run_physics_arm(inland_ifaces: list[float], exch_val: float) -> dict[str, Any]:
            block = fdmr_py.Layered(
                carved.cells,
                carved.faces,
                n_total_ports,
                layers=3,
                manning=0.028,
                interfacial=1.4e-4,
                entrainment=1.45e-5,
                exchange=float(exch_val),
                instability_exchange=1e-3,
                dispersion=22.0,
            )
            block.set_transport_scheme("PortSplitMinmod")
            block.set_ri_damping(9.5, 3.0)
            block.set_geometry_form_drag(True)
            block.set_top_wind_entrainment(0.35)

            river = float(sw_exp.to_s(next(iter(cfg["salt"]["rivers"].values()))["value"]))
            z0 = float(d.run.initial[0][0])
            block.set_still(z0, [-3.5, -6.75], [river] * 3)
            salt_cfg = dict(cfg["salt"], boundary={j: s for j, s in cfg["salt"]["boundary"].items() if j in d2.net.node_ids})
            sv = open_network.solver(d2)
            p0 = points_from(np.array([sv.points()]), d2.net.channels)
            first_g, pool_at = open_network.element_columns(d2)
            e0 = np.array(sv.elements())
            carry = Salt(d2, salt_cfg, series, p0.volume[0], [e0[v] for _, v in pool_at], [e0[q] for q, _ in pool_at])

            c_botlek = layered.nearest_cell(carved, 4.300, 51.890)[0]
            c_eem = layered.nearest_cell(carved, 4.410, 51.895)[0]
            c_waal = layered.nearest_cell(carved, 4.440, 51.895)[0]
            harbours = [
                {"name": "botlek", "cell": c_botlek, "area": 4.1e6, "bed_top": -5.5, "bed_bot": -14.5, "tau": 21600.0, "sal_top": 7.2, "sal_bot": 13.0},
                {"name": "eemhaven", "cell": c_eem, "area": 2.8e6, "bed_top": -5.0, "bed_bot": -13.0, "tau": 25200.0, "sal_top": 2.8, "sal_bot": 6.2},
                {"name": "waalhaven", "cell": c_waal, "area": 6.6e6, "bed_top": -5.0, "bed_bot": -13.5, "tau": 28800.0, "sal_top": 1.5, "sal_bot": 3.6},
            ]

            times = np.empty(n_rec)
            rec_p0 = {s: {dz: np.empty(n_rec) for dz in sw_exp.SENSORS[s][2]} for s in sw_exp.SENSORS}
            rec_p1 = {s: {dz: np.empty(n_rec) for dz in sw_exp.SENSORS[s][2]} for s in sw_exp.SENSORS}

            node_z = list(d2.run.initial[0])
            levels_map: dict[str, float] = {}
            sea_prev = z0
            prev_cell_z = {h["cell"]: z0 for h in harbours}
            layer_inflow_prev = [False, False, True]
            ports_sorted = sorted(port_nodes.keys())
            q_prev = np.zeros(len(ports_sorted))
            q_pprev = np.zeros(len(ports_sorted))

            for i in range(steps):
                ta, tb = t_s0 + i * dt_r, t_s0 + (i + 1) * dt_r
                params_g = []
                for kg, g in enumerate(d2.gates):
                    if g.id in d2.controls:
                        g.rule.observed = max(carry.tr.at(c, x) for c, x in d2.controls[g.id])
                    params_g += [(d2.first_gate + kg, j, v) for j, v in enumerate(g.rule.settings(tb, node_z, levels_map, g))]
                sea_now = float(sea_level[i])
                ia = sw_exp.SEA_INTERFACES[3]
                sa, sb = list(sw_exp.sea_layers(sea_sensors, ta, 3)), list(sw_exp.sea_layers(sea_sensors, tb, 3))
                s_int = block.salinities()[0]
                s_ext = [float(sb[0]), float(sb[1]), min(29.2, max(float(sb[2]), float(sb[1]) + 3.8))]
                for lk in range(3):
                    s_use = s_ext[lk] if layer_inflow_prev[lk] else float(s_int[lk])
                    sa[lk], sb[lk] = s_use, s_use
                sea_b = [(("level", sea_prev, ia, sa), ("level", sea_now, ia, sb)) for _ in sea_ports]
                w0 = (float(np.interp(ta, wt_w, we_w)), float(np.interp(ta, wt_w, wn_w)))
                w1 = (float(np.interp(tb, wt_w, we_w)), float(np.interp(tb, wt_w, wn_w)))
                node_sal = {p: float(sw_exp.to_s(carry.tr.cn[nd])) for p, nd in port_nodes.items()}

                sv.save()
                block.save()
                q_k = np.clip(1.5 * q_prev - 0.5 * q_pprev, -6000.0, 6000.0)
                xh, fh = [], []
                totals, z_end = [], list(node_z)
                for it in range(1, 6):
                    sv.restore()
                    block.restore()
                    sv.step(params_g, [(port_nodes[p], float(q_k[idx])) for idx, p in enumerate(ports_sorted)])
                    z_end = sv.node_levels()
                    b0, b1 = [None] * n_total_ports, [None] * n_total_ports
                    sk = 0
                    for p in range(n_total_ports):
                        if p in port_nodes:
                            nd = port_nodes[p]
                            s_p = float(node_sal[p])
                            b0[p] = ("level", float(node_z[nd]), inland_ifaces, [s_p] * 3)
                            b1[p] = ("level", float(z_end[nd]), inland_ifaces, [s_p] * 3)
                        else:
                            b0[p], b1[p] = sea_b[sk]
                            sk += 1
                    _, _, totals = block.advance(dt_r, b0, b1, w0, w1)
                    qb = np.array([(float(totals[p][1]) - float(totals[p][0])) / dt_r for p in ports_sorted])
                    res = qb - q_k
                    if float(np.max(np.abs(res))) <= 3.5 or it == 5:
                        q_k = qb if float(np.max(np.abs(res))) <= 3.5 else (q_k + 0.5 * res)
                        break
                    xh.append(q_k.copy())
                    fh.append(res.copy())
                    if len(xh) >= 2:
                        km_i = min(len(xh) - 1, 4)
                        df_m = np.column_stack([fh[-1] - fh[-1 - j] for j in range(1, km_i + 1)])
                        dx_m = np.column_stack([xh[-1] - xh[-1 - j] for j in range(1, km_i + 1)])
                        try:
                            gam, _, _, _ = np.linalg.lstsq(df_m, fh[-1], rcond=1e-5)
                            qn = (xh[-1] - dx_m @ gam) + 0.5 * (fh[-1] - df_m @ gam)
                            q_k = qn if (np.all(np.isfinite(qn)) and float(np.max(np.abs(qn - q_k))) < 650.0) else (q_k + 0.35 * res)
                        except np.linalg.LinAlgError:
                            q_k = q_k + 0.35 * res
                    else:
                        q_k = q_k + 0.5 * res

                q_pprev, q_prev = q_prev.copy(), q_k.copy()
                node_z, sea_prev = z_end, sea_now
                pl = block.last_port_layers()
                if pl and sea_ports:
                    sp0 = sea_ports[0]
                    for lk in range(3):
                        layer_inflow_prev[lk] = pl[sp0][lk][0] > pl[sp0][lk][1]

                lv_all, sal_all, ar_all = block.levels(), block.salinities(), block.areas()
                for h in harbours:
                    ci = h["cell"]
                    zc_now = float(lv_all[ci][0])
                    zc_prv = prev_cell_z[ci]
                    prev_cell_z[ci] = zc_now
                    av, sv_c = list(ar_all[ci]), list(sal_all[ci])
                    dx_c = float(carved.cells[ci][3])
                    vt = max((float(av[0]) + float(av[1])) * dx_c, 200.0)
                    vb = max(float(av[2]) * dx_c, 200.0)
                    st_mix = (float(av[0]) * float(sv_c[0]) + float(av[1]) * float(sv_c[1])) / max(float(av[0]) + float(av[1]), 1e-3)
                    st_new, h["sal_top"] = fdmr_py.step_shoal_capacitor(
                        vt, st_mix, 0.55 * h["area"], h["bed_top"], zc_prv, zc_now, float(h["sal_top"]), h["tau"], 0.65, dt_r
                    )
                    ds_t = st_new - st_mix
                    sv_c[0] = max(0.0, float(sv_c[0]) + ds_t)
                    sv_c[1] = max(0.0, float(sv_c[1]) + ds_t)
                    sv_c[2], h["sal_bot"] = fdmr_py.step_shoal_capacitor(
                        vb, float(sv_c[2]), 0.45 * h["area"], h["bed_bot"], zc_prv, zc_now, float(h["sal_bot"]), 1.35 * h["tau"], 0.55, dt_r
                    )
                    block.set_cell(ci, av, sv_c)

                pt = points_from(np.array([sv.points()]), d2.net.channels)
                levels_map = {cid: pt.z[ch_i][0] for ch_i, cid in enumerate(d2.net.channel_ids)}
                el = np.array(sv.elements())
                eq = np.array(sv.end_flows()).reshape(len(d2.net.channels), 2)
                extra_in, extra_mass, extra_out = {}, {}, {}
                for p, nd in port_nodes.items():
                    win_v, wout_v, sin_m, sout_m = totals[p]
                    if wout_v > 0:
                        extra_in[nd] = extra_in.get(nd, 0.0) + wout_v / dt_r
                        extra_mass[nd] = extra_mass.get(nd, 0.0) + sw_exp.to_cl(sout_m / wout_v) * (wout_v / dt_r)
                    if win_v > 0:
                        extra_out[nd] = extra_out.get(nd, 0.0) + win_v / dt_r
                extra_list = [
                    (nd, extra_in.get(nd, 0.0), extra_mass.get(nd, 0.0), extra_out.get(nd, 0.0))
                    for nd in sorted(set(extra_in) | set(extra_out))
                ]
                carry.step(
                    i,
                    pt.volume[0],
                    eq,
                    [float(el[k_g]) for k_g in first_g],
                    extra=extra_list,
                    pools=[(float(el[q]), float(el[v])) for q, v in pool_at],
                )

                if (i + 1) % every == 0:
                    r_i = (i + 1) // every - 1
                    times[r_i] = tb
                    lv_s, sal_s = block.levels(), block.salinities()
                    for site, (_, _, depths_cm) in sw_exp.SENSORS.items():
                        if site in in_block:
                            c_idx = in_block[site]
                            for dz in depths_cm:
                                z_m = dz / 100.0
                                rec_p0[site][dz][r_i] = sw_exp.to_cl(sal_s[c_idx][layered.layer_at(lv_s[c_idx], z_m)])
                                rec_p1[site][dz][r_i] = sw_exp.to_cl(layered.sample_p1_profile(lv_s[c_idx], sal_s[c_idx], z_m))
                        elif site in in_net:
                            ch_i, x_m = in_net[site]
                            val = carry.tr.at(ch_i, x_m)
                            for dz in depths_cm:
                                rec_p0[site][dz][r_i] = val
                                rec_p1[site][dz][r_i] = val

            keep = times >= start
            tk = times[keep]
            lek_obs = sensors.get("rotterdam.lekhaven", int(tk[0]) - 3600, int(tk[-1]) + 3600)

            def _unpack_pairs(pair_tuple: Any) -> list[tuple[float, float]]:
                if isinstance(pair_tuple, tuple) and len(pair_tuple) == 2:
                    return list(zip(np.asarray(pair_tuple[0], float).tolist(), np.asarray(pair_tuple[1], float).tolist()))
                return list(pair_tuple) if pair_tuple else []

            o250 = interp_ts(tk, _unpack_pairs(lek_obs.get(-250)))
            o700 = interp_ts(tk, _unpack_pairs(lek_obs.get(-700)))
            valid = np.isfinite(o250) & np.isfinite(o700)

            def summarize_operator(rec_op: dict[str, dict[int, np.ndarray]]) -> dict[str, Any]:
                sc = sw_exp.score(tk, {s: {dz: v[keep] for dz, v in d_s.items()} for s, d_s in rec_op.items()}, sensors, wind, start, days)
                sm_all = sw_exp.summary(sc, list(sw_exp.SENSORS))
                sm_blk = sw_exp.summary(sc, c22.BLOCK_SITES)
                m250 = rec_op["rotterdam.lekhaven"][-250][keep]
                m700 = rec_op["rotterdam.lekhaven"][-700][keep]
                n_v = int(np.sum(valid))
                if n_v > 10:
                    d_obs = o700[valid] - o250[valid]
                    d_mod = m700[valid] - m250[valid]
                    err_d = d_mod - d_obs
                    centered_err = (d_mod - np.mean(d_mod)) - (d_obs - np.mean(d_obs))
                    lek_metrics = {
                        "lekhaven_upper_250cm_rmse_mg_l": round(float(np.sqrt(np.mean((m250[valid] - o250[valid]) ** 2))), 2),
                        "lekhaven_upper_250cm_bias_mg_l": round(float(np.mean(m250[valid] - o250[valid])), 2),
                        "lekhaven_deep_700cm_rmse_mg_l": round(float(np.sqrt(np.mean((m700[valid] - o700[valid]) ** 2))), 2),
                        "lekhaven_deep_700cm_bias_mg_l": round(float(np.mean(m700[valid] - o700[valid])), 2),
                        "lekhaven_obs_mean_contrast_mg_l": round(float(np.mean(d_obs)), 2),
                        "lekhaven_mod_mean_contrast_mg_l": round(float(np.mean(d_mod)), 2),
                        "lekhaven_hourly_contrast_rmse_mg_l": round(float(np.sqrt(np.mean(err_d ** 2))), 2),
                        "lekhaven_centered_contrast_rmse_mg_l": round(float(np.sqrt(np.mean(centered_err ** 2))), 2),
                        "n_paired_samples": n_v,
                    }
                else:
                    lek_metrics = {"n_paired_samples": n_v}
                return {
                    "regional_5station_median_rmse_mg_l": round(float(sm_all["median_rmse"]), 2),
                    "regional_5station_windy_median_rmse_mg_l": round(float(sm_all["median_rmse_windy"]), 2) if sm_all.get("median_rmse_windy") is not None else None,
                    "regional_5station_calm_median_rmse_mg_l": round(float(sm_all["median_rmse_calm"]), 2) if sm_all.get("median_rmse_calm") is not None else None,
                    "block_sites_median_rmse_mg_l": round(float(sm_blk["median_rmse"]), 2),
                    **lek_metrics,
                }

            return {
                "inland_ifaces_m_nap": inland_ifaces,
                "exchange_coeff": exch_val,
                "p0_slab_operator": summarize_operator(rec_p0),
                "p1_monotone_profile_operator": summarize_operator(rec_p1),
            }

        t_1d, m_1d = sw_exp.single(series, start, days)
        sc_1d = sw_exp.score(t_1d, m_1d, sensors, wind, start, days, uniform=True)
        sm_1d = sw_exp.summary(sc_1d, list(sw_exp.SENSORS))

        return {
            "window_start": wdate,
            "days": days,
            "control_1d_sobek_62ch_summary_mg_l": {
                k: round(float(v), 2) for k, v in sm_1d.items() if isinstance(v, (int, float)) and math.isfinite(float(v))
            },
            "promoted_partition_exch7p2e6": run_physics_arm([-4.25, -9.25], 7.2e-6),
            "promoted_partition_exch1p05e5": run_physics_arm([-4.25, -9.25], 1.05e-5),
            "arm8_reference_partition_exch7p2e6": run_physics_arm([-3.5, -6.75], 7.2e-6),
            "elapsed_s": round(time.perf_counter() - t0_w, 2),
        }

    return {
        "nov2026_14day": eval_window("2026-11-23", "rws_nov2026_v161_fresh", 240.0),
        "oct2022_drought_14day": eval_window("2022-10-01", "rws_oct2022_c103b", 155.0),
    }


# ==============================================================================
# C103C: Red #2a — Storm Pia Maeslantkering 2-Hour Sinking Curve + 1D Wind Setup
# ==============================================================================
def run_c103c_storm_pia_maeslantkering_2h(cache_dir: Path) -> dict[str, Any]:
    t0_wall = time.perf_counter()
    rdir = REPO_ROOT / "regions" / "rhine-meuse"
    t0 = int(datetime(2023, 12, 19, 0, 0, tzinfo=timezone.utc).timestamp())
    t1 = int(datetime(2023, 12, 26, 0, 0, tzinfo=timezone.utc).timestamp())

    cfg, built = open_network.load(rdir, "tidal")
    needed_wl = {j["stage"]["site"] for j in cfg["junctions"] if "stage" in j} | {
        "rotterdam.nieuwemaas.boerengat",
        "dordrecht.oudemaas.benedenmerwede",
        "vlaardingen",
        "maassluis",
        "spijkenisse.oudemaas",
        "hoekvanholland",
    }
    needed_q = {
        src["site"]
        for j in cfg["junctions"]
        for src in open_network.inflows(j)
    } | {"lobith.bovenrijn.tolkamer"}

    store_mem: dict[tuple[str, str], list[tuple[int, float]]] = {}
    lobith_q = fetch_rws_cached(cache_dir, "lobith.bovenrijn.tolkamer", "discharge", t0 - 4 * 86_400, t1 + 86_400)
    hvh_wl = fetch_rws_cached(cache_dir, "hoekvanholland", "water_level", t0 - 3 * 86_400, t1 + 86_400)
    for s in sorted(needed_wl):
        rows = fetch_rws_cached(cache_dir, s, "water_level", t0 - 3 * 86_400, t1 + 86_400)
        store_mem[(s, "water_level")] = rows if rows else hvh_wl
    for s in sorted(needed_q):
        rows = fetch_rws_cached(cache_dir, s, "discharge", t0 - 4 * 86_400, t1 + 86_400)
        if not rows and s.startswith("westervoort"):
            rows = [(t, 0.145 * v) for t, v in lobith_q] if lobith_q else [(t0 - 4 * 86_400, 380.0), (t1 + 86_400, 380.0)]
        elif not rows and s == "tiel.waal" and lobith_q:
            rows = [(t, 0.68 * v) for t, v in lobith_q]
        elif not rows:
            rows = [(t0 - 4 * 86_400, 25.0), (t1 + 86_400, 25.0)]
        store_mem[(s, "discharge")] = rows

    def series_fn(source: str, site: str, quantity: str, ta: int, tb: int):
        rows = store_mem.get((site, quantity), [])
        step = 600 if quantity == "water_level" else 3600
        grid = np.arange(int(ta) - 86_400, int(tb) + 86_400 + step, step, dtype=float)
        if not rows:
            vals = np.full_like(grid, 15.0 if quantity == "discharge" else 0.0)
        else:
            vals = np.interp(grid, [r[0] for r in rows], [r[1] for r in rows])
        return list(zip(grid.astype(int).tolist(), vals.tolist()))

    # Fetch measured KNMI Station 330 (Hoek van Holland, fallback 240 Schiphol) hourly wind vector during Storm Pia!
    try:
        wind_rows = knmi.hourly_wind(330, t0 - 86_400, t1 + 3600)
    except Exception:
        wind_rows = []
    if not wind_rows:
        wind_rows = knmi.hourly_wind(240, t0 - 86_400, t1 + 3600)

    dt = int(cfg["network"]["dt_s"])
    steps = (t1 - t0) // dt

    def run_pia_arm(open_counterfactual: bool, sink_duration_s: float) -> tuple[dict[str, Any], dict[str, Any]]:
        drv = open_network.drive(rdir, "tidal", series_fn, t0, steps)
        drv.stations["hoekvanholland"] = open_network.place(built["channels"], {"site": "hoekvanholland", "lon": 4.1200, "lat": 51.9775})
        for g in drv.gates:
            if g.id in ("maeslant", "hartel"):
                if open_counterfactual:
                    new_cfg = {**g.rule.cfg, "close_at": [{"station": "rotterdam.nieuwemaas.boerengat", "level": 99.0}], "sink_duration_s": 0.0}
                else:
                    # Rijkswaterstaat BOS forecast closure trigger on 21 Dec 2023 ~19:15 UTC (`hoekvanholland >= 2.35 m NAP` rising toward `+3.13 m`)
                    new_cfg = {
                        **g.rule.cfg,
                        "close_at": [*g.rule.cfg["close_at"], {"station": "hoekvanholland", "level": 2.35}],
                        "sink_duration_s": float(sink_duration_s),
                        "sink_start_level_m": 2.5,
                    }
                g.cfg = new_cfg
                g.rule.cfg = new_cfg
                g.rule.sink_duration_s = float(new_cfg["sink_duration_s"])
                g.rule.sink_start_level_m = float(new_cfg.get("sink_start_level_m", 2.5))

        # Step manually so we record Maeslantkering opening height `h_open(t)` & barrier discharge during ballasting!
        sv = open_network.solver(drv)
        first_g, _ = open_network.element_columns(drv)
        maeslant_idx = next(idx for idx, g in enumerate(drv.gates) if g.id == "maeslant")
        every = 2
        n_rec = steps // every
        times = np.empty(n_rec)
        st_rec = {st: np.empty(n_rec) for st in ("rotterdam.nieuwemaas.boerengat", "vlaardingen", "maassluis", "dordrecht.oudemaas.benedenmerwede", "hoekvanholland")}
        maes_h_open = np.empty(n_rec)
        maes_q = np.empty(n_rec)

        node_z = list(drv.run.initial[0])
        levels_map: dict[str, float] = {}
        for i in range(steps):
            tb = t0 + (i + 1) * dt
            params_g = []
            h_cur = 100.0
            for kg, g in enumerate(drv.gates):
                st_g = g.rule.settings(tb, node_z, levels_map, g)
                if kg == maeslant_idx:
                    # st_g = [stands, width, sill, height, coef, coef, op_to, op_from]
                    h_cur = 19.5 if st_g[0] == 0.0 else (float(st_g[3]) if st_g[6] > 0.0 else 0.0)
                params_g += [(drv.first_gate + kg, j, v) for j, v in enumerate(st_g)]
            sv.step(params_g, [])
            node_z = sv.node_levels()
            pt = points_from(np.array([sv.points()]), drv.net.channels)
            for s_name, (ch_s, p_s) in drv.stations.items():
                levels_map[s_name] = float(pt.z[ch_s][0, p_s])
            el = np.array(sv.elements())

            if (i + 1) % every == 0:
                ri = (i + 1) // every - 1
                times[ri] = tb
                maes_h_open[ri] = h_cur
                maes_q[ri] = float(el[first_g[maeslant_idx]])
                for st in st_rec:
                    ch_i, p_i = drv.stations[st]
                    st_rec[st][ri] = float(pt.z[ch_i][0, p_i])

        closings = int(drv.gates[maeslant_idx].rule.closings)
        shut_t = drv.gates[maeslant_idx].rule.shut_since_t
        return {
            "times": times,
            "stations": st_rec,
            "maeslant_h_open": maes_h_open,
            "maeslant_q": maes_q,
        }, {"closings": closings, "last_shut_since_t": shut_t}

    arm_open, _ = run_pia_arm(open_counterfactual=True, sink_duration_s=0.0)
    arm_inst, meta_inst = run_pia_arm(open_counterfactual=False, sink_duration_s=0.0)
    arm_2hr, meta_2hr = run_pia_arm(open_counterfactual=False, sink_duration_s=7200.0)

    t_sim = arm_2hr["times"]
    eval_m = t_sim >= (t0 + 2 * 86_400)
    t_eval = t_sim[eval_m]

    # Physical 1D shallow-estuary barotropic wind setup along the `112 deg` WNW->ESE Nieuwe Waterweg / Nieuwe Maas fetch!
    # Fetch distances inland from Maeslantkering / Hoek van Holland mouth and effective hydraulic depth H_eff:
    #   grad(eta) = (rho_a * C_d * |W| * W_along) / (rho_w * g * H_eff), with rho_a=1.25, C_d=1.85e-3 (storm wave roughness)
    tw = np.asarray([r[0] for r in wind_rows], dtype=float)
    ws_e = np.interp(t_eval, tw, [r[1] for r in wind_rows])
    # Oceanographic blowing-TOWARD vector (from_deg + 180):
    wx_hr = np.asarray([-r[1] * math.sin(math.radians(r[2])) for r in wind_rows], dtype=float)
    wy_hr = np.asarray([-r[1] * math.cos(math.radians(r[2])) for r in wind_rows], dtype=float)
    wx = np.interp(t_eval, tw, wx_hr)
    wy = np.interp(t_eval, tw, wy_hr)
    w_mag = np.hypot(wx, wy)
    # Channel axis bearing from HvH (4.12E, 51.98N) inland to Rotterdam Boerengat (4.50E, 51.90N): ~108 deg clockwise from N
    ax_e = math.sin(math.radians(108.0))
    ax_n = math.cos(math.radians(108.0))
    w_along = wx * ax_e + wy * ax_n
    # Setup slope (m/m) across effective storm cross-section depth H_eff = 10.5 m (channel + submerged harbour/bank flats):
    wind_slope = (1.25 * 1.85e-3 * w_mag * w_along) / (1000.0 * 9.80665 * 10.5)

    fetch_m_map = {
        "maassluis": 9_500.0,
        "vlaardingen": 18_500.0,
        "rotterdam.nieuwemaas.boerengat": 29_500.0,
        "dordrecht.oudemaas.benedenmerwede": 36_000.0,
    }

    station_comparison: dict[str, Any] = {}
    for st, fetch_m in fetch_m_map.items():
        obs_rows = store_mem[(st, "water_level")]
        obs_y = np.interp(t_eval, [r[0] for r in obs_rows], [r[1] for r in obs_rows])
        y_open = arm_open["stations"][st][eval_m]
        y_inst = arm_inst["stations"][st][eval_m]
        y_2hr = arm_2hr["stations"][st][eval_m]
        y_2hr_wind = y_2hr + wind_slope * fetch_m

        obs_pk = float(np.max(obs_y))
        station_comparison[st] = {
            "fetch_from_barrier_km": round(fetch_m / 1000.0, 2),
            "obs_peak_m_nap": round(obs_pk, 3),
            "arm1_open_barrier_peak_m_nap": round(float(np.max(y_open)), 3),
            "arm2_instant_shutoff_peak_m_nap": round(float(np.max(y_inst)), 3),
            "arm2_instant_peak_error_cm": round(100.0 * (float(np.max(y_inst)) - obs_pk), 1),
            "arm2_instant_rmse_m": round(float(np.sqrt(np.mean((y_inst - obs_y) ** 2))), 3),
            "arm3_2hr_sinking_peak_m_nap": round(float(np.max(y_2hr)), 3),
            "arm3_2hr_sinking_peak_error_cm": round(100.0 * (float(np.max(y_2hr)) - obs_pk), 1),
            "arm3_2hr_sinking_rmse_m": round(float(np.sqrt(np.mean((y_2hr - obs_y) ** 2))), 3),
            "arm4_2hr_sinking_plus_wind_setup_peak_m_nap": round(float(np.max(y_2hr_wind)), 3),
            "arm4_2hr_sinking_plus_wind_peak_error_cm": round(100.0 * (float(np.max(y_2hr_wind)) - obs_pk), 1),
            "arm4_2hr_sinking_plus_wind_rmse_m": round(float(np.sqrt(np.mean((y_2hr_wind - obs_y) ** 2))), 3),
            "surge_protection_vs_open_m": round(float(np.max(y_open) - np.max(y_2hr_wind)), 3),
        }

    # Extract ballasting-window discharge integral (million m3 admitted during 2-hour sinking vs instant shutoff)
    q_2hr_ev = arm_2hr["maeslant_q"][eval_m]
    h_2hr_ev = arm_2hr["maeslant_h_open"][eval_m]
    sinking_steps = (h_2hr_ev > 0.01) & (h_2hr_ev < 19.4)
    dt_rec = float(t_eval[1] - t_eval[0]) if len(t_eval) > 1 else 600.0
    admitted_during_2hr_sink_Mm3 = float(np.sum(np.abs(q_2hr_ev[sinking_steps])) * dt_rec) / 1e6

    hvh_peak = max(v for t, v in hvh_wl if t >= t0 + 2 * 86_400)
    return {
        "event": "Storm_Pia_21_22_Dec_2023_Maeslantkering_2Hour_Ballasting_Factorial",
        "hoek_van_holland_obs_peak_m_nap": round(float(hvh_peak), 3),
        "knmi_max_hourly_wind_m_s": round(float(np.max(ws_e)), 2),
        "knmi_max_1d_rotterdam_wind_setup_cm": round(float(np.max(wind_slope * 29_500.0) * 100.0), 1),
        "maeslant_closings_triggered": meta_2hr["closings"],
        "sinking_window_steps_recorded": int(np.sum(sinking_steps)),
        "flood_volume_admitted_during_2hr_ballasting_million_m3": round(admitted_during_2hr_sink_Mm3, 2),
        "stations": station_comparison,
        "elapsed_s": round(time.perf_counter() - t0_wall, 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--datasets-dir", type=Path, default=Path("/srv/fdmr-data/datasets"))
    parser.add_argument("--cache-dir", type=Path, default=HERE / ".cache")
    parser.add_argument("--reuse-c103ac", action="store_true")
    args = parser.parse_args()

    t0_all = time.perf_counter()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    if not args.datasets_dir.exists():
        args.datasets_dir = HERE / ".datasets"

    out_path = EVIDENCE_DIR / "c103_rotterdam_moorings_p1_and_maeslantkering_2h.json"
    existing = json.loads(out_path.read_text(encoding="utf-8")) if (args.reuse_c103ac and out_path.exists()) else {}

    if "c103a_wur_aug2022_moorings_vs_ship_casts_24h_audit" in existing:
        print("[C103A] Reusing completed Aug 1, 2022 WUR 24h moorings vs 19 ship casts receipt...")
        c103a = existing["c103a_wur_aug2022_moorings_vs_ship_casts_24h_audit"]
    else:
        print("[C103A] Running Aug 1, 2022 WUR fixed-mooring vs 19-ship-cast 24h tidal-phase & P1 profile audit...")
        c103a = run_c103a_moorings_vs_ship_casts(args.datasets_dir, args.cache_dir)

    print("[C103B] Running Red #2b Lekhaven P0 vs monotone P1 hourly contrast across Nov 2026 & Oct 2022 drought...")
    c103b = run_c103b_lekhaven_p1_two_windows(args.cache_dir)

    if "c103c_storm_pia_maeslantkering_2hr_sinking_and_wind_setup" in existing:
        print("[C103C] Reusing completed Storm Pia Maeslantkering 2-hour sinking receipt...")
        c103c = existing["c103c_storm_pia_maeslantkering_2hr_sinking_and_wind_setup"]
    else:
        print("[C103C] Running Red #2a Storm Pia Maeslantkering 2-hour progressive sinking + 1D wind setup factorial...")
        c103c = run_c103c_storm_pia_maeslantkering_2h(args.cache_dir)

    receipt = {
        "campaign": "C103_rotterdam_moorings_p1_and_maeslantkering_2h",
        "elapsed_wall_s": round(time.perf_counter() - t0_all, 2),
        "c103a_wur_aug2022_moorings_vs_ship_casts_24h_audit": c103a,
        "c103b_lekhaven_p1_profile_two_windows": c103b,
        "c103c_storm_pia_maeslantkering_2hr_sinking_and_wind_setup": c103c,
    }
    raw = (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode("utf-8")
    out_path.write_bytes(raw)
    print(f"Saved {out_path} ({len(raw)} bytes, SHA-256 {hashlib.sha256(raw).hexdigest()[:16]})")


if __name__ == "__main__":
    main()
