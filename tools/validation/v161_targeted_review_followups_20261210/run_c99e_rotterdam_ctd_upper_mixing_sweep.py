"""Campaign C99E — Rotterdam Aug 1, 2022 WUR Ship CTD Upper-Interface Mixing Sweep.

Addresses Reviewer Priority 5 on `v1.6.0` (`9fa11148`):
  In `C95C`, the 3-layer Rotterdam model caught the `10 psu` and `5 psu` drought wedge toe
  (`-1.23 km` and `0.00 km`) while overshooting the `25 psu` and `15 psu` near-mouth isohalines
  (`+4.12 km` and `+3.02 km`) and over-predicting the 19-cast top-to-bottom salinity contrast
  (`22.46 psu` vs `13.19 psu` observed) because modeled top-layer water stayed `4-6 psu` too fresh
  at `mdt_top` and `nma_top`.

  Here we freeze Hoek van Holland mouth boundary, river inflows, harbours, bottom interface (`1 <-> 2`),
  and the `62-channel + 11-pool + 10-gate` Dutch network across `2022-07-24..2022-08-03`, and vary
  ONLY upper-interface (`Layer 0 <-> Layer 1`) vertical mixing across two isolated mechanisms:
    - Series A (`m_wind` wind-stirring efficiency via `block.set_top_wind_entrainment(m_wind)`):
      `m_wind in [0.0, 0.35, 1.25, 2.50, 5.00]`, recording actual KNMI/RWS `U10` wind speeds during
      the calm Aug 1, 2022 drought afternoon (`u_*^3` scaling);
    - Series B (`k_up_01` upper-interface `Layer 0 <-> Layer 1` tidal-shear/diffusive exchange velocity
      in `m/s`, holding `m_wind = 0.35`, bottom `1 <-> 2` exchange, mouth, and river strictly frozen):
      `k_up_01 in [2.5e-5, 5.0e-5, 1.0e-4, 2.0e-4] m/s`, using exact volume-and-mass-conserving
      two-layer salt exchange strictly between `Layer 0` and `Layer 1`.

  Every arm is scored simultaneously across:
    1. All 5 wedge-toe thresholds (`25, 15, 10, 5, 2 psu` km from Hoek van Holland);
    2. 19-cast top-to-bottom contrast (`obs = 13.19 psu`) and contrast RMSE;
    3. 3,450-point 2D `(x, z, t)` ship CTD RMSE, bias, and correlation `r`;
    4. All simultaneous WUR SALTISolutions fixed moorings (`mdt_top/bot`, `nma_top/bot`, `eem_top/bot`, `por_mid/bot`).
"""
from __future__ import annotations

import csv
from datetime import datetime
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

WUR_4TU_URL = "https://data.4tu.nl/ndownloader/items/abc2eb1f-9291-44bd-9810-2ea0e98ae7eb/versions/2"
HVH_LON, HVH_LAT = 4.1200, 51.9775


def ensure_wur_2022_dir(datasets_dir: Path) -> Path:
    datasets_dir.mkdir(parents=True, exist_ok=True)
    extracted = datasets_dir / "wur_2022_extracted" / "SALTISolutions Salinity data Rhine-Meuse Delta 2022"
    if (extracted / "01_08_2022_ship_survey_ctd_transect5.csv").exists():
        return extracted

    outer_zip = datasets_dir / "wur_2022_rotterdam_ship.zip"
    if not outer_zip.exists() or outer_zip.stat().st_size < 100_000:
        req = urllib.request.Request(WUR_4TU_URL, headers={"User-Agent": "Sturgeon-v161-C99E"})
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
        raise FileNotFoundError("Could not locate 01_08_2022_ship_survey_ctd_transect5.csv in WUR 2022 archive")
    return csv_hit.parent


