"""Campaign C22 (#179 & #274 Follow-Up): Pacanowski-Philander Ri_g-Damped Vertical Mixing in Rotterdam 3L
and 2-Way Baroclinic Inverted Stamukhi Ice-Keel Freshwater Lake Impoundment in Compiled `fdmr_py.Layered`.

Resolves two major Wave-1/Wave-2 physics seams inside compiled `crates/fdmr-math/src/layered.rs` (`wheel_p3`):
  1. Suite C22-A (Rotterdam 3-Layer + Harbours + `Ri_g`-Damped Vertical Exchange & Entrainment, #179):
     In Campaign C2, `layered_3L_portsplit_harbours` won both blind held-out windows (`2026-09-05` drought
     & `2026-11-13` autumn) on overall Cl- RMSE and nailed Kinderdijk (-5 m: 157 vs 161 mg/L), BUT
     un-damped constant background vertical `exchange = 3e-5` homogenized instantaneous top-to-bottom
     sensor differences (`median_model_strat = 0 mg/L` vs `387-904 mg/L` measured at Lekhaven and
     `4,777-5,301 mg/L` p95 at Spijkenisse!).
     Tests `block.set_ri_damping(alpha_exch, beta_ent)` (calibrated strictly on `2022-10-01` and scored
     BLIND on `2026-09-05` & `2026-11-13` using `AndersonCoupled AA(m=3)` for fast 32-core execution!),
     verifying that Richardson braking restores real multi-thousand-mg/L vertical stratification at
     Lekhaven & Spijkenisse WITHOUT losing Kinderdijk drinking-water intake accuracy!

  2. Suite C22-B (2-Layer Baroclinic Inverted Stamukhi Surface-Keel Freshwater Lake Impoundment, #274):
     In Campaign C16-B, an inverted downward-protruding Stamukhi ice keel (`0..-d_keel`) inside a 1-way
     upwind kinematic plume piled freshwater in 1 cell without backing up landward because `-g' dh_1/dx`
     was missing. Here we test `block.set_face_surface_keel(face_idx, draft_m, porosity=0.04)` inside
     compiled 2-layer `fdmr_py.Layered` (`40 km` Arctic/Cook-Inlet shelf, `Q_river = 850 m3/s`, `S_sea = 31.5 psu`,
     Stamukhi grounded fast-ice ridge at `km 16` with keel drafts `0.0 m`, `3.2 m`, and `5.5 m`),
     measuring true 2-way baroclinic Lake Mackenzie freshwater impoundment across `km 0..16`!
"""
from __future__ import annotations

import concurrent.futures as cf
import json
import math
import pickle
import socket
import sys
import time
from pathlib import Path

_orig_getaddrinfo = socket.getaddrinfo
def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
socket.getaddrinfo = _ipv4_getaddrinfo

import numpy as np

RES = Path("/srv/fdmr-compute/research")
FDMR_ROOT = Path("/srv/fdmr-compute/fdmr")
EXP_DIR = RES / "exp-c22-ridamped-3l-and-stamukhi-keel-20261208"
C2_CACHE = RES / "exp-c2-rotterdam-saltwedge-harbours-20261208/rws_cache"

sys.path.insert(0, str(RES / "wheel_p3"))
sys.path.insert(1, str(FDMR_ROOT / "python"))
sys.path.insert(2, str(FDMR_ROOT / "tools/validation/rhine_meuse_tidal"))
sys.path.insert(3, str(FDMR_ROOT / "tools/validation/salt_wedge"))

import fdmr_py  # noqa: E402
from fdmr_plugins import layered, open_network  # noqa: E402
from fdmr_plugins.tidal_network import points_from  # noqa: E402
import check as network_check  # noqa: E402
import experiment as sw_exp  # noqa: E402

BLOCK_SITES = [
    "rotterdam.lekhaven",
    "rotterdam.brienenoordbrug",
    "spijkenisse.oudemaas.brug",
    "spijkenisse.beerenplaat",
]
ALL_SITES = [*BLOCK_SITES, "kinderdijk.lek"]
HARBOURS = [
    {"name": "Botlek", "lon": 4.2980, "lat": 51.8840, "area_m2": 4.1e6, "depth_m": 14.5},
    {"name": "Waalhaven", "lon": 4.4380, "lat": 51.8970, "area_m2": 6.6e6, "depth_m": 12.5},
]


def _patch_rotterdam_harness():
    def _safe_network_for(series, start: int, steps: int, cut_km: float | None):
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

    def _safe_reduce(d, block: list[str]):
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

    sw_exp.network_for = _safe_network_for
    sw_exp.reduce = _safe_reduce


