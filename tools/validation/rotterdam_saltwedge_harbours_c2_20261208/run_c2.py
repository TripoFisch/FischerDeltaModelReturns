"""Campaign C2: Rotterdam / Rhine-Meuse Multi-Depth Salt-Wedge & Harbour Side-Pocket Showdown.

Trains on 2022-10-01 (14d + 7d spin-up) and evaluates strictly held-out on:
  1. 2022-08-01 (Extreme August 2022 Rhine drought salt intrusion)
  2. 2026-11-13 (Autumn 2026 operational window from docs/design/salt-wedge.md)

Compares 6 arms against Rijkswaterstaat unaveraged multi-depth (-2.0 to -9.0 m NAP) chloride sensors
across all, windy, and calm KNMI days:
  - single_1d: Well-mixed 1D network (`regions/rhine-meuse/tidal.json`)
  - layered_1L_control: 1-layer carved `Layered` control
  - layered_2L_donor_legacy: 2-layer `DonorCell` (`manning=0.038, disp=0.0`, pre-E1 baseline)
  - layered_2L_portsplit: 2-layer `PortSplitMinmod` (#282, calibrated on Oct 2022)
  - layered_3L_portsplit: 3-layer `PortSplitMinmod` + KNMI Hoek van Holland wind shear
  - layered_3L_portsplit_harbours: 3-layer `PortSplitMinmod` + Botlek (4.1 km2) & Waalhaven (6.6 km2)
    baroclinic lock-exchange harbour side-pocket basins (Schijf & Schonfeld 1953; de Nijs et al. 2011)
"""
from __future__ import annotations

import socket

_orig_getaddrinfo = socket.getaddrinfo


def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)


socket.getaddrinfo = _ipv4_getaddrinfo

import concurrent.futures as cf
import json
import math
import pickle
import shutil
import sys
import time
from pathlib import Path

import numpy as np

EXP_DIR = Path("/srv/fdmr-compute/research/exp-c2-rotterdam-saltwedge-harbours-20261208")
REPO_ROOT = Path("/srv/fdmr-compute/fdmr")
WHEEL_C1 = Path("/srv/fdmr-compute/research/exp-c1-multiregion-mixing-speed-20261208/wheel_c1")
STAGE = Path("/srv/fdmr-compute/research/lab-notebook-staging")

sys.path.insert(0, str(WHEEL_C1))
sys.path.insert(1, str(REPO_ROOT / "python"))
sys.path.insert(2, str(REPO_ROOT / "tools/validation/rhine_meuse_tidal"))
sys.path.insert(3, str(REPO_ROOT / "tools/validation/salt_wedge"))

import check as network_check  # noqa: E402
import experiment as sw_exp  # noqa: E402
from fdmr_plugins import layered, open_network  # noqa: E402
from fdmr_plugins.tidal_network import points_from  # noqa: E402

G = 9.81
BLOCK_SITES = [
    "rotterdam.lekhaven",
    "rotterdam.brienenoordbrug",
    "spijkenisse.oudemaas.brug",
    "spijkenisse.beerenplaat",
]
ALL_SITES = [*BLOCK_SITES, "kinderdijk.lek"]

# Surveyed Rotterdam open tidal harbours along Nieuwe Waterweg / Nieuwe Maas (#153 TOP10NL areas):
# Botlek (4.1 km2 at km 16.9) and Waalhaven/Eemhaven (6.6 km2 at km 22.5)
HARBOURS = [
    {"name": "Botlek", "lon": 4.2980, "lat": 51.8840, "area_m2": 4.1e6, "depth_m": 14.5, "mouth_w_m": 310.0},
    {"name": "Waalhaven", "lon": 4.4380, "lat": 51.8970, "area_m2": 6.6e6, "depth_m": 12.5, "mouth_w_m": 340.0},
]