def approx_dist_from_hvh_km(lon: float, lat: float) -> float:
    dx_km = (lon - HVH_LON) * 111.32 * math.cos(math.radians(51.93))
    dy_km = (lat - HVH_LAT) * 110.54
    proj = 0.927 * dx_km - 0.375 * dy_km
    mag = math.hypot(dx_km, dy_km)
    return mag if proj >= 0.0 else -mag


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


def load_wur_moorings_aug1(wur_dir: Path, t0: float, t1: float) -> dict[str, dict[str, Any]]:
    specs = [
        ("mdt_top", "mdt_top.csv", "Time range", 13.05),
        ("mdt_bot", "mdt_bot.csv", "Time range", 13.05),
        ("nma_top", "nma_top.csv", "date_time", 17.90),
        ("nma_bot", "nma_bot.csv", "date_time", 17.90),
        ("eem_top", "eem_top.csv", "date_time", 22.05),
        ("eem_bot", "eem_bot.csv", "date_time", 22.05),
        ("por_mid", "por_mid.csv", "date_time", 28.45),
        ("por_bot", "por_bot.csv", "date_time", 28.45),
    ]
    out: dict[str, dict[str, Any]] = {}
    for tag, fn, tcol, dist_km in specs:
        fp = wur_dir / fn
        if not fp.exists():
            continue
        pts = []
        lon_v, lat_v = None, None
        with open(fp, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                ts = parse_iso_utc(r[tcol])
                if not (t0 - 900.0 <= ts <= t1 + 900.0):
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
            out[tag] = {
                "lon": lon_v,
                "lat": lat_v,
                "dist_hvh_km": dist_km,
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


def run_upper_mixing_sweep(datasets_dir: Path, cache_dir: Path) -> dict[str, Any]:
    t0_wall = time.perf_counter()
    for p in (
        str(REPO_ROOT / "python"),
        str(REPO_ROOT / "tools/validation/rhine_meuse_tidal"),
        str(REPO_ROOT / "tools/validation/salt_wedge"),
        str(REPO_ROOT / "tools/validation/ridamped_rotterdam3l_stamukhi_keel_c22_20261208"),
    ):
        if p not in sys.path:
            sys.path.insert(0, p)

    import fdmr_py
    from fdmr_plugins import layered, open_network
    from fdmr_plugins.open_network.salt import Salt
    from fdmr_plugins.tidal_network import points_from
    import check as network_check
    import experiment as sw_exp
    import run_c22 as c22

    sw_exp.REGION = REPO_ROOT / "regions" / "rhine-meuse"
    c22._patch_rotterdam_harness()

    wur_dir = ensure_wur_2022_dir(datasets_dir)
    ship_rows = load_ship_transect(wur_dir)
    t_ship_min = min(r["ts"] for r in ship_rows)
    t_ship_max = max(r["ts"] for r in ship_rows)
    wur_moor = load_wur_moorings_aug1(wur_dir, t_ship_min, t_ship_max)

    wdate = "2022-07-24"
    days = 10.0
    rc = cache_dir / "rws_aug2022_c99e"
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
    for site in sw_exp.SENSORS:
        sensors.get(site, start, t_s1)
    wt_w, we_w, wn_w = wind.series(t_s0, t_s1)

    w_grid = np.arange(start, t_s1, 300.0)
    u10_all = np.hypot(np.interp(w_grid, wt_w, we_w), np.interp(w_grid, wt_w, wn_w))
    ship_m = (w_grid >= t_ship_min - 3600.0) & (w_grid <= t_ship_max + 3600.0)
    wind_diagnostics = {
        "eval_10day_mean_u10_m_s": round(float(np.mean(u10_all)), 2),
        "eval_10day_max_u10_m_s": round(float(np.max(u10_all)), 2),
        "ship_survey_window_mean_u10_m_s": round(float(np.mean(u10_all[ship_m])), 2) if np.any(ship_m) else None,
    }

    unique_locs: dict[tuple[float, float], tuple[int, float]] = {}
    for r in ship_rows:
        k = (round(r["lon"], 5), round(r["lat"], 5))
        if k not in unique_locs:
            unique_locs[k] = sw_exp.place(built, k[0], k[1], d.net.channel_ids)
    for m in wur_moor.values():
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
    rws_cells = {s: layered.nearest_cell(carved, lon, lat)[0] for s, (lon, lat, _) in sw_exp.SENSORS.items()}
    in_block = {s: rws_cells[s] for s in sw_exp.SENSORS if d.net.channel_ids[d.stations[s][0]] in block_ids}
    in_net = {s: d2.stations[s] for s in sw_exp.SENSORS if s not in in_block and s in d2.stations}

    # Pre-estimate cell mean width and length for conservative upper-interface `0 <-> 1` exchange `k_up_01`
    cell_dx = [float(c[3]) for c in carved.cells]
    cell_w_mid = [max(50.0, 0.85 * float(max(c[1]))) for c in carved.cells]

    def run_single_3l_arm(arm_tag: str, m_wind: float, k_up_01_m_s: float = 0.0) -> dict[str, Any]:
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
        block.set_top_wind_entrainment(float(m_wind))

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

        snap_3l_times: list[float] = []
        snap_3l_levels: list[list[list[float]]] = []
        snap_3l_sals: list[list[list[float]]] = []
        snap_3l_rws_bot: dict[str, list[float]] = {s: [] for s in sw_exp.SENSORS}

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

            # Exact volume-and-salt-conserving upper-interface (`Layer 0 <-> Layer 1` ONLY) exchange `k_up_01_m_s`
            # (`Layer 2` area and salt mass are untouched!)
            if k_up_01_m_s > 0.0:
                sal_c_all = block.salinities()
                ar_c_all = block.areas()
                for ci in range(len(carved.cells)):
                    a0, a1, a2 = float(ar_c_all[ci][0]), float(ar_c_all[ci][1]), float(ar_c_all[ci][2])
                    if a0 > 1.0 and a1 > 1.0:
                        dxc = cell_dx[ci]
                        v0, v1 = a0 * dxc, a1 * dxc
                        s0, s1, s2 = float(sal_c_all[ci][0]), float(sal_c_all[ci][1]), float(sal_c_all[ci][2])
                        # Exact two-compartment exponential relaxation across interface 0-1:
                        # preserves V0, V1, V2 and V0*S0 + V1*S1 identically to floating-point precision,
                        # and never overshoots the volume-weighted equilibrium `(V0*S0 + V1*S1)/(V0 + V1)`!
                        ve_req = k_up_01_m_s * cell_w_mid[ci] * dxc * dt_r
                        ve_max = (v0 * v1) / (v0 + v1)
                        alpha = 1.0 - math.exp(-ve_req / max(ve_max, 1.0))
                        dm = alpha * ve_max * (s1 - s0)
                        s0_new = max(0.0, s0 + dm / v0)
                        s1_new = max(0.0, s1 - dm / v1)
                        block.set_cell(ci, [a0, a1, a2], [s0_new, s1_new, s2])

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

            if t_ship_min - 1800.0 <= tb <= t_ship_max + 1800.0:
                snap_3l_times.append(tb)
                lv_s = [list(x) for x in block.levels()]
                sal_s = [list(x) for x in block.salinities()]
                snap_3l_levels.append(lv_s)
                snap_3l_sals.append(sal_s)
                for s in sw_exp.SENSORS:
                    if s in in_block:
                        ci = in_block[s]
                        snap_3l_rws_bot[s].append(float(sal_s[ci][2]))
                    elif s in in_net:
                        ch_i, xm = in_net[s]
                        snap_3l_rws_bot[s].append(float(sw_exp.to_s(carry.tr.at(ch_i, xm))))

        t3_arr = np.asarray(snap_3l_times, dtype=float)

        def sample_3l_at(lon: float, lat: float, depth_rel_m: float, ts: float) -> tuple[float, list[float], list[float]]:
            k = (round(lon, 5), round(lat, 5))
            ci = loc_cell_map[k]
            idx = int(np.argmin(np.abs(t3_arr - ts)))
            lvs = snap_3l_levels[idx][ci]
            sals = snap_3l_sals[idx][ci]
            z_nap = float(lvs[0]) + float(depth_rel_m)
            lk = layered.layer_at(lvs, z_nap)
            return float(sals[lk]), lvs, sals

        obs_pts, mod3l_pts = [], []
        casts_grouped: dict[tuple[float, float], list[dict[str, float]]] = {}
        for r in ship_rows:
            s3, _, _ = sample_3l_at(r["lon"], r["lat"], r["depth_rel_m"], r["ts"])
            obs_pts.append(r["sal_psu"])
            mod3l_pts.append(s3)
            casts_grouped.setdefault((round(r["lon"], 5), round(r["lat"], 5)), []).append(dict(r, mod3l_psu=s3))

        obs_a = np.asarray(obs_pts, dtype=float)
        m3_a = np.asarray(mod3l_pts, dtype=float)

        obs_contrasts, m3_contrasts = [], []
        obs_tops, m3_tops, obs_bots, m3_bots = [], [], [], []
        obs_z50s, m3_pyc_zs = [], []
        long_x_km, long_obs_bot, long_3l_bot = [], [], []

        for k, crows in sorted(casts_grouped.items(), key=lambda kv: kv[1][0]["dist_hvh_km"]):
            dist_km = float(crows[0]["dist_hvh_km"])
            ts_c = float(np.mean([x["ts"] for x in crows]))
            _, lvs_c, sals_c = sample_3l_at(k[0], k[1], -1.0, ts_c)
            z_surf = float(lvs_c[0])
            d_min = min(x["depth_rel_m"] for x in crows)
            top_obs = float(np.mean([x["sal_psu"] for x in crows if x["depth_rel_m"] >= -2.5]))
            bot_obs = float(np.mean([x["sal_psu"] for x in crows if x["depth_rel_m"] <= d_min + 2.5]))
            top_3l = float(sals_c[0])
            bot_3l = float(sals_c[2])

            s_mid_target = 0.5 * (top_obs + bot_obs)
            c_sorted = sorted(crows, key=lambda x: x["depth_rel_m"], reverse=True)
            z50_obs = z_surf + float(c_sorted[len(c_sorted) // 2]["depth_rel_m"])
            for a_r, b_r in zip(c_sorted[:-1], c_sorted[1:]):
                if (a_r["sal_psu"] - s_mid_target) * (b_r["sal_psu"] - s_mid_target) <= 0:
                    denom = b_r["sal_psu"] - a_r["sal_psu"]
                    frac = (s_mid_target - a_r["sal_psu"]) / denom if abs(denom) > 1e-6 else 0.5
                    d50 = a_r["depth_rel_m"] + frac * (b_r["depth_rel_m"] - a_r["depth_rel_m"])
                    z50_obs = z_surf + d50
                    break
            jump_01 = abs(float(sals_c[1]) - float(sals_c[0]))
            jump_12 = abs(float(sals_c[2]) - float(sals_c[1]))
            z_pyc_3l = float(lvs_c[1]) if jump_01 >= jump_12 else float(lvs_c[2])

            obs_tops.append(top_obs)
            m3_tops.append(top_3l)
            obs_bots.append(bot_obs)
            m3_bots.append(bot_3l)
            obs_contrasts.append(bot_obs - top_obs)
            m3_contrasts.append(bot_3l - top_3l)
            obs_z50s.append(z50_obs)
            m3_pyc_zs.append(z_pyc_3l)
            if dist_km >= 0.0:
                long_x_km.append(round(dist_km, 2))
                long_obs_bot.append(round(bot_obs, 2))
                long_3l_bot.append(round(bot_3l, 2))

        mooring_scores = {}
        for tag, m in wur_moor.items():
            s3_list = [sample_3l_at(m["lon"], m["lat"], p[1], p[0])[0] for p in m["pts"]]
            obs_m = np.asarray([p[2] for p in m["pts"]], dtype=float)
            m3_m = np.asarray(s3_list, dtype=float)
            mooring_scores[tag] = {
                "dist_hvh_km": m["dist_hvh_km"],
                "mean_depth_rel_m": m["mean_depth_rel_m"],
                "obs_mean_psu": round(float(np.mean(obs_m)), 2),
                "mod3l_mean_psu": round(float(np.mean(m3_m)), 2),
                "rmse_3l_psu": round(float(np.sqrt(np.mean((m3_m - obs_m) ** 2))), 2),
                "bias_3l_psu": round(float(np.mean(m3_m - obs_m)), 2),
            }

        for tag in ("nma_bot", "eem_bot", "por_mid"):
            if tag in mooring_scores:
                ms = mooring_scores[tag]
                long_x_km.append(ms["dist_hvh_km"])
                long_obs_bot.append(ms["obs_mean_psu"])
                long_3l_bot.append(ms["mod3l_mean_psu"])

        for site, (slon, slat, _) in sw_exp.SENSORS.items():
            dkm = round(approx_dist_from_hvh_km(float(slon), float(slat)), 2)
            if dkm < 14.0 or "spijkenisse" in site or "beerenplaat" in site:
                continue
            obs_dict = sensors.get(site, int(t_ship_min - 3600), int(t_ship_max + 3600))
            dz_keys = sorted(obs_dict.keys())
            if not dz_keys:
                continue
            pts_r = [float(p[1]) for p in obs_dict[dz_keys[0]] if t_ship_min - 1800 <= float(p[0]) <= t_ship_max + 1800]
            if not pts_r:
                continue
            long_x_km.append(dkm)
            long_obs_bot.append(float(sw_exp.to_s(float(np.mean(pts_r)))))
            long_3l_bot.append(float(np.mean(snap_3l_rws_bot[site])))

        toe_thresholds = {}
        toe_abs_errs = []
        for thr in (25.0, 15.0, 10.0, 5.0, 2.0):
            x_obs = interpolate_crossing_km(long_x_km, long_obs_bot, thr)
            x_3l = interpolate_crossing_km(long_x_km, long_3l_bot, thr)
            err = round(x_3l - x_obs, 2) if (x_obs is not None and x_3l is not None) else None
            if err is not None and thr in (25.0, 15.0, 10.0, 5.0):
                toe_abs_errs.append(abs(err))
            toe_thresholds[f"S_{thr:.1f}_psu_km"] = {
                "observed_km": x_obs,
                "mod3l_km": x_3l,
                "error_3l_km": err,
            }

        oc_arr = np.asarray(obs_contrasts, dtype=float)
        mc_arr = np.asarray(m3_contrasts, dtype=float)
        oz_arr = np.asarray(obs_z50s, dtype=float)
        mz_arr = np.asarray(m3_pyc_zs, dtype=float)
        moor_rmses = [v["rmse_3l_psu"] for v in mooring_scores.values()]

        return {
            "arm_tag": arm_tag,
            "m_wind": m_wind,
            "k_up_01_m_s": k_up_01_m_s,
            "ship_3450pt_2d_xz": {
                "obs_mean_psu": round(float(np.mean(obs_a)), 3),
                "mod3l_mean_psu": round(float(np.mean(m3_a)), 3),
                "rmse_3l_psu": round(float(np.sqrt(np.mean((m3_a - obs_a) ** 2))), 3),
                "bias_3l_psu": round(float(np.mean(m3_a - obs_a)), 3),
                "corr_r_3l": round(float(np.corrcoef(m3_a, obs_a)[0, 1]), 4),
            },
            "casts_19_vertical_structure": {
                "obs_mean_top_psu": round(float(np.mean(obs_tops)), 2),
                "mod3l_mean_top_psu": round(float(np.mean(m3_tops)), 2),
                "obs_mean_bot_psu": round(float(np.mean(obs_bots)), 2),
                "mod3l_mean_bot_psu": round(float(np.mean(m3_bots)), 2),
                "obs_mean_contrast_psu": round(float(np.mean(oc_arr)), 2),
                "mod3l_mean_contrast_psu": round(float(np.mean(mc_arr)), 2),
                "contrast_rmse_psu": round(float(np.sqrt(np.mean((mc_arr - oc_arr) ** 2))), 2),
                "halocline_depth_mae_m": round(float(np.mean(np.abs(mz_arr - oz_arr))), 2),
            },
            "wedge_toe_thresholds_km": toe_thresholds,
            "mean_abs_toe_error_25_15_10_5_km": round(float(np.mean(toe_abs_errs)), 2) if toe_abs_errs else None,
            "wur_fixed_moorings_mean_rmse_psu": round(float(np.mean(moor_rmses)), 2) if moor_rmses else None,
            "wur_fixed_moorings": mooring_scores,
            "elapsed_s": round(time.perf_counter() - t0_a, 2),
        }

    # Series A: Pure wind-stirring efficiency `m_wind` sweep (`k_up_01 = 0`)
    series_a = {}
    for mw in (0.0, 0.35, 1.25, 2.50, 5.00):
        tag = f"mwind_{str(mw).replace('.', 'p')}"
        series_a[tag] = run_single_3l_arm(tag, m_wind=mw, k_up_01_m_s=0.0)

    # Series B: Pure upper-interface `0 <-> 1` tidal-shear/diffusive exchange `k_up_01` sweep (`m_wind = 0.35` fixed)
    series_b = {}
    for kup in (2.5e-5, 5.0e-5, 1.0e-4, 2.0e-4):
        tag = f"kup01_{kup:.1e}".replace("-", "m").replace("+", "")
        series_b[tag] = run_single_3l_arm(tag, m_wind=0.35, k_up_01_m_s=kup)

    all_arms = {**series_a, **series_b}
    best_2d_arm = min(all_arms, key=lambda k: all_arms[k]["ship_3450pt_2d_xz"]["rmse_3l_psu"])
    best_toe_arm = min(all_arms, key=lambda k: all_arms[k]["mean_abs_toe_error_25_15_10_5_km"] or 999.0)

    return {
        "experiment": "C99E_Rotterdam_Aug2022_Ship_CTD_Upper_Interface_Mixing_Sweep",
        "dataset": "WUR SALTISolutions 01-08-2022 Moving-Ship CTD Transect 5 (3,450 pts, 19 casts) + Fixed Moorings",
        "frozen_controls": {
            "hoek_van_holland_mouth_boundary_frozen": True,
            "river_inflows_and_inland_ifaces_frozen": [-4.25, -9.25],
            "bottom_interface_12_ri_damping_frozen": [9.5, 3.0],
            "harbour_capacitors_frozen": True,
            "n_network_channels": len(d.net.channels),
        },
        "drought_wind_diagnostics": wind_diagnostics,
        "c95c_baseline_arm": "mwind_0p35",
        "best_3450pt_2d_rmse_arm": best_2d_arm,
        "best_4isohaline_wedge_toe_arm": best_toe_arm,
        "series_a_top_wind_entrainment_sweep": series_a,
        "series_b_upper_interface_01_exchange_sweep": series_b,
        "elapsed_s": round(time.perf_counter() - t0_wall, 2),
    }


def main() -> None:
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    res = run_upper_mixing_sweep(Path("/tmp/c99_datasets"), Path("/tmp/c99_work/cache"))
    out_path = EVIDENCE_DIR / "c99e_rotterdam_ctd_upper_mixing_sweep.json"
    out_path.write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out_path} in {res['elapsed_s']}s")


if __name__ == "__main__":
    main()