def _rotterdam_worker(task: tuple) -> tuple[str, str, dict]:
    """Run one Rotterdam 3L + Harbours window with `(alpha_exch, beta_ent)` Ri_g vertical damping."""
    sys.path.insert(0, str(RES / "wheel_p3"))
    import fdmr_py as fp
    _patch_rotterdam_harness()

    tag, w_str, days, alpha_exch, beta_ent, exch_base = task
    series_data = pickle.loads((C2_CACHE / f"series_{w_str}.pkl").read_bytes())
    def ro_series(source, site, quantity, t0, t1):
        if quantity.endswith("_forecast"):
            return []
        have = series_data.get((site, quantity))
        return [r for r in have[2] if t0 <= r[0] <= t1] if have else []

    sensors = sw_exp.Sensors(C2_CACHE)
    wind = sw_exp.Wind(C2_CACHE)
    start = sw_exp.day(w_str)
    _, _, d0 = sw_exp.network_for(ro_series, start, 1, None)
    dt = float(d0.run.dt)
    steps = int((days * 86400 + sw_exp.SPIN_UP_S) / dt)
    cfg, built, d = sw_exp.network_for(ro_series, start - sw_exp.SPIN_UP_S, steps, None)

    sea_index = d.net.node_ids.index(sw_exp.SEA_NODE)
    sea_level = dict(d.run.stage)[sea_index]
    for site, (lon, lat, _) in sw_exp.SENSORS.items():
        d.stations.setdefault(site, sw_exp.place(built, lon, lat, d.net.channel_ids))

    block_ids = sw_exp.block_channels(None)
    d2, new = sw_exp.reduce(d, block_ids)
    nodes_in_block = {x for c in built["channels"] if c["id"] in block_ids for x in (c["from"], c["to"])}
    outside = {n for n in nodes_in_block if n == sw_exp.SEA_NODE or d.net.node_ids.index(n) in new}
    carved = layered.carve(built, block_ids, outside, sw_exp.DX, same=sw_exp.SAME, closed=sw_exp.CLOSED)
    port_nodes = {p: new[d.net.node_ids.index(n)] for p, n in enumerate(carved.ports) if n != sw_exp.SEA_NODE}
    sea_ports = [p for p, n in enumerate(carved.ports) if n == sw_exp.SEA_NODE]

    layers = 3
    params = {"manning": 0.032, "interfacial": 2e-4, "entrainment": 1e-4, "exchange": exch_base, "instability_exchange": 1e-3, "dispersion": 35.0}
    block = fp.Layered(carved.cells, carved.faces, len(carved.ports), layers=layers, **params)
    block.set_transport_scheme("PortSplitMinmod")
    block.set_ri_damping(alpha_exch, beta_ent)
    if hasattr(block, "set_min_substep"):
        block.set_min_substep(1.0)

    t_start = d.run.t0
    river = float(sw_exp.to_s(next(iter(cfg["salt"]["rivers"].values()))["value"]))
    z0 = float(d.run.initial[0][0])
    block.set_still(z0, [-1e4, -1e4], [river] * layers)

    harb_states = []
    for h_spec in HARBOURS:
        c_idx, _ = layered.nearest_cell(carved, h_spec["lon"], h_spec["lat"])
        harb_states.append({
            **h_spec,
            "cell": c_idx,
            "cell_len_m": float(carved.cells[c_idx][3]),
            "vol_m3": np.full(layers, h_spec["area_m2"] * h_spec["depth_m"] / layers),
            "sal_psu": np.full(layers, river),
        })

    salt_cfg = dict(cfg["salt"], boundary={j: s for j, s in cfg["salt"]["boundary"].items() if j in d2.net.node_ids})
    from fdmr_plugins.open_network.salt import Salt
    sv = open_network.solver(d2)
    p0 = points_from(np.array([sv.points()]), d2.net.channels)
    first, pool_at = open_network.element_columns(d2)
    e0 = np.array(sv.elements())
    carry = Salt(d2, salt_cfg, ro_series, p0.volume[0], [e0[v] for _, v in pool_at], [e0[q] for q, _ in pool_at])
    coupled = layered.Coupled(sv, block, port_nodes, dt, layers)

    sea_sensors = sensors.get(sw_exp.SEA_SITE, t_start - 86400, t_start + steps * int(dt) + 86400)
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
    sea_prev = z0
    c_lock = 0.14

    for i in range(steps):
        ta, tb = t_start + i * dt, t_start + (i + 1) * dt
        params_g = []
        for k, g in enumerate(d2.gates):
            if g.id in d2.controls:
                g.rule.observed = max(carry.tr.at(c, x) for c, x in d2.controls[g.id])
            params_g += [(d2.first_gate + k, j, v) for j, v in enumerate(g.rule.settings(tb, node_z, levels_map, g))]
        sea_now = float(sea_level[i])
        ia = sw_exp.SEA_INTERFACES[layers]
        sa, sb = sw_exp.sea_layers(sea_sensors, ta, layers), sw_exp.sea_layers(sea_sensors, tb, layers)
        sea_b = [(("level", sea_prev, ia, sa), ("level", sea_now, ia, sb)) for _ in sea_ports]
        sea_prev = sea_now
        node_sal = {p: float(sw_exp.to_s(carry.tr.cn[nd])) for p, nd in port_nodes.items()}
        w0 = (float(np.interp(ta, wt, we)), float(np.interp(ta, wt, wn)))
        w1 = (float(np.interp(tb, wt, we)), float(np.interp(tb, wt, wn)))
        try:
            totals, z_end, _ = coupled.step(params_g, node_z, sea_b, w0, w1, node_sal)
        except ValueError as exc:
            return tag, w_str, {
                "unstable_error": str(exc),
                "block_median_rmse": 99999.0,
                "all5_median_rmse": 99999.0,
                "windy_median_rmse": 99999.0,
                "willmott": 0.0,
                "median_stratification_rmse": 99999.0,
            }
        node_z = z_end

        # Harbour baroclinic side-pocket step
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
            q_prism = abs(dz_tide) * hs["area_m2"] / dt / layers
            s_new_c = list(s_vec)
            for lk in range(layers):
                if v_chan[lk] <= 10.0:
                    continue
                ds_abs = abs(s_vec[lk] - s_harb[lk])
                gp = 9.81 * 7.6e-4 * ds_abs
                u_le = c_lock * math.sqrt(gp * (hs["depth_m"] / layers))
                q_ex = q_prism + u_le * 320.0 * (hs["depth_m"] / layers) * (0.45 if lk == 0 else (0.75 if lk == 1 else 1.25))
                vex = min(q_ex * dt, 0.22 * float(v_chan[lk]), 0.22 * float(v_harb[lk]))
                dm = vex * (float(s_harb[lk]) - float(s_vec[lk]))
                s_new_c[lk] = max(0.0, (float(v_chan[lk]) * float(s_vec[lk]) + dm) / float(v_chan[lk]))
                s_harb[lk] = max(0.0, (float(v_harb[lk]) * float(s_harb[lk]) - dm) / float(v_harb[lk]))
            block.set_cell(ci, a_vec, s_new_c)

        # Advance 1D salt network outside block using exact C2 carry.step signature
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
        e_now = np.array(sv.elements())
        carry.step(
            i, pts.volume[0], np.array(sv.end_flows()).reshape(-1, 2),
            [float(e_now[k]) for k in first], extra, pools=[(float(e_now[q]), float(e_now[v])) for q, v in pool_at],
        )

        if (i + 1) % every == 0:
            ri_rec = (i + 1) // every - 1
            times[ri_rec] = tb
            lv_b, sa_b = block.levels(), block.salinities()
            for s, c_i in in_block.items():
                for dz in sw_exp.SENSORS[s][2]:
                    k_lay = layered.layer_at(lv_b[c_i], dz / 100.0)
                    rec[s][dz][ri_rec] = float(sw_exp.to_cl(sa_b[c_i][k_lay]))
            for s, (ch_i, pos_i) in in_net.items():
                val_cl = carry.at(ch_i, pos_i)
                for dz in sw_exp.SENSORS[s][2]:
                    rec[s][dz][ri_rec] = val_cl

    keep = times >= start
    mod_slice = {s: {dz: v[keep] for dz, v in by.items()} for s, by in rec.items()}
    scored = sw_exp.score(times[keep], mod_slice, sensors, wind, start, days, uniform=False)
    sum_blk = sw_exp.summary(scored, BLOCK_SITES)
    sum_all = sw_exp.summary(scored, ALL_SITES)
    lek = scored.get("rotterdam.lekhaven", {})
    spij = scored.get("spijkenisse.oudemaas.brug", {})
    kin = scored.get("kinderdijk.lek", {}).get("sensors", {}).get("-500", {}).get("all", {})
    brie = scored.get("rotterdam.brienenoordbrug", {}).get("sensors", {}).get("-250", {}).get("all", {})

    return tag, w_str, {
        "block_median_rmse": sum_blk["median_rmse"],
        "all5_median_rmse": sum_all["median_rmse"],
        "windy_median_rmse": sum_blk["median_rmse_windy"],
        "willmott": sum_blk["median_willmott"],
        "median_stratification_rmse": sum_blk["median_stratification_rmse"],
        "lekhaven_strat_median_obs_vs_mod": [
            lek.get("stratification", {}).get("median_measured"),
            lek.get("stratification", {}).get("median_model"),
        ],
        "lekhaven_strat_p95_obs_vs_mod": [
            lek.get("stratification", {}).get("p95_measured"),
            lek.get("stratification", {}).get("p95_model"),
        ],
        "spijkenisse_strat_p95_obs_vs_mod": [
            spij.get("stratification", {}).get("p95_measured"),
            spij.get("stratification", {}).get("p95_model"),
        ],
        "lekhaven_deep_700_med_obs_vs_mod": [
            lek.get("sensors", {}).get("-700", {}).get("all", {}).get("median_measured"),
            lek.get("sensors", {}).get("-700", {}).get("all", {}).get("median_model"),
        ],
        "brienenoord_top_250_med_obs_vs_mod": [brie.get("median_measured"), brie.get("median_model")],
        "kinderdijk_500_med_obs_vs_mod": [kin.get("median_measured"), kin.get("median_model")],
    }