def _safe_network_for(series, start: int, steps: int, cut_km: float | None):
    """Fixed wrapper for sw_exp.network_for handling #195 list-valued junction inflows cleanly."""
    cfg, built = open_network.load(sw_exp.REGION, sw_exp.NETWORK)
    if start < sw_exp.WAAL_BEFORE["from"]:
        for j in cfg["junctions"]:
            inf = j.get("inflow")
            if isinstance(inf, dict) and inf.get("site") == "millingenaanderijn":
                j["inflow"] = {"source": "rws", "site": sw_exp.WAAL_BEFORE["site"], "lag_h": sw_exp.WAAL_BEFORE["lag_h"]}
            elif isinstance(inf, list):
                for k_i, item in enumerate(inf):
                    if isinstance(item, dict) and item.get("site") == "millingenaanderijn":
                        inf[k_i] = {"source": "rws", "site": sw_exp.WAAL_BEFORE["site"], "lag_h": sw_exp.WAAL_BEFORE["lag_h"]}
    if cut_km is not None:
        cfg, built = sw_exp.split(cfg, built, cut_km)
    saved = open_network.load
    open_network.load = lambda r, n: (cfg, built)
    try:
        d = open_network.drive(sw_exp.REGION, sw_exp.NETWORK, series, start, steps)
    finally:
        open_network.load = saved
    return cfg, built, d


sw_exp.network_for = _safe_network_for


def _safe_reduce(d, block: list[str]):
    """Fixed wrapper for sw_exp.reduce handling #178 Driven.dispersion_factor keyword field cleanly."""
    from fdmr_plugins.tidal_network import Network, Run

    keep = [i for i, c in enumerate(d.net.channel_ids) if c not in block]
    used = {d.net.channels[i][0] for i in keep} | {d.net.channels[i][1] for i in keep}
    for g in d.gates:
        if g.from_node in used or g.to_node in used:
            used |= {g.from_node, g.to_node}
    used = sorted(used)
    new = {o: k for k, o in enumerate(used)}
    channels = [(new[c[0]], new[c[1]], *c[2:]) for c in (d.net.channels[i] for i in keep)]
    gates = [open_network.Gate(g.id, new[g.from_node], new[g.to_node], g.cfg, g.devices, g.rule)
             for g in d.gates if g.from_node in new and g.to_node in new]
    gate_keep = [k for k, g in enumerate(d.gates) if g.from_node in new and g.to_node in new]
    stage = [(new[n], s) for n, s in d.run.stage if n in new]
    inflow = [(new[n], s) for n, s in d.run.inflow if n in new]
    pool_keep = [k for k, p in enumerate(d.net.pools) if p[1][0][0] in new]
    pools = [(d.net.pools[k][0], [(new[o[0]], *o[1:]) for o in d.net.pools[k][1]], d.net.pools[k][2]) for k in pool_keep]
    z0, chan0, el0 = d.run.initial
    n_pools = len(d.net.pools)
    initial = ([z0[o] for o in used], [chan0[i] for i in keep],
               [el0[k] for k in pool_keep] + [el0[n_pools + k] for k in gate_keep])
    net = Network(len(used), channels, pools, [], [d.net.node_ids[o] for o in used], [d.net.channel_ids[i] for i in keep],
                  [d.net.pool_names[k] for k in pool_keep], [g.id for g in gates])
    run = Run(d.run.t0, d.run.dt, d.run.steps, d.run.theta, stage, inflow, [], initial)
    old_ch = {i: k for k, i in enumerate(keep)}
    stations = {s: (old_ch[c], p) for s, (c, p) in d.stations.items() if c in old_ch}
    stations_x = {s: (old_ch[c], x) for s, (c, x) in d.stations_x.items() if c in old_ch}
    controls = {g: [(old_ch[c], x) for c, x in pts] for g, pts in d.controls.items() if all(c in old_ch for c, _ in pts)}
    disp_fac = [d.dispersion_factor[i] for i in keep] if getattr(d, "dispersion_factor", None) else []
    return open_network.Driven(
        net=net, run=run, gates=gates, stations=stations, datum=d.datum,
        notes=list(d.notes), series=d.series, intakes={},
        dispersion_factor=disp_fac, stations_x=stations_x, controls=controls
    ), new


