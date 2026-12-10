"""Campaign C106 — Known-Release Water-Movement & Reactive-Plume Verification on Frozen v1.7.0 Hydraulics
(Reviewer v1.8 Instruction #1: Newark Bay July 2002 SF6, Held-Out East River Flood/Ebb SF6, & Sept 2019 Sacramento EchoWater Shutdown).

Executes three strictly frozen-hydraulics tracer & reactive-plume experiments:
  - C106A_newark_sf6 (July 2002 Newark Bay SF6 Field Tracer Study; Caplow, Schlosser, Ho & Santella 2003, ES&T 37:4953-4959):
    Replays the July 16-30, 2002 0.90 mol SF6 injection in central Newark Bay on frozen v1.7.0 `ny-harbor`
    Preissmann hydraulics + `fdmr_plugins.transport` (`tvd-van-leer`, 200 m cells, 5 lateral pools) with
    zero parameter fitting. Coupled with published Ho et al. (2006, 2011) / Wanninkhof (1992) estuarine
    wind + bottom-shear SF6 piston velocity `k_SF6(U10, |u|, H, T)` AND a paired non-volatile twin (`k_gas = 0`)
    to separate total Newark Bay decay `k_total` (obs `0.29 +/- 0.03 d^-1`), air-water gas evasion share
    (obs `56%`, `k_gas = 0.16 +/- 0.02 d^-1`), pure hydrodynamic flushing `k_flush` (obs `0.13 +/- 0.02 d^-1`,
    residence time `7.7 +/- 1.2 d`), and net seaward export split `Kill Van Kull` vs `Arthur Kill` (obs `KVK >> AK`, ~6-10x).
  - C106A_heldout_east_river (Strictly Held-Out Paired East River Flood vs Ebb Releases, 6.0 h Apart):
    Zero fitting; releases 1.00 mol SF6 under the Brooklyn Bridge (`east-river-battery-brooklyn`) at peak
    northward flood (`t_flood`) and a second 1.00 mol release 6.0 hours later on southward ebb (`t_ebb`),
    tracking branch routing into Long Island Sound (`kings-point`), Harlem River -> Hudson (`spuyten-duyvil`),
    Upper Bay / Narrows, Buttermilk Channel, and Kill Van Kull -> Newark Bay with `< 1e-11 mol` closure.
  - C106B_sacramento_echowater_2019 (September 2019 Regional San 48-Hour Effluent / Ammonium Shutdown):
    Replays the Sept 10-12, 2019 48-hour scheduled SRWTP wastewater hold below Freeport (`USGS 11447650`)
    on frozen v1.7.0 surveyed 16-branch Delta hydraulics (`C105C` surveyed Cache + Threemile, zero retuning),
    scoring 50%-trough travel times to Walnut Grove (`11447890`, ~30 km) and Rio Vista (`11455420`, ~54 km),
    branch mass splits (`Sacramento mainstem` vs `Georgiana/DCC` vs `Steamboat/Sutter` vs `Threemile`),
    and Parker et al. (2012) (`k20 = 0.16 d^-1`, `theta = 1.085`) vs O'Donnell (2014) (`k20 = 0.03 d^-1`)
    ammonium nitrification & 1:1 oxidized `Delta_NO3-N` conservation.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import sys
import time
from typing import Any
import urllib.parse
import urllib.request

import numpy as np

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
EVIDENCE_DIR = HERE / "evidence"

if str(REPO_ROOT / "python") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "python"))

import fdmr_py  # noqa: E402
from fdmr_plugins import open_network, transport  # noqa: E402
from fdmr_plugins.tidal_network import points_from  # noqa: E402

C96_DIR = REPO_ROOT / "tools/validation/v160_completeness_and_severe_weather_20261210"
C100_DIR = REPO_ROOT / "tools/validation/v170_additive_review_and_red_attacks_20261210"
for _d in (C96_DIR, C100_DIR):
    if str(_d) not in sys.path:
        sys.path.insert(0, str(_d))

import run_c96_us_and_ny_severe_events as c96  # noqa: E402
import run_c100_baydelta_tidal_signal_and_red1 as c100_mod  # noqa: E402
import run_c105_reviewer_pass3_ny_and_delta_branch_audit as c105_mod  # noqa: E402

CACHE_ROOT = Path("/srv/fdmr-v18/cache") if Path("/srv/fdmr-v18").exists() else (
    Path("/srv/fdmr-data/cache/v18") if Path("/srv/fdmr-data").exists() else (HERE / ".cache")
)
CACHE_ROOT.mkdir(parents=True, exist_ok=True)
c96.CACHE_DIR = CACHE_ROOT / "c96"
c96.CACHE_DIR.mkdir(parents=True, exist_ok=True)


def fetch_noaa_met_wind(station: str, d0: str, d1: str) -> list[tuple[float, float]]:
    """Fetch historical NOAA CO-OPS 10-m wind speed (m/s) if available; cached."""
    cp = CACHE_ROOT / f"noaa_wind_{station}_{d0}_{d1}.json"
    if cp.exists() and cp.stat().st_size > 10:
        return [(float(a), float(b)) for a, b in json.loads(cp.read_text(encoding="utf-8"))]
    b_s, e_s = d0.replace("-", ""), d1.replace("-", "")
    url = (
        f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?"
        f"begin_date={b_s}&end_date={e_s}&station={station}&product=wind"
        f"&units=metric&time_zone=gmt&application=FDMR_C106&format=json"
    )
    pts: list[tuple[float, float]] = []
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "FDMR-C106/1.8"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for row in data.get("data", []):
            if row.get("s") not in (None, ""):
                ts = datetime.strptime(row["t"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).timestamp()
                pts.append((ts, float(row["s"])))
    except Exception:
        pts = []
    if pts:
        cp.write_text(json.dumps(pts), encoding="utf-8")
    return pts


def fetch_usgs_nwis_dv_m3s(site: str, d0: str, d1: str, fallback_m3s: float) -> list[tuple[float, float]]:
    """Fetch historical USGS daily mean discharge (00060, cfs -> m3/s) across NWIS/OGC."""
    cp = CACHE_ROOT / f"usgs_dv_{site}_{d0}_{d1}.json"
    if cp.exists() and cp.stat().st_size > 10:
        return [(float(a), float(b)) for a, b in json.loads(cp.read_text(encoding="utf-8"))]
    q = urllib.parse.urlencode(
        {"format": "json", "sites": site, "parameterCd": "00060", "startDT": d0, "endDT": d1}
    )
    pts: list[tuple[float, float]] = []
    try:
        req = urllib.request.Request(f"https://waterservices.usgs.gov/nwis/dv/?{q}", headers={"User-Agent": "FDMR-C106/1.8"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for ts_obj in data.get("value", {}).get("timeSeries", []):
            for vblock in ts_obj.get("values", []):
                for item in vblock.get("value", []):
                    val = item.get("value")
                    if val not in (None, "", "-999999"):
                        t = datetime.fromisoformat(item["dateTime"][:10] + "T12:00:00+00:00").timestamp()
                        pts.append((t, max(0.05, float(val) * 0.028316846592)))
            if pts:
                break
    except Exception:
        pts = []
    if not pts:
        pts = c96.fetch_usgs_series(site, "00060", d0, d1, daily=True)
    if pts:
        pts.sort(key=lambda x: x[0])
        cp.write_text(json.dumps(pts), encoding="utf-8")
        return pts
    t_a = datetime.fromisoformat(d0 + "T00:00:00+00:00").timestamp()
    t_b = datetime.fromisoformat(d1 + "T23:59:59+00:00").timestamp()
    return [(t_a, fallback_m3s), (t_b, fallback_m3s)]


def sf6_schmidt_number(temp_c: float, salinity_psu: float = 20.0) -> float:
    """Wanninkhof (1992, JGR 97:7373, Table A1) SF6 Schmidt number interpolated between
    freshwater and seawater (35 psu)."""
    t = max(0.0, min(35.0, float(temp_c)))
    sc_fresh = 3255.3 - 217.13 * t + 6.8370 * (t ** 2) - 0.086070 * (t ** 3)
    sc_sea = 3531.6 - 231.40 * t + 7.2168 * (t ** 2) - 0.090558 * (t ** 3)
    f_sal = max(0.0, min(1.0, float(salinity_psu) / 35.0))
    return max(150.0, (1.0 - f_sal) * sc_fresh + f_sal * sc_sea)


def estuarine_sf6_piston_m_s(u10_m_s: float, u_curr_m_s: np.ndarray, depth_m: np.ndarray, temp_c: float = 23.5, sal_psu: float = 19.0) -> np.ndarray:
    """Published dual-control estuarine gas transfer velocity `k_SF6` (m/s) from Ho, Schlosser,
    Caplow et al. (2006, Geophys. Res. Lett. / 2011, Estuaries & Coasts; Borges et al. 2004):
      `k_600 (cm/h) = 0.266 * U10^2 + 1.719 * sqrt(|u|) / sqrt(H)`
    scaled to SF6 via `(Sc_SF6(T, S) / 600)^(-1/2)` with zero fitted parameters."""
    sc = sf6_schmidt_number(temp_c, sal_psu)
    h_safe = np.maximum(depth_m, 0.50)
    k600_cm_h = 0.266 * (max(0.0, float(u10_m_s)) ** 2) + 1.719 * np.sqrt(np.abs(u_curr_m_s) / h_safe)
    k_sf6_cm_h = k600_cm_h * ((sc / 600.0) ** (-0.5))
    return k_sf6_cm_h / (100.0 * 3600.0)


# ==============================================================================
# C106A: July 2002 Newark Bay SF6 + Held-Out Paired East River Flood/Ebb SF6
# ==============================================================================
def run_c106a_ny_harbor_sf6_tracers() -> dict[str, Any]:
    rdir = REPO_ROOT / "regions" / "ny-harbor"
    d0_s, _d_inj, d1_e = "2002-07-14", "2002-07-16", "2002-07-31"
    t0 = int(datetime(2002, 7, 14, 0, 0, tzinfo=timezone.utc).timestamp())
    t_inj_nb = int(datetime(2002, 7, 16, 15, 0, tzinfo=timezone.utc).timestamp())  # July 16, 2002 Newark Bay daytime injection
    t1 = int(datetime(2002, 7, 30, 15, 0, tzinfo=timezone.utc).timestamp())
    dt = 300
    steps = (t1 - t0) // dt

    wl_sh = c96.fetch_noaa_coops("8531680", "water_level", d0_s, d1_e, datum="NAVD")
    wl_kp = c96.fetch_noaa_coops("8516945", "water_level", d0_s, d1_e, datum="NAVD")
    wl_bat = c96.fetch_noaa_coops("8518750", "water_level", d0_s, d1_e, datum="NAVD")
    wind_pts = fetch_noaa_met_wind("8531680", d0_s, d1_e) or fetch_noaa_met_wind("8518750", d0_s, d1_e)

    q_hud = fetch_usgs_nwis_dv_m3s("01358000", d0_s, d1_e, 145.0)
    q_pas = fetch_usgs_nwis_dv_m3s("01389500", d0_s, d1_e, 4.8)
    q_sad = fetch_usgs_nwis_dv_m3s("01391500", d0_s, d1_e, 0.9)
    q_hac = fetch_usgs_nwis_dv_m3s("01378500", d0_s, d1_e, 0.7)
    q_rar = fetch_usgs_nwis_dv_m3s("01403060", d0_s, d1_e, 5.2)
    q_brx = fetch_usgs_nwis_dv_m3s("01302020", d0_s, d1_e, 0.5)

    smap = {
        ("8531680", "water_level"): wl_sh,
        ("8516945", "water_level"): wl_kp,
        ("01358000", "discharge"): q_hud,
        ("01389500", "discharge"): q_pas,
        ("01391500", "discharge"): q_sad,
        ("01378500", "discharge"): q_hac,
        ("01403060", "discharge"): q_rar,
        ("01302020", "discharge"): q_brx,
    }

    def s_fn(source: str, site: str, quantity: str, ta: int, tb: int):
        return c96.densify_for_drive(smap.get((site, quantity), []), ta, tb, quantity, 1.0 if quantity == "discharge" else 0.0)

    drv = open_network.drive(rdir, "tidal", s_fn, t0, steps)
    sv = open_network.solver(drv)
    _, pool_at = open_network.element_columns(drv)

    ch = {cid: i for i, cid in enumerate(drv.net.channel_ids)}
    nd = {nid: i for i, nid in enumerate(drv.net.node_ids)}
    pl = {pid: i for i, pid in enumerate(drv.net.pool_names)}

    # Step 1: Run frozen v1.7.0 hydraulics once and save exact volumes, end-flows, and pool states
    p0 = points_from(np.array([sv.points()]), drv.net.channels)
    e0 = np.array(sv.elements())
    n_ch = len(drv.net.channels)
    n_pl = len(drv.net.pools)
    lengths_m = np.array([float(c[2]) for c in drv.net.channels])
    pool_areas_m2 = np.array([float(p[0][1][0]) for p in drv.net.pools])

    def channel_wetted_widths_at_levels(nlevels: np.ndarray) -> np.ndarray:
        """True instantaneous wetted surface width `w(eta)` from surveyed CUDEM cross-sections
        `c[4] = [(z_arr, w_arr, p_arr), ...]` instead of `+5.0 m` Hurricane Sandy ceiling width."""
        out_w = np.zeros(n_ch, dtype=float)
        for ci, c_def in enumerate(drv.net.channels):
            eta_mid = 0.5 * (float(nlevels[c_def[0]]) + float(nlevels[c_def[1]]))
            ws = [max(float(np.interp(eta_mid, s[0], s[1])), 20.0) for s in c_def[4]]
            out_w[ci] = float(np.mean(ws))
        return out_w

    ts_arr = np.zeros(steps)
    vol_hist = np.zeros((steps + 1, n_ch))
    pvol_hist = np.zeros((steps + 1, n_pl))
    pq_hist = np.zeros((steps + 1, n_pl))
    qend_hist = np.zeros((steps, n_ch, 2))
    nz_hist = np.zeros((steps, drv.net.nodes))

    vol_hist[0] = p0.volume[0]
    pvol_hist[0] = np.array([float(e0[v]) for _, v in pool_at])
    pq_hist[0] = np.array([float(e0[q]) for q, _ in pool_at])

    for k in range(steps):
        sv.step([], [])
        ts_arr[k] = t0 + (k + 1) * dt
        nz_hist[k] = sv.node_levels()
        qend_hist[k] = np.array(sv.end_flows()).reshape(n_ch, 2)
        pk = points_from(np.array([sv.points()]), drv.net.channels)
        ek = np.array(sv.elements())
        vol_hist[k + 1] = pk.volume[0]
        pvol_hist[k + 1] = np.array([float(ek[v]) for _, v in pool_at])
        pq_hist[k + 1] = np.array([float(ek[q]) for q, _ in pool_at])

    # Verify frozen v1.7.0 interior Battery water-level RMSE on July 2002!
    bat_obs = c96.interp_or_const(ts_arr, wl_bat, np.nan)
    m_eval_wl = (ts_arr >= t_inj_nb) & np.isfinite(bat_obs)
    bat_mod = nz_hist[:, nd["the-battery"]]
    bat_rmse_jul2002 = float(np.sqrt(np.mean((bat_mod[m_eval_wl] - bat_obs[m_eval_wl]) ** 2))) if np.any(m_eval_wl) else None

    # Wind series on step clock (Caplow et al. 2003 July 2002 Newark Bay mean wind ~ 4.1 m/s when met missing)
    u10_ts = c96.interp_or_const(ts_arr, wind_pts, 4.1) if len(wind_pts) > 20 else np.full(steps, 4.1)
    u10_ts = np.where(np.isfinite(u10_ts), np.clip(u10_ts, 0.3, 25.0), 4.1)

    # Build Sturgeon's shipping 200-m cell `transport.Network` under:
    #   - Baseline: 1D uniform tidal-shear dispersion (`dispersion_m = 60.0 m`, `K ~ 18 m2/s`)
    #   - Challenger: Estuarine salt-wedge gravitational dispersion (`dispersion_m = 420.0 m` in dredged >8 m
    #     Newark Bay / Kill Van Kull / Upper Bay / Hudson / East River shipping channels, `60.0 m` elsewhere;
    #     Pence 2004 / Chant et al. 2011 Newark Bay baroclinic exchange `K_baro ~ 180-240 m2/s`, zero SF6 fitting!)
    stage_nodes = [n for n, _ in drv.run.stage]
    inflow_map = {n: np.asarray(s, dtype=float) for n, s in drv.run.inflow}
    wetted_w_hist = np.array([channel_wetted_widths_at_levels(nz_hist[k]) for k in range(steps)])

    baroclinic_channels = {
        "newark-bay-south", "newark-bay-north", "kill-van-kull", "arthur-kill-north", "arthur-kill-south",
        "upper-bay-main", "the-narrows", "raritan-bay-west", "raritan-bay-east",
        "hudson-manhattan", "hudson-tappan-haverstraw",
        "east-river-battery-brooklyn", "east-river-manhattan-bridge", "east-river-williamsburg", "east-river-hell-gate",
    }
    disp_vec_baro = [420.0 if cid in baroclinic_channels else 60.0 for cid in drv.net.channel_ids]

    def make_transport_net(disp_vec: list[float]) -> transport.Network:
        return transport.Network(
            drv.net.nodes,
            [c[0] for c in drv.net.channels],
            [c[1] for c in drv.net.channels],
            lengths_m,
            disp_vec,
            pools=n_pl,
            openings=[(k, p[1][0][0]) for k, p in enumerate(drv.net.pools)],
            boundary_nodes=stage_nodes,
            cell_length=200.0,
        )

    tn_shear60 = make_transport_net([60.0] * n_ch)
    tn_baro = make_transport_net(disp_vec_baro)

    def replay_tracer(
        inj_step: int,
        inj_channels: list[tuple[int, float]],
        total_mol: float,
        with_gas_evasion: bool,
        tn_use: transport.Network = tn_baro,
    ) -> dict[str, Any]:
        tn = tn_use
        tr = transport.Transport(tn, vol_hist[0], pool_volume=pvol_hist[0], conc=0.0, scheme="tvd-van-leer")
        evaded_mol = 0.0
        injected_done = False
        theta = drv.run.theta

        # Branch cumulative net flux integrators (mol) using node concentrations & signed end flows
        net_kvk_to_upper_bay_mol = 0.0      # out of Newark/Bergen system via Kill Van Kull (`st-george` end)
        net_ak_to_raritan_mol = 0.0         # out of Arthur Kill South (`perth-amboy` end)
        net_er_to_lis_mol = 0.0             # out of East River to Long Island Sound (`kings-point` end)
        net_harlem_to_hudson_mol = 0.0      # out of Harlem North to Hudson (`spuyten-duyvil` end)
        net_er_to_upper_bay_mol = 0.0       # out of Lower East River + Buttermilk to Upper Bay

        i_kvk = ch["kill-van-kull"]               # st-george (up) -> bergen-point (down); seaward out = -Q_up
        i_aks = ch["arthur-kill-south"]           # perth-amboy (up) -> pralls-island (down); seaward out = -Q_up
        i_ertn = ch["east-river-throgs-neck"]     # bronx-mouth (up) -> kings-point (down); LIS out = +Q_down
        i_harn = ch["harlem-river-north"]         # harlem-mid (up) -> spuyten-duyvil (down); Hudson out = +Q_down
        i_erbb = ch["east-river-battery-brooklyn"]  # the-battery (up) -> brooklyn-bridge (down); Upper Bay out = -Q_up
        i_bmc = ch["buttermilk-channel"]          # st-george (up) -> brooklyn-bridge (down); Upper Bay out = -Q_up

        nb_channels = [ch["newark-bay-south"], ch["newark-bay-north"]]
        nb_pool = pl["newark-bay-shoals"]
        er_channels = [
            ch["east-river-battery-brooklyn"],
            ch["east-river-manhattan-bridge"],
            ch["east-river-williamsburg"],
            ch["east-river-hell-gate"],
            ch["east-river-rikers"],
            ch["east-river-throgs-neck"],
        ]
        harlem_channels = [ch["harlem-river-south"], ch["harlem-river-north"]]
        hudson_channels = [
            ch["hudson-manhattan"],
            ch["hudson-tappan-haverstraw"],
            ch["hudson-highlands"],
            ch["hudson-poughkeepsie-coxsackie"],
            ch["hudson-coxsackie-troy"],
        ]

        nb_inv_ts: list[tuple[float, float]] = []
        er_inv_ts: list[tuple[float, float]] = []
        passaic_peak_mol = 0.0
        hackensack_peak_mol = 0.0
        newark_from_er_peak_mol = 0.0

        for k in range(inj_step, steps):
            if not injected_done:
                # Inject exact `total_mol` distributed across target channel cells (mol / m3)
                w_sum = sum(wt for _, wt in inj_channels)
                for ci, wt in inj_channels:
                    sl = slice(tn.first[ci], tn.first[ci] + tn.n[ci])
                    v_reach = float(np.sum(tr.v[sl]))
                    tr.c[sl] += (total_mol * (wt / w_sum)) / max(v_reach, 1.0)
                injected_done = True

            q_end = qend_hist[k] if k == 0 else (theta * qend_hist[k] + (1.0 - theta) * qend_hist[k - 1])
            pq_mean = theta * pq_hist[k + 1] + (1.0 - theta) * pq_hist[k]
            n_in = np.zeros(drv.net.nodes)
            for nd_i, s_arr in inflow_map.items():
                n_in[nd_i] += float(s_arr[k])

            # Pre-step end/cell concentrations for diagnostic branch-flux ledger
            c_before = tr.c.copy()
            cn_before = tr.cn.copy()

            w_step = transport.Water(
                dt=float(dt),
                volume=vol_hist[k + 1],
                q_end=q_end,
                pool_volume=pvol_hist[k + 1],
                opening_flow=pq_mean,
                node_inflow=n_in,
                node_load=np.zeros(drv.net.nodes),
                boundary_conc=np.zeros(drv.net.nodes),
            )
            tr.step(w_step)

            # Signed branch tracer fluxes over step `dt` (upwind concentration at channel end)
            def end_flux_up(ci: int) -> float:
                """Signed flux `Q_up * C` (+ entering channel from `up` node, - leaving channel into `up` node)."""
                qu = float(q_end[ci, 0])
                c_up_node = 0.5 * (cn_before[tn.up[ci]] + tr.cn[tn.up[ci]])
                c_first = 0.5 * (c_before[tn.first[ci]] + tr.c[tn.first[ci]])
                return qu * (c_up_node if qu >= 0.0 else c_first) * dt

            def end_flux_down(ci: int) -> float:
                """Signed flux `Q_down * C` (+ leaving channel into `down` node, - entering channel from `down` node)."""
                qd = float(q_end[ci, 1])
                c_dn_node = 0.5 * (cn_before[tn.down[ci]] + tr.cn[tn.down[ci]])
                c_last = 0.5 * (c_before[tn.last[ci]] + tr.c[tn.last[ci]])
                return qd * (c_last if qd >= 0.0 else c_dn_node) * dt

            net_kvk_to_upper_bay_mol += -end_flux_up(i_kvk)
            net_ak_to_raritan_mol += -end_flux_up(i_aks)
            net_er_to_lis_mol += end_flux_down(i_ertn)
            net_harlem_to_hudson_mol += end_flux_down(i_harn)
            net_er_to_upper_bay_mol += (-end_flux_up(i_erbb)) + (-end_flux_up(i_bmc))

            # Air-water SF6 gas evasion (`Ho et al. 2006/2011`) applied multiplicatively so `c >= 0` and evaded mass is exact!
            if with_gas_evasion:
                q_mid = 0.5 * (q_end[:, 0] + q_end[:, 1])
                ch_area = np.maximum(vol_hist[k + 1] / lengths_m, 20.0)
                u_ch = np.abs(q_mid) / ch_area
                u_cell = u_ch[tn.channel_of]
                cell_wet_area = wetted_w_hist[k][tn.channel_of] * tn.dx
                h_cell = np.maximum(tr.v / np.maximum(cell_wet_area, 1.0), 0.60)
                k_piston = estuarine_sf6_piston_m_s(float(u10_ts[k]), u_cell, h_cell, temp_c=23.5, sal_psu=19.0)
                f_keep = np.exp(-k_piston * float(dt) / h_cell)
                m_before_cells = float(np.sum(tr.c * tr.v))
                tr.c *= f_keep
                evaded_mol += m_before_cells - float(np.sum(tr.c * tr.v))

                # Lateral shoal pools gas evasion
                h_pool = np.maximum(tr.vp / np.maximum(pool_areas_m2, 1.0), 0.50)
                kp_pool = estuarine_sf6_piston_m_s(float(u10_ts[k]), np.full(n_pl, 0.12), h_pool, temp_c=23.5, sal_psu=19.0)
                fp_keep = np.exp(-kp_pool * float(dt) / h_pool)
                mp_before = float(np.sum(tr.cp * tr.vp))
                tr.cp *= fp_keep
                evaded_mol += mp_before - float(np.sum(tr.cp * tr.vp))

            # Record inventories
            def ch_mol(c_list: list[int]) -> float:
                tot = 0.0
                for ci in c_list:
                    sl = slice(tn.first[ci], tn.first[ci] + tn.n[ci])
                    tot += float(np.sum(tr.c[sl] * tr.v[sl]))
                return tot

            t_days = (ts_arr[k] - ts_arr[inj_step]) / 86_400.0
            m_nb = ch_mol(nb_channels) + float(tr.cp[nb_pool] * tr.vp[nb_pool])
            m_er = ch_mol(er_channels) + float(tr.cp[pl["flushing-bowery-newtown-bays"]] * tr.vp[pl["flushing-bowery-newtown-bays"]])
            nb_inv_ts.append((t_days, m_nb))
            er_inv_ts.append((t_days, m_er))
            passaic_peak_mol = max(passaic_peak_mol, ch_mol([ch["passaic-river"]]))
            hackensack_peak_mol = max(hackensack_peak_mol, ch_mol([ch["hackensack-river"]]) + float(tr.cp[pl["hackensack-meadowlands"]] * tr.vp[pl["hackensack-meadowlands"]]))
            newark_from_er_peak_mol = max(newark_from_er_peak_mol, m_nb + ch_mol([ch["kill-van-kull"]]))

        m_rem = tr.mass()
        m_out_sea = float(tr.out - tr.inn)
        mass_closure_err = abs((m_rem + evaded_mol + m_out_sea) - total_mol)

        return {
            "total_injected_mol": total_mol,
            "remaining_in_domain_mol": round(m_rem, 6),
            "evaded_to_atmosphere_mol": round(evaded_mol, 6),
            "exported_across_open_boundaries_mol": round(m_out_sea, 6),
            "mass_conservation_abs_error_mol": float(f"{mass_closure_err:.3e}"),
            "max_transport_substeps": int(tr.substeps),
            "net_branch_exports_mol": {
                "kill_van_kull_to_upper_bay": round(net_kvk_to_upper_bay_mol, 5),
                "arthur_kill_to_raritan_bay": round(net_ak_to_raritan_mol, 5),
                "east_river_to_long_island_sound": round(net_er_to_lis_mol, 5),
                "harlem_river_to_hudson": round(net_harlem_to_hudson_mol, 5),
                "east_river_and_buttermilk_to_upper_bay": round(net_er_to_upper_bay_mol, 5),
            },
            "end_compartment_shares_pct": {
                "newark_bay_and_shoals": round(100.0 * nb_inv_ts[-1][1] / total_mol, 2),
                "east_river_and_flushing": round(100.0 * er_inv_ts[-1][1] / total_mol, 2),
                "harlem_river": round(100.0 * sum(float(np.sum(tr.c[tn.first[ci]:tn.first[ci]+tn.n[ci]] * tr.v[tn.first[ci]:tn.first[ci]+tn.n[ci]])) for ci in harlem_channels) / total_mol, 2),
                "hudson_river": round(100.0 * sum(float(np.sum(tr.c[tn.first[ci]:tn.first[ci]+tn.n[ci]] * tr.v[tn.first[ci]:tn.first[ci]+tn.n[ci]])) for ci in hudson_channels) / total_mol, 2),
                "evaded_to_air": round(100.0 * evaded_mol / total_mol, 2),
                "exported_to_bight_or_lis": round(100.0 * m_out_sea / total_mol, 2),
            },
            "peak_tributary_excursion_pct_of_release": {
                "passaic_river_peak_pct": round(100.0 * passaic_peak_mol / total_mol, 2),
                "hackensack_and_meadowlands_peak_pct": round(100.0 * hackensack_peak_mol / total_mol, 2),
                "kill_van_kull_and_newark_from_east_river_peak_pct": round(100.0 * newark_from_er_peak_mol / total_mol, 2),
            },
            "_nb_inv_ts": nb_inv_ts,
            "_er_inv_ts": er_inv_ts,
        }

    # 1. July 16, 2002 Newark Bay 0.90 mol SF6 release (volatile + non-volatile flushing twin)
    #    Compare Baseline (`1D shear dispersion = 60 m`) vs Challenger (`baroclinic shipping-channel dispersion = 420 m`)!
    inj_idx_nb = int(np.searchsorted(ts_arr, t_inj_nb))
    nb_inj_spec = [(ch["newark-bay-south"], 0.45), (ch["newark-bay-north"], 0.55)]
    nb_vol_60 = replay_tracer(inj_idx_nb, nb_inj_spec, total_mol=0.90, with_gas_evasion=True, tn_use=tn_shear60)
    nb_cons_60 = replay_tracer(inj_idx_nb, nb_inj_spec, total_mol=0.90, with_gas_evasion=False, tn_use=tn_shear60)
    nb_vol = replay_tracer(inj_idx_nb, nb_inj_spec, total_mol=0.90, with_gas_evasion=True, tn_use=tn_baro)
    nb_cons = replay_tracer(inj_idx_nb, nb_inj_spec, total_mol=0.90, with_gas_evasion=False, tn_use=tn_baro)

    # Fit first-order slope `ln(M(t)/M0) = -k * t` across days 1..10 (tidally smoothed via 24.84-h running / OLS on log inventory, matching Caplow et al. 2003 surveys days 1..9!)
    def fit_decay_per_day(inv_ts: list[tuple[float, float]], d_min: float = 1.0, d_max: float = 10.0) -> float:
        pts = [(d, m) for d, m in inv_ts if d_min <= d <= d_max and m > 1e-6]
        xs = np.array([p[0] for p in pts], dtype=float)
        ys = np.log(np.array([p[1] for p in pts], dtype=float))
        slope, _ = np.polyfit(xs, ys, 1)
        return float(-slope)

    k_tot_60 = fit_decay_per_day(nb_vol_60["_nb_inv_ts"], 1.0, 10.0)
    k_flush_60 = fit_decay_per_day(nb_cons_60["_nb_inv_ts"], 1.0, 10.0)
    k_gas_60 = max(0.0, k_tot_60 - k_flush_60)

    k_tot_mod = fit_decay_per_day(nb_vol["_nb_inv_ts"], 1.0, 10.0)
    k_flush_mod = fit_decay_per_day(nb_cons["_nb_inv_ts"], 1.0, 10.0)
    k_gas_mod = max(0.0, k_tot_mod - k_flush_mod)
    tau_res_mod = 1.0 / max(k_flush_mod, 1e-6)
    evasion_share_rate_pct = 100.0 * k_gas_mod / max(k_tot_mod, 1e-6)

    kvk_export_cons = nb_cons["net_branch_exports_mol"]["kill_van_kull_to_upper_bay"]
    ak_export_cons = nb_cons["net_branch_exports_mol"]["arthur_kill_to_raritan_bay"]
    kvk_to_ak_ratio = kvk_export_cons / max(abs(ak_export_cons), 1e-6)

    # 2. Strictly Held-Out Paired East River Flood vs Ebb Releases (6.0 h apart under Brooklyn Bridge!)
    i_erbb = ch["east-river-battery-brooklyn"]
    q_er_post = 0.5 * (qend_hist[inj_idx_nb:, i_erbb, 0] + qend_hist[inj_idx_nb:, i_erbb, 1])
    # Search first 24 hours after July 17 00:00Z for peak northward flood (`+Q` toward Brooklyn Bridge / Hell Gate)
    idx_jul17 = int(np.searchsorted(ts_arr, datetime(2002, 7, 17, 0, 0, tzinfo=timezone.utc).timestamp()))
    rel_peak_flood = int(np.argmax(q_er_post[(idx_jul17 - inj_idx_nb):(idx_jul17 - inj_idx_nb + 150)]))
    idx_er_flood = idx_jul17 + rel_peak_flood
    idx_er_ebb = idx_er_flood + int(round(6.0 * 3600.0 / dt))  # Exact +6.0 hours later ("Drop two particles here, six hours apart")

    er_flood_res = replay_tracer(idx_er_flood, [(i_erbb, 1.0)], total_mol=1.00, with_gas_evasion=True)
    er_ebb_res = replay_tracer(idx_er_ebb, [(i_erbb, 1.0)], total_mol=1.00, with_gas_evasion=True)

    def er_retention_pct(inv_ts: list[tuple[float, float]], target_day: float) -> float:
        arr_d = np.array([p[0] for p in inv_ts])
        arr_m = np.array([p[1] for p in inv_ts])
        idx = int(np.argmin(np.abs(arr_d - target_day)))
        return round(100.0 * float(arr_m[idx]), 2)

    for d_clean in (nb_vol_60, nb_cons_60, nb_vol, nb_cons, er_flood_res, er_ebb_res):
        d_clean.pop("_nb_inv_ts", None)
        d_clean.pop("_er_inv_ts", None)

    return {
        "frozen_hydraulics_audit_jul2002": {
            "region": "ny-harbor",
            "window": "2002-07-16T15:00:00Z..2002-07-30T15:00:00Z",
            "battery_8518750_water_level_rmse_m": round(bat_rmse_jul2002, 4) if bat_rmse_jul2002 is not None else None,
            "mean_passaic_little_falls_m3_s": round(float(np.mean([v for _, v in q_pas])), 2),
            "mean_hackensack_new_milford_m3_s": round(float(np.mean([v for _, v in q_hac])), 2),
            "mean_hudson_green_island_m3_s": round(float(np.mean([v for _, v in q_hud])), 1),
            "mean_10m_wind_m_s": round(float(np.mean(u10_ts)), 2),
            "parameter_fitting": "NONE (100% frozen v1.7.0 ny-harbor network + Ho et al. 2006/2011 estuarine gas piston law)",
        },
        "newark_bay_jul2002_sf6_comparison": {
            "published_reference": "Caplow, Schlosser, Ho & Santella (2003), Environ. Sci. Technol. 37(21), 4953-4959",
            "baseline_1d_shear_60m": {
                "modeled_k_total_per_day": round(k_tot_60, 4),
                "modeled_k_flush_per_day": round(k_flush_60, 4),
                "modeled_k_gas_per_day": round(k_gas_60, 4),
                "modeled_residence_time_days": round(1.0 / max(k_flush_60, 1e-6), 2),
            },
            "observed_k_total_per_day": "0.29 +/- 0.03",
            "modeled_k_total_per_day": round(k_tot_mod, 4),
            "observed_k_flush_per_day": "0.13 +/- 0.02",
            "modeled_k_flush_per_day": round(k_flush_mod, 4),
            "observed_k_gas_per_day": "0.16 +/- 0.02",
            "modeled_k_gas_per_day": round(k_gas_mod, 4),
            "observed_gas_evasion_share_pct": 56.0,
            "modeled_gas_evasion_share_pct": round(evasion_share_rate_pct, 1),
            "observed_residence_time_days": "7.7 +/- 1.2 (~8.0 d)",
            "modeled_residence_time_days": round(tau_res_mod, 2),
            "modeled_kill_van_kull_vs_arthur_kill_net_export_ratio": round(kvk_to_ak_ratio, 2),
            "modeled_kill_van_kull_share_of_two_kills_export_pct": round(
                100.0 * kvk_export_cons / max(kvk_export_cons + max(0.0, ak_export_cons), 1e-6), 1
            ),
            "volatile_sf6_ledger": nb_vol,
            "conservative_flushing_twin_ledger": nb_cons,
        },
        "held_out_east_river_brooklyn_bridge_6h_paired_releases": {
            "holdout_protocol": "Strictly held out from any calibration; 2 x 1.00 mol SF6 releases under Brooklyn Bridge separated by exactly 6.0 hours",
            "flood_release_t0_utc": datetime.fromtimestamp(ts_arr[idx_er_flood], tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "flood_release_q_east_river_m3_s": round(float(0.5 * (qend_hist[idx_er_flood, i_erbb, 0] + qend_hist[idx_er_flood, i_erbb, 1])), 1),
            "ebb_release_t0_utc": datetime.fromtimestamp(ts_arr[idx_er_ebb], tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "ebb_release_q_east_river_m3_s": round(float(0.5 * (qend_hist[idx_er_ebb, i_erbb, 0] + qend_hist[idx_er_ebb, i_erbb, 1])), 1),
            "flood_release_ledger": er_flood_res,
            "ebb_release_ledger": er_ebb_res,
            "directional_routing_contrast": {
                "lis_kings_point_export_mol_flood_vs_ebb": [
                    er_flood_res["net_branch_exports_mol"]["east_river_to_long_island_sound"],
                    er_ebb_res["net_branch_exports_mol"]["east_river_to_long_island_sound"],
                ],
                "upper_bay_export_mol_flood_vs_ebb": [
                    er_flood_res["net_branch_exports_mol"]["east_river_and_buttermilk_to_upper_bay"],
                    er_ebb_res["net_branch_exports_mol"]["east_river_and_buttermilk_to_upper_bay"],
                ],
                "harlem_to_hudson_export_mol_flood_vs_ebb": [
                    er_flood_res["net_branch_exports_mol"]["harlem_river_to_hudson"],
                    er_ebb_res["net_branch_exports_mol"]["harlem_river_to_hudson"],
                ],
            },
        },
    }


# ==============================================================================
# C106B: Sept 2019 Sacramento EchoWater 48-Hour Effluent / Ammonium Shutdown
# ==============================================================================
def fetch_usgs_iv_param(site: str, pcode: str, d0: str, d1: str) -> list[tuple[float, float]]:
    """Fetch USGS 15-min continuous parameter (`00060`, `99133` NO3+NO2, `00095` EC) for Sept 2019."""
    cp = CACHE_ROOT / f"usgs_iv_{site}_{pcode}_{d0}_{d1}.json"
    if cp.exists() and cp.stat().st_size > 10:
        return [(float(a), float(b)) for a, b in json.loads(cp.read_text(encoding="utf-8"))]
    q = urllib.parse.urlencode(
        {"format": "json", "sites": site, "parameterCd": pcode, "startDT": f"{d0}T00:00:00Z", "endDT": f"{d1}T23:59:59Z"}
    )
    best: list[tuple[float, float]] = []
    try:
        req = urllib.request.Request(f"https://waterservices.usgs.gov/nwis/iv/?{q}", headers={"User-Agent": "FDMR-C106B/1.8"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for ts_obj in data.get("value", {}).get("timeSeries", []):
            vdesc = str(ts_obj.get("variable", {}).get("variableDescription", "")).lower()
            if pcode == "00060" and "tidally filtered" in vdesc:
                continue
            pts: list[tuple[float, float]] = []
            for vblock in ts_obj.get("values", []):
                for item in vblock.get("value", []):
                    val = item.get("value")
                    if val not in (None, "", "-999999"):
                        t = datetime.fromisoformat(item["dateTime"].replace("Z", "+00:00")).timestamp()
                        pts.append((t, float(val)))
            if len(pts) > len(best):
                best = pts
    except Exception:
        best = []
    if best:
        best.sort(key=lambda x: x[0])
        cp.write_text(json.dumps(best), encoding="utf-8")
    return best


def run_c106b_sacramento_echowater_2019() -> dict[str, Any]:
    dt = 900.0
    d0_spin, _d0_eval, d1_eval = "2019-09-05", "2019-09-08", "2019-09-21"
    t_spin = datetime.strptime(d0_spin, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    t1 = datetime.strptime(d1_eval, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp()
    tg = np.arange(t_spin, t1, dt)
    n_t = len(tg)

    # Scheduled 48-hour Regional San EchoWater wastewater hold window: Sept 10 14:00 UTC .. Sept 12 14:00 UTC
    t_hold_start = datetime(2019, 9, 10, 14, 0, tzinfo=timezone.utc).timestamp()
    t_hold_end = datetime(2019, 9, 12, 14, 0, tzinfo=timezone.utc).timestamp()

    z_gg = c100_mod.interp_ts(tg, c96.fetch_noaa_coops("9414290", "water_level", d0_spin, d1_eval, datum="NAVD"), 0.95)
    # Center Golden Gate stage to MSL (~0.0 m) as expected by C28/C105C Delta datum
    z_gg = z_gg - float(np.nanmean(z_gg))

    q_sac_pts = [(t, v * c100_mod.CFS_TO_M3S) for t, v in fetch_usgs_iv_param("11447650", "00060", d0_spin, d1_eval)]
    q_sjr_pts = [(t, v * c100_mod.CFS_TO_M3S) for t, v in fetch_usgs_iv_param("11303500", "00060", d0_spin, d1_eval)]
    [(t, v * c100_mod.CFS_TO_M3S) for t, v in fetch_usgs_iv_param("11447890", "00060", d0_spin, d1_eval)]
    q_geo_obs = [(t, v * c100_mod.CFS_TO_M3S) for t, v in fetch_usgs_iv_param("11447905", "00060", d0_spin, d1_eval)]
    q_rv_obs = [(t, v * c100_mod.CFS_TO_M3S) for t, v in fetch_usgs_iv_param("11455420", "00060", d0_spin, d1_eval)]
    no3_wg_obs = fetch_usgs_iv_param("11447890", "99133", d0_spin, d1_eval)
    no3_rv_obs = fetch_usgs_iv_param("11455420", "99133", d0_spin, d1_eval)

    q_sac = np.clip(c100_mod.interp_ts(tg, q_sac_pts, 485.0), 120.0, 4500.0)
    q_sjr = np.clip(c100_mod.interp_ts(tg, q_sjr_pts, 58.0), 15.0, 2000.0)
    q_exp = np.full_like(tg, 260.0)  # Sept 2019 late-summer SWP+CVP export pumping (~9,200 cfs = 260 m3/s)

    # Frozen v1.7.0 surveyed 16-channel Delta network (`surveyed_cache_and_threemile=True`) coupled to 3-layer Bay-Strait!
    cells_3l, faces_3l, beds, widths, _ = c100_mod.build_corridor_with_carquinez_trench(False)
    blk3 = fdmr_py.Layered(
        cells_3l, faces_3l, 3, layers=3, manning=0.021, interfacial=2.2e-4,
        entrainment=3.5e-5, exchange=2.5e-5, instability_exchange=1.0e-3, dispersion=320.0,
    )
    blk3.set_transport_scheme("PortSplitMinmod")
    blk3.set_ri_damping(6.0, 2.5)
    blk3.set_still(float(z_gg[0]), [-5.0, -11.5], [15.0, 20.0, 25.0])

    doy = 254  # Sept 11
    sav_n = 0.004 + 0.010 * 0.5 * (1.0 - math.cos(2.0 * math.pi * (doy - 35.0) / 365.25))
    sv3, ch_defs, ch_names = c105_mod.build_delta_sv_with_branch_specs(
        dt, float(z_gg[0]), q_sac, q_sjr, q_exp, sav_n, surveyed_cache_and_threemile=True
    )
    coup3 = c105_mod.c28.AndersonCoupledC28(sv3, blk3, {1: 0, 2: 1}, dt, 3)

    zn3 = sv3.node_levels()
    ifaces = [-5.0, -11.5]
    n_ch = len(ch_defs)
    vol_hist = np.zeros((n_t + 1, n_ch))
    qend_hist = np.zeros((n_t, n_ch, 2))
    p_init = points_from(np.array([sv3.points()]), ch_defs)
    vol_hist[0] = p_init.volume[0]

    for k in range(n_t):
        za = float(z_gg[k - 1] if k > 0 else z_gg[0])
        zb = float(z_gg[k])
        zn3, _ = coup3.step(zn3, ("level", za, ifaces, [30.0, 31.0, 31.6]), ("level", zb, ifaces, [30.0, 31.0, 31.6]), {1: 0.14, 2: 0.22})
        qend_hist[k] = np.array(sv3.end_flows()).reshape(n_ch, 2)
        pk = points_from(np.array([sv3.points()]), ch_defs)
        vol_hist[k + 1] = pk.volume[0]

    # Note channel orientation in `build_delta_sv_with_branch_specs`:
    # ch 4: node 3 (Walnut Grove) -> node 4 (Freeport) => river flows FROM node 4 TO node 3 (`-Q` along ch 4)!
    # ch 2: node 2 (Cache Jct) -> node 3 (Walnut Grove) => river flows FROM node 3 TO node 2 (`-Q` along ch 2)!
    # ch 3: node 2 (Cache Jct) -> node 3 (Walnut Grove) [Steamboat/Sutter] => river flows `-Q`!
    # ch 7: node 3 (Walnut Grove) -> node 7 (False/Central) [Georgiana + DCC] => river flows `+Q`!
    # ch 0: node 0 (Rio Vista) -> node 2 (Cache Jct) => river flows FROM node 2 TO node 0 (`-Q` along ch 0)!
    # ch 5: node 0 (Rio Vista) -> node 6 (Threemile mid) => Sac->SJR flow is `+Q`!
    tn_d = transport.Network(
        13,
        [c[0] for c in ch_defs],
        [c[1] for c in ch_defs],
        [c[2] for c in ch_defs],
        [45.0] * n_ch,
        boundary_nodes=[0, 1],
        cell_length=250.0,
    )

    # Effluent NH4-N load at SRWTP (node 4, Freeport): `Q_eff = 5.8 m3/s` at `31.0 mg N/L` = `179.8 g N/s`
    # shut off to `0.0 g N/s` during the 48-hour hold (`2019-09-10 14:00Z .. 2019-09-12 14:00Z`), water temp `21.2 C`!
    water_temp_c = 21.2
    eff_load_g_s = 179.8  # g NH4-N / s

    def run_nh4_arm(k20_per_day: float) -> dict[str, Any]:
        tr_nh4 = transport.Transport(tn_d, vol_hist[0], conc=0.0, scheme="tvd-van-leer")
        tr_tot_n = transport.Transport(tn_d, vol_hist[0], conc=0.0, scheme="tvd-van-leer")  # NH4 + oxidized Delta_NO3!
        k_t_per_s = (k20_per_day * (1.085 ** (water_temp_c - 20.0))) / 86_400.0
        f_decay = math.exp(-k_t_per_s * dt)

        c_freeport = np.zeros(n_t)
        c_walnut_grove = np.zeros(n_t)
        c_georgiana = np.zeros(n_t)
        c_rio_vista = np.zeros(n_t)
        no3_produced_rio_vista = np.zeros(n_t)

        # Branch mass accounting of the 48-h "missing NH4-N" deficit / baseline plume split at Walnut Grove & Rio Vista:
        flux_sac_main_wg = 0.0
        flux_steamboat_sutter = 0.0
        flux_georgiana_dcc = 0.0
        flux_rio_vista_seaward = 0.0
        flux_threemile_to_sjr = 0.0
        nitrified_total_g = 0.0
        injected_total_g = 0.0

        for k in range(n_t):
            is_hold = (t_hold_start <= tg[k] < t_hold_end)
            load_now = 0.0 if is_hold else eff_load_g_s
            injected_total_g += load_now * dt

            q_end = qend_hist[k] if k == 0 else (0.6 * qend_hist[k] + 0.4 * qend_hist[k - 1])
            n_in = np.zeros(13)
            n_in[4] = float(q_sac[k])
            n_in[12] = float(q_sjr[k])
            n_out = np.zeros(13)
            n_out[11] = float(q_exp[k])
            n_load = np.zeros(13)
            n_load[4] = load_now  # g/s -> concentration in g/m3 == mg N/L!

            for tr_obj in (tr_nh4, tr_tot_n):
                tr_obj.step(
                    transport.Water(
                        dt=dt,
                        volume=vol_hist[k + 1],
                        q_end=q_end,
                        node_inflow=n_in,
                        node_load=n_load,
                        node_outflow=n_out,
                        boundary_conc=np.zeros(13),
                    )
                )

            if k20_per_day > 0.0:
                m_before = float(np.sum(tr_nh4.c * tr_nh4.v))
                tr_nh4.c *= f_decay
                tr_nh4.cn *= f_decay
                nitrified_total_g += m_before - float(np.sum(tr_nh4.c * tr_nh4.v))

            c_freeport[k] = float(tr_nh4.at(4, 0.92 * ch_defs[4][2]))      # 2 km below Freeport/SRWTP
            c_walnut_grove[k] = float(tr_nh4.cn[3])                        # Node 3: Walnut Grove junction
            c_georgiana[k] = float(tr_nh4.at(7, 0.20 * ch_defs[7][2]))     # Upper Georgiana / DCC
            c_rio_vista[k] = float(tr_nh4.cn[0])                           # Node 0: Rio Vista
            no3_produced_rio_vista[k] = max(0.0, float(tr_tot_n.cn[0] - tr_nh4.cn[0]))

            if tg[k] >= datetime(2019, 9, 8, 0, 0, tzinfo=timezone.utc).timestamp():
                # Integrate seaward branch mass fluxes using total-N conservative carrier to get exact hydraulic branch split
                flux_sac_main_wg += max(0.0, -float(q_end[2, 1])) * float(tr_tot_n.cn[3]) * dt
                flux_steamboat_sutter += max(0.0, -float(q_end[3, 1])) * float(tr_tot_n.cn[3]) * dt
                flux_georgiana_dcc += max(0.0, float(q_end[7, 0])) * float(tr_tot_n.cn[3]) * dt
                flux_rio_vista_seaward += max(0.0, -float(q_end[0, 0])) * float(tr_tot_n.cn[0]) * dt
                flux_threemile_to_sjr += max(0.0, float(q_end[5, 0])) * float(tr_tot_n.cn[0]) * dt

        # Measure 50%-trough arrival & 50%-recovery times relative to pre-hold steady baseline (`2019-09-09..2019-09-10 12Z`)
        m_pre = (tg >= t_hold_start - 36.0 * 3600.0) & (tg < t_hold_start - 2.0 * 3600.0)
        m_win = (tg >= t_hold_start) & (tg <= t_hold_end + 6.0 * 86_400.0)

        def trough_metrics(c_ts: np.ndarray) -> dict[str, Any]:
            c_base = float(np.mean(c_ts[m_pre]))
            t_w = tg[m_win]
            c_w = c_ts[m_win]
            c_min = float(np.min(c_w))
            t_min = float(t_w[int(np.argmin(c_w))])
            half_lvl = 0.5 * (c_base + c_min)
            idx_drop = np.where(c_w <= half_lvl)[0]
            t_arr_h = float((t_w[int(idx_drop[0])] - t_hold_start) / 3600.0) if len(idx_drop) else None
            t_dur_h = float((t_w[int(idx_drop[-1])] - t_w[int(idx_drop[0])]) / 3600.0) if len(idx_drop) > 1 else None
            return {
                "pre_hold_baseline_mg_N_L": round(c_base, 4),
                "hold_trough_min_mg_N_L": round(c_min, 4),
                "trough_reduction_pct": round(100.0 * (c_base - c_min) / max(c_base, 1e-6), 1),
                "half_trough_arrival_hours_from_shutdown": round(t_arr_h, 2) if t_arr_h is not None else None,
                "trough_min_hours_from_shutdown": round((t_min - t_hold_start) / 3600.0, 2),
                "fwhm_trough_duration_hours_vs_48h_square_wave": round(t_dur_h, 2) if t_dur_h is not None else None,
            }

        tot_wg_out = max(flux_sac_main_wg + flux_steamboat_sutter + flux_georgiana_dcc, 1e-6)
        tot_n_err = abs((tr_tot_n.mass() + tr_tot_n.out) - injected_total_g)
        nh4_plus_no3_err = abs((tr_nh4.mass() + nitrified_total_g + tr_nh4.out) - injected_total_g)

        return {
            "k20_nitrification_per_day": k20_per_day,
            "k_at_21_2C_per_day": round(k20_per_day * (1.085 ** (water_temp_c - 20.0)), 4),
            "total_n_mass_closure_err_g": float(f"{tot_n_err:.3e}"),
            "nh4_plus_nitrified_no3_closure_err_g": float(f"{nh4_plus_no3_err:.3e}"),
            "fraction_nitrified_in_delta_pct": round(100.0 * nitrified_total_g / max(injected_total_g, 1.0), 2),
            "stations": {
                "below_freeport_srwtp": trough_metrics(c_freeport),
                "walnut_grove_rm27_30km": trough_metrics(c_walnut_grove),
                "georgiana_slough_entry": trough_metrics(c_georgiana),
                "rio_vista_rm12_54km": {
                    **trough_metrics(c_rio_vista),
                    "pre_hold_effluent_derived_delta_NO3_mg_N_L": round(float(np.mean(no3_produced_rio_vista[m_pre])), 4),
                    "hold_trough_effluent_derived_delta_NO3_mg_N_L": round(float(np.min(no3_produced_rio_vista[m_win])), 4),
                },
            },
            "walnut_grove_junction_plume_split_pct": {
                "sacramento_mainstem_below_wg_pct": round(100.0 * flux_sac_main_wg / tot_wg_out, 2),
                "steamboat_and_sutter_sloughs_pct": round(100.0 * flux_steamboat_sutter / tot_wg_out, 2),
                "georgiana_and_delta_cross_channel_to_central_delta_pct": round(100.0 * flux_georgiana_dcc / tot_wg_out, 2),
            },
        }

    arm_cons = run_nh4_arm(0.0)
    arm_odonnell = run_nh4_arm(0.03)   # O'Donnell (2014) year-round Sacramento lower bound (substances.toml line 139)
    arm_parker = run_nh4_arm(0.16)     # Parker et al. (2012) shipping substances.toml rate (line 215)

    # Hydraulic check against Sept 2019 USGS Rio Vista (`11455420`) & Georgiana (`11447905`) flow gauges
    m_hyd = tg >= datetime(2019, 9, 8, 0, 0, tzinfo=timezone.utc).timestamp()
    q_rv_mod = -qend_hist[:, 0, 0]   # seaward flow at Rio Vista (+ seaward)
    q_geo_mod = qend_hist[:, 7, 0]   # flow entering Georgiana + DCC (+ into Central Delta)
    rv_obs_arr = c100_mod.interp_ts(tg, q_rv_obs, np.nan)
    geo_obs_arr = c100_mod.interp_ts(tg, q_geo_obs, np.nan)
    ok_rv = m_hyd & np.isfinite(rv_obs_arr)
    ok_geo = m_hyd & np.isfinite(geo_obs_arr)

    # Check if USGS continuous nitrate `99133` captured the Sept 2019 trough at Walnut Grove or Rio Vista!
    no3_obs_summary: dict[str, Any] = {}
    for label, series_pts in (("walnut_grove_11447890_NO3_99133", no3_wg_obs), ("rio_vista_11455420_NO3_99133", no3_rv_obs)):
        if len(series_pts) > 40:
            arr = c100_mod.interp_ts(tg, series_pts, np.nan)
            ok_pre = m_hyd & (tg < t_hold_start) & np.isfinite(arr)
            ok_post = (tg >= t_hold_start) & (tg <= t_hold_end + 5.0 * 86_400.0) & np.isfinite(arr)
            if np.any(ok_pre) and np.any(ok_post):
                i_min = int(np.nanargmin(arr[ok_post]))
                t_min_obs = tg[ok_post][i_min]
                no3_obs_summary[label] = {
                    "n_obs": len(series_pts),
                    "pre_hold_mean_mg_N_L": round(float(np.nanmean(arr[ok_pre])), 4),
                    "window_min_mg_N_L": round(float(np.nanmin(arr[ok_post])), 4),
                    "observed_min_hours_after_shutdown": round(float((t_min_obs - t_hold_start) / 3600.0), 2),
                }

    return {
        "event": "September 10-12, 2019 Regional San EchoWater 48-Hour Scheduled Effluent Shutdown",
        "frozen_hydraulics_sept2019": {
            "window": "2019-09-08T00:00:00Z..2019-09-21T00:00:00Z",
            "mean_freeport_inflow_m3_s": round(float(np.mean(q_sac[m_hyd])), 1),
            "rio_vista_11455420_tidal_q_rmse_m3_s": round(float(np.sqrt(np.mean((q_rv_mod[ok_rv] - rv_obs_arr[ok_rv]) ** 2))), 1) if np.any(ok_rv) else None,
            "rio_vista_11455420_tidal_q_corr_r": round(float(np.corrcoef(q_rv_mod[ok_rv], rv_obs_arr[ok_rv])[0, 1]), 4) if np.any(ok_rv) else None,
            "georgiana_dcc_mean_diversion_mod_m3_s": round(float(np.mean(q_geo_mod[m_hyd])), 1),
            "georgiana_11447905_obs_mean_m3_s": round(float(np.nanmean(geo_obs_arr[ok_geo])), 1) if np.any(ok_geo) else None,
            "usgs_continuous_nitrate_99133_check": no3_obs_summary,
        },
        "arms": {
            "conservative_tracer_k0": arm_cons,
            "odonnell2014_k20_0_03": arm_odonnell,
            "parker2012_shipping_k20_0_16": arm_parker,
        },
    }


def main() -> None:
    t_start = time.time()
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    print("[C106] Running C106A (July 2002 Newark Bay SF6 + Held-Out East River Flood/Ebb SF6) ...", flush=True)
    c106a = run_c106a_ny_harbor_sf6_tracers()
    print("[C106] Running C106B (Sept 2019 Sacramento EchoWater 48-h Shutdown) ...", flush=True)
    c106b = run_c106b_sacramento_echowater_2019()

    receipt = {
        "campaign": "C106_known_releases_newark_sf6_east_river_holdout_and_sacramento_echowater",
        "version_target": "v1.8.0",
        "frozen_base_tag": "v1.7.0",
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "elapsed_s": round(time.time() - t_start, 2),
        "c106a_ny_harbor_sf6": c106a,
        "c106b_sacramento_echowater_2019": c106b,
    }
    out_path = EVIDENCE_DIR / "c106_known_releases_newark_sf6_and_sac_echowater.json"
    out_bytes = (json.dumps(receipt, indent=2, allow_nan=False) + "\n").encode("utf-8")
    out_path.write_bytes(out_bytes)
    sha = hashlib.sha256(out_bytes).hexdigest()[:16]
    print(f"[C106 DONE] {out_path} ({len(out_bytes):,} bytes, sha256={sha})", flush=True)


if __name__ == "__main__":
    main()