def _ensure_rotterdam_cache(windows: list[str], days: float = 14.0) -> None:
    _patch_rotterdam_harness()
    C2_CACHE.mkdir(parents=True, exist_ok=True)
    sensors = sw_exp.Sensors(C2_CACHE)
    wind = sw_exp.Wind(C2_CACHE)
    for w_str in windows:
        sp = C2_CACHE / f"series_{w_str}.pkl"
        if sp.exists() and sp.stat().st_size > 1000:
            continue
        series = network_check.Series(sp)
        t0 = sw_exp.day(w_str)
        t_spin = t0 - sw_exp.SPIN_UP_S
        steps = int((days * 86400 + sw_exp.SPIN_UP_S) / 300)
        t_end = t_spin + steps * 300
        print(f"  [C22] Prefetching RWS/KNMI Rotterdam cache for {w_str}...", flush=True)
        cfg, _, _ = sw_exp.network_for(series, t_spin, steps, None)
        for j_site in cfg.get("salt", {}).get("boundary", {}).values():
            series("rws", j_site["site"], "chloride", t_spin - 86400, t_end + 86400)
        for site in [sw_exp.SEA_SITE, *sw_exp.SENSORS.keys()]:
            sensors.get(site, t_spin - 86400, t_end + 86400)
        wind.series(t_spin, t_end)