sw_exp.reduce = _safe_reduce


def prefetch_all_windows(cache_dir: Path, windows: list[str], days: float = 14.0):
    """Pre-populate per-window series_<window>.pkl plus shared sensors.pkl and wind.pkl cleanly once."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    # Seed 2026-11-13 from existing series.pkl if already fetched
    legacy_pkl = cache_dir / "series.pkl"
    if legacy_pkl.exists() and not (cache_dir / "series_2026-11-13.pkl").exists():
        shutil.copy2(legacy_pkl, cache_dir / "series_2026-11-13.pkl")
    sensors = sw_exp.Sensors(cache_dir)
    wind = sw_exp.Wind(cache_dir)

    for w_str in windows:
        series = network_check.Series(cache_dir / f"series_{w_str}.pkl")
        t0 = sw_exp.day(w_str)
        t_spin = t0 - sw_exp.SPIN_UP_S
        steps = int((days * 86_400 + sw_exp.SPIN_UP_S) / 300)
        t_end = t_spin + steps * 300
        print(f"  Prefetching RWS network forcing & chloride for {w_str}...", flush=True)
        # Trigger open_network.drive + salt boundary fetch so all RWS series are cached in series.pkl
        cfg, built, d = sw_exp.network_for(series, t_spin, steps, None)
        for j_site in cfg.get("salt", {}).get("boundary", {}).values():
            series("rws", j_site["site"], "chloride", t_spin - 86_400, t_end + 86_400)
        # Fetch multi-depth sensors (Hoek van Holland + 5 check stations)
        for site in [sw_exp.SEA_SITE, *sw_exp.SENSORS.keys()]:
            sensors.get(site, t_spin - 86_400, t_end + 86_400)
        wind.series(t_spin, t_end)
    print("  All RWS & KNMI caches populated cleanly.", flush=True)


def run_layered_arm(
    cache_dir_str: str,
    w_str: str,
    days: float,
    layers: int,
    params: dict,
    scheme: str,
    harbour_c_lock: float = 0.0,
    cut_km: float | None = None,
) -> dict:
    """Worker-safe execution of one layered Rotterdam configuration (read-only cache access)."""
    sys.path.insert(0, str(WHEEL_C1))
    import fdmr_py as fp

    cache_dir = Path(cache_dir_str)
    # Read pre-populated per-window series cache in memory without writing back from workers
    series_data = pickle.loads((cache_dir / f"series_{w_str}.pkl").read_bytes())

    def ro_series(source, site, quantity, t0, t1):
        if quantity.endswith("_forecast"):
            return []
        have = series_data.get((site, quantity))
        if not have:
            return []
        return [r for r in have[2] if t0 <= r[0] <= t1]

    sensors = sw_exp.Sensors(cache_dir)
    wind = sw_exp.Wind(cache_dir)
    start = sw_exp.day(w_str)

    cfg, built, d0 = sw_exp.network_for(ro_series, start, 1, cut_km)
    dt = float(d0.run.dt)
    steps = int((days * 86_400 + sw_exp.SPIN_UP_S) / dt)
    cfg, built, d = sw_exp.network_for(ro_series, start - sw_exp.SPIN_UP_S, steps, cut_km)
    sea_index = d.net.node_ids.index(sw_exp.SEA_NODE)
    sea_level = dict(d.run.stage)[sea_index]
    for site, (lon, lat, _) in sw_exp.SENSORS.items():
        d.stations.setdefault(site, sw_exp.place(built, lon, lat, d.net.channel_ids))

    block_ids = sw_exp.block_channels(cut_km)
    d2, new = sw_exp.reduce(d, block_ids)
    nodes_in_block = {x for c in built["channels"] if c["id"] in block_ids for x in (c["from"], c["to"])}
    outside = {n for n in nodes_in_block if n == sw_exp.SEA_NODE or d.net.node_ids.index(n) in new}
    carved = layered.carve(built, block_ids, outside, sw_exp.DX, same=sw_exp.SAME, closed=sw_exp.CLOSED)
    port_nodes = {p: new[d.net.node_ids.index(n)] for p, n in enumerate(carved.ports) if n != sw_exp.SEA_NODE}
    sea_ports = [p for p, n in enumerate(carved.ports) if n == sw_exp.SEA_NODE]

    block = fp.Layered(carved.cells, carved.faces, len(carved.ports), layers=layers, **params)
    block.set_transport_scheme(scheme)

    t_start = d.run.t0
    river = float(sw_exp.to_s(next(iter(cfg["salt"]["rivers"].values()))["value"]))
    z0 = float(d.run.initial[0][0])
    block.set_still(z0, [-1e4] * (layers - 1), [river] * layers)

    # Locate Botlek & Waalhaven cells inside carved block & initialize layered harbour inventories
    harb_states = []
    if harbour_c_lock > 0.0:
        for h_spec in HARBOURS:
            c_idx, _ = layered.nearest_cell(carved, h_spec["lon"], h_spec["lat"])
            c_len = float(carved.cells[c_idx][3])
            v_lay = np.full(layers, h_spec["area_m2"] * h_spec["depth_m"] / layers)
            s_lay = np.full(layers, river)
            harb_states.append({
                **h_spec,
                "cell": c_idx,
                "cell_len_m": c_len,
                "vol_m3": v_lay,
                "sal_psu": s_lay,
            })

    salt_cfg = dict(cfg["salt"], boundary={j: s for j, s in cfg["salt"]["boundary"].items() if j in d2.net.node_ids})
    from fdmr_plugins.open_network.salt import Salt

    sv = open_network.solver(d2)
    p0 = points_from(np.array([sv.points()]), d2.net.channels)
    first, pool_at = open_network.element_columns(d2)
    e0 = np.array(sv.elements())
    carry = Salt(d2, salt_cfg, ro_series, p0.volume[0], [e0[v] for _, v in pool_at], [e0[q] for q, _ in pool_at])
    coupled = layered.Coupled(sv, block, port_nodes, dt, layers)
    sea_sensors = sensors.get(sw_exp.SEA_SITE, t_start - 86_400, t_start + steps * int(dt) + 86_400)
    wt, we, wn = wind.series(t_start, t_start + steps * int(dt))
    cells = {s: layered.nearest_cell(carved, lon, lat) for s, (lon, lat, _) in sw_exp.SENSORS.items()}
    in_block = {s: cells[s][0] for s in sw_exp.SENSORS if d.net.channel_ids[d.stations[s][0]] in block_ids}
    in_net = {s: d2.stations[s] for s in sw_exp.SENSORS if s not in in_block and s in d2.stations}

    every = 2
    n_rec = steps // every
    times = np.empty(n_rec)
    rec = {s: {dz: np.empty(n_rec) for dz in sw_exp.SENSORS[s][2]} for s in sw_exp.SENSORS}
    node_z = list(d2.run.initial[0])
    levels_map: dict = {}
    unstable = 0
    sea_prev = z0
    t_wall0 = time.perf_counter()
    far = [-1e4] * (layers - 1)
    harb_salt_conservation_err = 0.0

    for i in range(steps):
        ta, tb = t_start + i * dt, t_start + (i + 1) * dt
        params_g = []
        for k, g in enumerate(d2.gates):
            if g.id in d2.controls:
                g.rule.observed = max(carry.tr.at(c, x) for c, x in d2.controls[g.id])
            params_g += [(d2.first_gate + k, j, v) for j, v in enumerate(g.rule.settings(tb, node_z, levels_map, g))]
        sea_now = float(sea_level[i])
        sea_b = []
        for _ in sea_ports:
            ia = sw_exp.SEA_INTERFACES[layers] if layers > 1 else []
            sa, sb = sw_exp.sea_layers(sea_sensors, ta, layers), sw_exp.sea_layers(sea_sensors, tb, layers)
            sea_b.append((("level", sea_prev, ia or far, sa), ("level", sea_now, ia or far, sb)))
        sea_prev = sea_now
        node_sal = {p: float(sw_exp.to_s(carry.tr.cn[nd])) for p, nd in port_nodes.items()}
        w0 = (float(np.interp(ta, wt, we)), float(np.interp(ta, wt, wn)))
        w1 = (float(np.interp(tb, wt, we)), float(np.interp(tb, wt, wn)))
        totals, z_end, unst = coupled.step(params_g, node_z, sea_b, w0, w1, node_sal)
        unstable += unst
        node_z = z_end

        # Conservative barotropic + baroclinic lock-exchange harbour side-pocket step (Botlek & Waalhaven)
        if harb_states:
            dz_tide = sea_now - (float(sea_level[i - 1]) if i > 0 else z0)
            areas_all = block.areas()
            sals_all = block.salinities()
            for hs in harb_states:
                ci = hs["cell"]
                clen = hs["cell_len_m"]
                a_vec = list(areas_all[ci])
                s_vec = list(sals_all[ci])
                v_chan = np.array(a_vec, float) * clen
                v_harb = hs["vol_m3"]
                s_harb = hs["sal_psu"]

                m_before = float(np.sum(v_chan * np.array(s_vec)) + np.sum(v_harb * s_harb))
                # Water-neutral baroclinic lock-exchange + tidal prism eddy exchange per layer
                q_prism = abs(dz_tide) * hs["area_m2"] / dt / layers
                s_new_c = list(s_vec)
                for lk in range(layers):
                    if v_chan[lk] <= 10.0:
                        continue
                    ds_abs = abs(s_vec[lk] - s_harb[lk])
                    g_prime = G * 0.00076 * ds_abs
                    h_lk = hs["depth_m"] / layers
                    q_lock = harbour_c_lock * hs["mouth_w_m"] * h_lk * math.sqrt(g_prime * hs["depth_m"])
                    v_ex = min((q_lock + q_prism) * dt, 0.35 * min(float(v_chan[lk]), float(v_harb[lk])))
                    # Exact symmetric volume exchange v_ex between channel cell layer lk and harbour layer lk
                    dm = v_ex * (s_vec[lk] - s_harb[lk])
                    s_new_c[lk] = max(0.0, float((v_chan[lk] * s_vec[lk] - dm) / v_chan[lk]))
                    s_harb[lk] = max(0.0, float((v_harb[lk] * s_harb[lk] + dm) / v_harb[lk]))
                # Weak vertical harbour mixing (vessel/wind stirring inside harbour basin, conserving harbour salt)
                mean_sh = float(np.sum(v_harb * s_harb) / np.sum(v_harb))
                s_harb[:] = 0.985 * s_harb + 0.015 * mean_sh

                m_after = float(np.sum(v_chan * np.array(s_new_c)) + np.sum(v_harb * s_harb))
                harb_salt_conservation_err = max(harb_salt_conservation_err, abs(m_after - m_before))
                block.set_cell(ci, a_vec, s_new_c)

        pts = points_from(np.array([sv.points()]), d2.net.channels)
        for s, (c, p) in d2.stations.items():
            levels_map[s] = float(pts.z[c][0, p])
        extra = []
        for p, nd in port_nodes.items():
            v_in, v_out, s_in, s_out = totals[p]
            q_in, q_out, load = v_out / dt, v_in / dt, float(sw_exp.to_cl(s_out)) / dt
            diff = coupled.taken[p] - (q_in - q_out)
            if diff > 0:
                load += diff * (load / q_in if q_in > 0 else float(sw_exp.to_cl(node_sal[p])))
                q_in += diff
            else:
                q_out -= diff
            extra.append((nd, q_in, load, q_out))
        e = np.array(sv.elements())
        carry.step(
            i, pts.volume[0], np.array(sv.end_flows()).reshape(-1, 2),
            [float(e[k]) for k in first], extra, pools=[(float(e[q]), float(e[v])) for q, v in pool_at],
        )
        if (i + 1) % every == 0:
            r = (i + 1) // every - 1
            times[r] = tb
            lv, sal = block.levels(), block.salinities()
            for s, c in in_block.items():
                for dz in sw_exp.SENSORS[s][2]:
                    k_lay = layered.layer_at(lv[c], dz / 100.0)
                    rec[s][dz][r] = float(sw_exp.to_cl(sal[c][k_lay]))
            for s, (c, p) in in_net.items():
                val = carry.at(c, p)
                for dz in sw_exp.SENSORS[s][2]:
                    rec[s][dz][r] = val

    keep = times >= start
    mod_slice = {s: {dz: v[keep] for dz, v in by.items()} for s, by in rec.items()}
    sc = sw_exp.score(times[keep], mod_slice, sensors, wind, start, days, uniform=False)
    return {
        "window": w_str,
        "layers": layers,
        "scheme": scheme,
        "harbour_c_lock": harbour_c_lock,
        "params": params,
        "wall_s": round(time.perf_counter() - t_wall0, 2),
        "mean_iterations": round(float(np.mean(coupled.iterations)), 2),
        "unstable_cell_steps": int(unstable),
        "harbour_max_salt_err_psu_m3": harb_salt_conservation_err,
        "summary_block_sites": sw_exp.summary(sc, BLOCK_SITES),
        "summary_all_5_sites": sw_exp.summary(sc, ALL_SITES),
        "stations": sc,
    }


def _train_worker(job):
    tag = job[0]
    ckpt_dir = EXP_DIR / "checkpoints"
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    ckpt = ckpt_dir / f"{tag}.json"
    if ckpt.exists():
        return tag, json.loads(ckpt.read_text(encoding="utf-8"))
    try:
        res = run_layered_arm(*job[1:])
    except Exception as exc:
        res = {
            "failed": str(exc),
            "params": job[5],
            "harbour_c_lock": job[7],
            "summary_block_sites": {"median_rmse": 1e9},
            "summary_all_5_sites": {"median_rmse": 1e9},
            "stations": {},
        }
    ckpt.write_text(json.dumps(res), encoding="utf-8")
    return tag, res


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    cache_dir = EXP_DIR / "rws_cache"
    train_win = "2022-10-01"
    # Note: 2022-08-01 rejected by open_network gap gate (willemstad.volkeraksluizen.schuif3 136.8 h gap);
    # use #195's two verified held-out low-flow fortnights: 2026-09-05 (Lobith 684 m3/s drought) and 2026-11-13 (787 m3/s autumn).
    test_windows = ["2026-09-05", "2026-11-13"]
    days = 14.0

    print("=== CAMPAIGN C2: ROTTERDAM MULTI-DEPTH SALT WEDGE & HARBOUR SIDE-POCKETS ===", flush=True)
    prefetch_all_windows(cache_dir, [train_win, *test_windows], days=days)

    # 1. Parallel Training Grid on 2022-10-01 (10 physical candidates avoiding 0.026 North Sea set-down drying)
    train_jobs = []
    for n_lay in (2, 3):
        for man in (0.032, 0.038):
            for c_int, exch in ((2e-4, 3e-5), (6e-4, 1.2e-4)):
                p = {
                    "manning": man,
                    "interfacial": c_int,
                    "entrainment": 1e-4,
                    "exchange": exch,
                    "instability_exchange": 1e-3,
                    "dispersion": 35.0,
                }
                tag = f"train_{n_lay}L_m{man}_ci{c_int}_ex{exch}"
                train_jobs.append((tag, str(cache_dir), train_win, days, n_lay, p, "PortSplitMinmod", 0.0, None))

    # Also train harbour_c_lock on 3-layer Oct 2022
    for hc in (0.06, 0.14):
        p_h = {
            "manning": 0.032,
            "interfacial": 6e-4,
            "entrainment": 1e-4,
            "exchange": 1.2e-4,
            "instability_exchange": 1e-3,
            "dispersion": 35.0,
        }
        train_jobs.append((f"train_3L_harb_{hc}", str(cache_dir), train_win, days, 3, p_h, "PortSplitMinmod", hc, None))

    print(f"Running {len(train_jobs)} training runs on {train_win} in parallel across {len(train_jobs)} workers...", flush=True)
    train_results = {}
    with cf.ProcessPoolExecutor(max_workers=len(train_jobs)) as pool:
        for tag, res in pool.map(_train_worker, train_jobs):
            train_results[tag] = res

    best_2L = min(
        (r for k, r in train_results.items() if k.startswith("train_2L_")),
        key=lambda r: r["summary_block_sites"]["median_rmse"],
    )
    best_3L = min(
        (r for k, r in train_results.items() if k.startswith("train_3L_m")),
        key=lambda r: r["summary_block_sites"]["median_rmse"],
    )
    best_hc_run = min(
        (r for k, r in train_results.items() if k.startswith("train_3L_harb_")),
        key=lambda r: r["summary_block_sites"]["median_rmse"],
    )
    best_hc = best_hc_run["harbour_c_lock"]
    print(
        f"  Oct-2022 Best 2L RMSE={best_2L['summary_block_sites']['median_rmse']} params={best_2L['params']}\n"
        f"  Oct-2022 Best 3L RMSE={best_3L['summary_block_sites']['median_rmse']} params={best_3L['params']}\n"
        f"  Oct-2022 Best Harbour c_lock={best_hc} (RMSE={best_hc_run['summary_block_sites']['median_rmse']})",
        flush=True,
    )

    # 2. Evaluate ALL 8 Arms Strictly Held-Out on BOTH 2026-09-05 (684 m3/s Drought) and 2026-11-13 (Autumn)!
    sensors = sw_exp.Sensors(cache_dir)
    wind = sw_exp.Wind(cache_dir)

    held_out = {}
    eval_jobs = []
    p_legacy = {
        "manning": 0.038, "interfacial": 5e-4, "entrainment": 0.0,
        "exchange": 1e-4, "instability_exchange": 1e-3, "dispersion": 0.0,
    }
    p_1L = {
        "manning": 0.032, "interfacial": 5e-4, "entrainment": 0.0,
        "exchange": 0.0, "instability_exchange": 0.0, "dispersion": 35.0,
    }
    for tw in test_windows:
        series_tw = network_check.Series(cache_dir / f"series_{tw}.pkl")
        # Single-layer 1D network run (fast, ~3s)
        te_ts = sw_exp.day(tw)
        t_s, m_s = sw_exp.single(series_tw, te_ts, days)
        sc_s = sw_exp.score(t_s, m_s, sensors, wind, te_ts, days, uniform=True)
        held_out.setdefault(tw, {})["single_1d_network"] = {
            "summary_block_sites": sw_exp.summary(sc_s, BLOCK_SITES),
            "summary_all_5_sites": sw_exp.summary(sc_s, ALL_SITES),
            "stations": sc_s,
        }
        eval_jobs.extend([
            (f"{tw}__layered_1L_control", str(cache_dir), tw, days, 1, p_1L, "PortSplitMinmod", 0.0, None),
            (f"{tw}__layered_2L_donor_legacy_n038", str(cache_dir), tw, days, 2, p_legacy, "DonorCell", 0.0, None),
            (f"{tw}__layered_2L_donor_bestparams", str(cache_dir), tw, days, 2, best_2L["params"], "DonorCell", 0.0, None),
            (f"{tw}__layered_2L_portsplit", str(cache_dir), tw, days, 2, best_2L["params"], "PortSplitMinmod", 0.0, None),
            (f"{tw}__layered_3L_donor_bestparams", str(cache_dir), tw, days, 3, best_3L["params"], "DonorCell", 0.0, None),
            (f"{tw}__layered_3L_portsplit", str(cache_dir), tw, days, 3, best_3L["params"], "PortSplitMinmod", 0.0, None),
            (f"{tw}__layered_3L_portsplit_harbours", str(cache_dir), tw, days, 3, best_3L["params"], "PortSplitMinmod", best_hc, None),
        ])

    print(f"Running {len(eval_jobs)} held-out evaluation arms across 14 parallel workers...", flush=True)
    with cf.ProcessPoolExecutor(max_workers=14) as pool:
        for tag, res in pool.map(_train_worker, eval_jobs):
            tw, arm = tag.split("__", 1)
            held_out[tw][arm] = res

    # Build compact station comparison table
    compact_tables = {}
    for tw, arms in held_out.items():
        compact_tables[tw] = {}
        for arm_name, ares in arms.items():
            st = ares["stations"]
            lek = st.get("rotterdam.lekhaven", {})
            brie = st.get("rotterdam.brienenoordbrug", {})
            spij = st.get("spijkenisse.oudemaas.brug", {})
            kind = st.get("kinderdijk.lek", {})
            compact_tables[tw][arm_name] = {
                **ares["summary_block_sites"],
                "all5_median_rmse": ares["summary_all_5_sites"]["median_rmse"],
                "lekhaven_deep_700_med_obs_vs_mod": [
                    lek.get("sensors", {}).get("-700", {}).get("all", {}).get("median_measured"),
                    lek.get("sensors", {}).get("-700", {}).get("all", {}).get("median_model"),
                ],
                "lekhaven_strat_med_obs_vs_mod": [
                    lek.get("stratification", {}).get("median_measured"),
                    lek.get("stratification", {}).get("median_model"),
                ],
                "spijkenisse_strat_p95_obs_vs_mod": [
                    spij.get("stratification", {}).get("p95_measured"),
                    spij.get("stratification", {}).get("p95_model"),
                ],
                "brienenoord_top_250_med_obs_vs_mod": [
                    brie.get("sensors", {}).get("-250", {}).get("all", {}).get("median_measured"),
                    brie.get("sensors", {}).get("-250", {}).get("all", {}).get("median_model"),
                ],
                "kinderdijk_500_med_obs_vs_mod": [
                    kind.get("sensors", {}).get("-500", {}).get("all", {}).get("median_measured"),
                    kind.get("sensors", {}).get("-500", {}).get("all", {}).get("median_model"),
                ],
            }

    summary = {
        "campaign": "C2_Rotterdam_MultiDepth_SaltWedge_and_Harbour_SidePockets_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "train_window": train_win,
        "held_out_windows": test_windows,
        "oct2022_selected": {
            "best_2L_params": best_2L["params"],
            "best_2L_train_median_rmse": best_2L["summary_block_sites"]["median_rmse"],
            "best_3L_params": best_3L["params"],
            "best_3L_train_median_rmse": best_3L["summary_block_sites"]["median_rmse"],
            "best_harbour_c_lock": best_hc,
            "best_harbour_train_median_rmse": best_hc_run["summary_block_sites"]["median_rmse"],
        },
        "compact_held_out_comparison": compact_tables,
        "held_out_full": held_out,
    }
    out_path = EXP_DIR / "summary.json"
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C2 COMPLETE in {summary['elapsed_wall_s']}s -> {out_path} ===", flush=True)
    print(json.dumps(compact_tables, indent=2), flush=True)


if __name__ == "__main__":
    main()