def run_suite_c22a_rotterdam_ridamped_stratification() -> dict:
    t0 = time.perf_counter()
    windows = ["2022-10-01", "2026-09-05", "2026-11-13"]
    _ensure_rotterdam_cache(windows, days=14.0)
    arms = [
        ("c2_undamped_3L_harbours", 0.0, 0.0, 3e-5),
        ("ri_mild_a2_b1", 2.0, 1.0, 3e-5),
        ("ri_mod_a5_b2p5", 5.0, 2.5, 2.5e-5),
        ("ri_firm_a9_b4", 9.0, 4.0, 2.0e-5),
    ]
    # Execute all 12 (arm x window) 3-Layer Rotterdam jobs in ONE parallel 12-worker pass across 32 vCPUs,
    # then select best_tag STRICTLY on 2022-10-01 calibration only (`0` leakage from 2026 blind windows)!
    all_tasks = [(tag, w, 14.0, a, b, ex_b) for w in windows for (tag, a, b, ex_b) in arms]
    grid_res: dict[str, dict[str, dict]] = {w: {} for w in windows}
    with cf.ProcessPoolExecutor(max_workers=12) as ex:
        for tag, w_str, rep in ex.map(_rotterdam_worker, all_tasks):
            grid_res[w_str][tag] = rep

    cal_res = grid_res["2022-10-01"]
    spec_lookup = {t[0]: (t[1], t[2], t[3]) for t in arms}
    best_tag = min(
        ["ri_mild_a2_b1", "ri_mod_a5_b2p5", "ri_firm_a9_b4"],
        key=lambda k: cal_res[k]["all5_median_rmse"] + 0.5 * cal_res[k]["median_stratification_rmse"],
    )
    a_best, b_best, ex_best = spec_lookup[best_tag]

    blind_res: dict[str, dict] = {}
    for w_str in ["2026-09-05", "2026-11-13"]:
        blind_res[w_str] = {
            "c2_undamped_3L_harbours": grid_res[w_str]["c2_undamped_3L_harbours"],
            "c22_ridamped_3L_harbours": grid_res[w_str][best_tag],
        }

    return {
        "wall_s": round(time.perf_counter() - t0, 2),
        "oct2022_calibration": cal_res,
        "selected_ri_candidate": {"tag": best_tag, "alpha_exch": a_best, "beta_ent": b_best, "exchange_base": ex_best},
        "blind_held_out": blind_res,
    }


def run_suite_c22b_2layer_baroclinic_stamukhi_keel() -> dict:
    """True 2-way baroclinic `fdmr_py.Layered` 40-km under-ice shelf with inverted downward-protruding
    Stamukhi pressure-ridge surface keel at face `km 16` (`draft = 0.0, 3.2, 5.5 m`, `porosity = 0.04`)."""
    t0 = time.perf_counter()
    n_cells = 40
    dx = 1000.0
    width = 3500.0
    bed = -16.0
    cells = [([bed, bed + 2.0, 6.0], [width * 0.9, width, width * 1.02], [width * 0.9 + 4.0, width + 8.0, width + 20.0], dx) for _ in range(n_cells)]
    faces = [(-1, 0, 0.5 * dx, 90.0, -1, 1)]
    for i in range(n_cells - 1):
        faces.append((i, i + 1, dx, 90.0, len(faces) - 1, len(faces) + 1))
    faces.append((n_cells - 1, -2, 0.5 * dx, 90.0, len(faces) - 1, -1))

    prm = {"manning": 0.022, "interfacial": 2.5e-4, "entrainment": 1.5e-5, "exchange": 1.0e-5, "instability_exchange": 1e-3, "dispersion": 25.0}
    dt = 300.0
    n_steps = int(12 * 86400 // dt)  # 12 days of winter river inflow under fast ice
    q_river = 950.0
    s_river = 0.5
    s_ocean = 31.5

    cases = {}
    for cname, keel_m in [("no_stamukhi_keel_0m", 0.0), ("moderate_stamukhi_keel_3p2m", 3.2), ("deep_stamukhi_keel_5p5m", 5.5)]:
        blk = fdmr_py.Layered(cells, faces, 2, layers=2, **prm)
        blk.set_transport_scheme("PortSplitMinmod")
        blk.set_ri_damping(12.0, 5.0)
        blk.set_still(0.0, [-1.8], [18.0, s_ocean])
        if keel_m > 0.0:
            # Stamukhi grounded fast-ice ridge keel at km 16 (face 16)
            blk.set_face_surface_keel(16, keel_m, 0.03)

        b_now = [
            ("flow", q_river, [], [s_river]),
            ("level", 0.0, [-1.5], [26.0, s_ocean]),
        ]
        for _ in range(n_steps):
            blk.advance(dt, b_now, b_now, (0.0, 0.0), (0.0, 0.0))

        lv = blk.levels()
        sal = blk.salinities()
        # Upper layer thickness h_0(x) = lv[i][0] - lv[i][1] and salinity s_0(x) = sal[i][0]
        h0 = np.array([float(lv[i][0] - lv[i][1]) for i in range(n_cells)])
        eta0 = np.array([float(lv[i][0]) for i in range(n_cells)])
        s0 = np.array([float(sal[i][0]) for i in range(n_cells)])

        cases[cname] = {
            "keel_draft_m": keel_m,
            "landward_lake_mean_km2_to_km14_thickness_m": round(float(np.mean(h0[2:15])), 3),
            "landward_lake_km12_thickness_m": round(float(h0[12]), 3),
            "landward_lake_km12_salinity_psu": round(float(s0[12]), 2),
            "landward_piezometric_setup_cm": round(100.0 * float(eta0[12] - eta0[22]), 2),
            "seaward_shelf_km22_thickness_m": round(float(h0[22]), 3),
            "seaward_shelf_km22_salinity_psu": round(float(s0[22]), 2),
            "across_keel_thickness_step_m": round(float(h0[14] - h0[18]), 3),
            "across_keel_salinity_front_psu": round(float(s0[18] - s0[14]), 2),
        }

    return {"wall_s": round(time.perf_counter() - t0, 2), "cases": cases}


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C22: Ri_g-DAMPED ROTTERDAM 3L STRATIFICATION & 2L BAROCLINIC STAMUKHI KEELS ===", flush=True)
    s22a = run_suite_c22a_rotterdam_ridamped_stratification()
    s22b = run_suite_c22b_2layer_baroclinic_stamukhi_keel()

    summary = {
        "campaign": "C22_RiDamped_Rotterdam3L_Stratification_and_2L_Baroclinic_Stamukhi_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "suite_c22a_rotterdam_3L_ridamped_stratification": s22a,
        "suite_c22b_2L_baroclinic_stamukhi_keel": s22b,
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C22 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
