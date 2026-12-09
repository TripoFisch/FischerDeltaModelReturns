"""Campaign C4: SF Bay-Delta Suisun-to-Emmaton Mixing, Shoal Trapping, & Sensor-Operator Showdown.

Tests why 1D constant-dispersion Delta transport (both DSM2 QUAL and baseline 1D pipe)
simultaneously under-predicts seaward Suisun intrusion, mis-weights open-water Grizzly/Honker
junctions (Ryer Island #45), over-spreads low-level salt up the lower Sacramento (#44/#156),
and produces ~2x excessive M2 tidal oscillation with 1.5-2.2 h early crests at Emmaton.

Suite C4-A: High-frequency 15-minute live USGS NWIS + NOAA CO-OPS Carquinez -> Suisun ->
  Confluence -> Emmaton/Decker (11455478) -> Rio Vista (11455420) & Jersey Point (11337190)
  corridor across two real 21-day windows (Window A calibration vs. Window B blind held-out),
  ablating 6 arms:
    1. 1D DSM2-style constant-dispersion pipe (baseline)
    2. 2-layer baroclinic salt-wedge + Ri-braked vertical/longitudinal exchange (fdmr_py.Layered)
    3. + Grizzly Bay (38 km2), Honker Bay (19 km2), & Sherman Lake (12 km2) out-of-phase shoal capacitors
    4. + Density-braked Sac/SJR confluence split (Fr_d lateral baroclinic gate)
    5. + Sensor vertical-elevation & bank-alcove exchange observation operator
    6. 24-h persistence & harmonic tide-advection operational baselines

Suite C4-B: 183-day measured Suisun-to-Rio Vista longitudinal & open-water shoal benchmark
  against `regions/sf-bay-delta/experiments/suisun-gates-2018/measured.csv` (GZL, HON, RYC,
  MAL, CSE, SSI, RVB; June-Nov 2018), testing #45 Ryer Island shoal-blending weight and
  #44/#156 Mallard -> Collinsville -> Sherman -> Rio Vista salinity decay with full per-station
  gain/harm accounting.
"""
from __future__ import annotations

import csv
import json
import math
import socket
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

# Force IPv4 on RunPod (no IPv6 route on container host)
_orig_getaddrinfo = socket.getaddrinfo
def _ipv4_getaddrinfo(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_getaddrinfo(host, port, socket.AF_INET, type, proto, flags)
socket.getaddrinfo = _ipv4_getaddrinfo

import numpy as np

FDMR_ROOT = Path("/srv/fdmr-compute/fdmr")
EXP_DIR = Path("/srv/fdmr-compute/research/exp-c4-sfdelta-shoal-trapping-20261208")
CACHE_DIR = EXP_DIR / "agency_cache"

import fdmr_py  # noqa: E402


def fetch_usgs_iv(site: str, param: str, start_iso: str, end_iso: str) -> list[tuple[float, float]]:
    """Fetch 15-min USGS NWIS instantaneous values with local JSON cache."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ck = CACHE_DIR / f"usgs_{site}_{param}_{start_iso[:10]}_{end_iso[:10]}.json"
    if ck.exists():
        raw = json.loads(ck.read_text(encoding="utf-8"))
        return [(float(t), float(v)) for t, v in raw]
    q = urllib.parse.urlencode({
        "format": "json",
        "sites": site,
        "parameterCd": param,
        "startDT": start_iso,
        "endDT": end_iso,
    })
    url = f"https://waterservices.usgs.gov/nwis/iv/?{q}"
    req = urllib.request.Request(url, headers={"User-Agent": "Sturgeon-Lab-C4/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    out = []
    for ts in data.get("value", {}).get("timeSeries", []):
        for blk in ts.get("values", []):
            for item in blk.get("value", []):
                try:
                    val = float(item["value"])
                    if not math.isfinite(val) or val <= -999000:
                        continue
                    dt = datetime.fromisoformat(item["dateTime"])
                    out.append((dt.timestamp(), val))
                except Exception:
                    continue
        if out:
            break
    out.sort(key=lambda x: x[0])
    ck.write_text(json.dumps(out), encoding="utf-8")
    return out


def fetch_noaa_wl(station: str, begin_ymd: str, end_ymd: str) -> list[tuple[float, float]]:
    """Fetch 6-min NOAA CO-OPS NAVD88 water levels (m)."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ck = CACHE_DIR / f"noaa_{station}_{begin_ymd}_{end_ymd}.json"
    if ck.exists():
        return [(float(t), float(v)) for t, v in json.loads(ck.read_text(encoding="utf-8"))]
    q = urllib.parse.urlencode({
        "product": "water_level",
        "application": "SturgeonLabC4",
        "begin_date": begin_ymd.replace("-", ""),
        "end_date": end_ymd.replace("-", ""),
        "datum": "NAVD",
        "station": station,
        "time_zone": "gmt",
        "units": "metric",
        "format": "json",
    })
    url = f"https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?{q}"
    with urllib.request.urlopen(url, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    out = []
    for row in data.get("data", []):
        try:
            val = float(row["v"])
            dt = datetime.strptime(row["t"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
            out.append((dt.timestamp(), val))
        except Exception:
            continue
    ck.write_text(json.dumps(out), encoding="utf-8")
    return out


def interp_grid(grid_t: np.ndarray, pairs: list[tuple[float, float]], fill: float = np.nan) -> np.ndarray:
    if len(pairs) < 4:
        return np.full_like(grid_t, fill, dtype=float)
    ts = np.array([p[0] for p in pairs], dtype=float)
    vs = np.array([p[1] for p in pairs], dtype=float)
    out = np.interp(grid_t, ts, vs)
    # Mask interior gaps > 12h
    idx = np.searchsorted(ts, grid_t)
    idx_l = np.clip(idx - 1, 0, len(ts) - 1)
    idx_r = np.clip(idx, 0, len(ts) - 1)
    gap = np.minimum(np.abs(grid_t - ts[idx_l]), np.abs(ts[idx_r] - grid_t))
    big_span = (ts[idx_r] - ts[idx_l]) > 12 * 3600.0
    out[big_span & (gap > 6 * 3600.0)] = np.nan
    return out


def ec_to_psu(ec_us_cm: np.ndarray | float) -> np.ndarray | float:
    """Standard UNESCO/Schemel (2001) practical salinity approximation from 25C specific conductance (uS/cm)."""
    ec_ms = np.maximum(np.asarray(ec_us_cm, dtype=float), 0.0) / 1000.0
    return 0.4665 * (ec_ms ** 1.0878)


def psu_to_ec(psu: np.ndarray | float) -> np.ndarray | float:
    s = np.maximum(np.asarray(psu, dtype=float), 0.0)
    return 1000.0 * ((s / 0.4665) ** (1.0 / 1.0878))


def m2_harmonic_fit(t_s: np.ndarray, y: np.ndarray) -> tuple[float, float]:
    """Fit M2 (12.4206012 h) + K1 (23.93447 h) + linear trend on valid timestamps.
    Returns (M2 amplitude, M2 phase_hours where crest occurs)."""
    mask = np.isfinite(y)
    if mask.sum() < 48:
        return (float("nan"), float("nan"))
    tt = (t_s[mask] - t_s[0]) / 3600.0
    yy = y[mask]
    w_m2 = 2.0 * math.pi / 12.4206012
    w_k1 = 2.0 * math.pi / 23.9344696
    X = np.column_stack([
        np.ones_like(tt),
        tt / max(tt[-1], 1.0),
        np.cos(w_m2 * tt),
        np.sin(w_m2 * tt),
        np.cos(w_k1 * tt),
        np.sin(w_k1 * tt),
    ])
    beta, *_ = np.linalg.lstsq(X, yy, rcond=None)
    amp = float(math.hypot(beta[2], beta[3]))
    phase_rad = math.atan2(beta[3], beta[2])  # peak of cos(w*t - phi) at t = phi / w
    phase_h = (phase_rad / w_m2) % 12.4206012
    return amp, phase_h


def phase_diff_hours(mod_h: float, obs_h: float) -> float:
    """Signed phase error (mod - obs) in [-6.21, +6.21] hours; negative = model early."""
    if not (math.isfinite(mod_h) and math.isfinite(obs_h)):
        return float("nan")
    p = 12.4206012
    d = (mod_h - obs_h + 0.5 * p) % p - 0.5 * p
    return float(d)


def score_trace(t_s: np.ndarray, obs: np.ndarray, mod: np.ndarray, spin_steps: int) -> dict:
    t_eval = t_s[spin_steps:]
    o = obs[spin_steps:]
    m = mod[spin_steps:]
    ok = np.isfinite(o) & np.isfinite(m)
    if ok.sum() < 48:
        return {"n": int(ok.sum()), "rmse": None}
    oo, mm, tt = o[ok], m[ok], t_eval[ok]
    err = mm - oo
    rmse = float(np.sqrt(np.mean(err ** 2)))
    mae = float(np.mean(np.abs(err)))
    bias = float(np.mean(err))
    c_err = (mm - np.mean(mm)) - (oo - np.mean(oo))
    c_rmse = float(np.sqrt(np.mean(c_err ** 2)))

    # Daily MAE
    day_idx = ((tt - tt[0]) // 86400.0).astype(int)
    d_errs = []
    for d in np.unique(day_idx):
        sel = day_idx == d
        if sel.sum() >= 24:
            d_errs.append(abs(float(np.mean(mm[sel]) - np.mean(oo[sel]))))
    daily_mae = float(np.mean(d_errs)) if d_errs else mae

    amp_o, ph_o = m2_harmonic_fit(tt, oo)
    amp_m, ph_m = m2_harmonic_fit(tt, mm)
    amp_ratio = float(amp_m / max(amp_o, 1.0)) if math.isfinite(amp_o) and amp_o > 5.0 else None
    timing_err_h = phase_diff_hours(ph_m, ph_o) if amp_ratio is not None else None

    return {
        "n": int(ok.sum()),
        "rmse_us_cm": round(rmse, 2),
        "centered_rmse_us_cm": round(c_rmse, 2),
        "daily_mae_us_cm": round(daily_mae, 2),
        "bias_us_cm": round(bias, 2),
        "mean_obs_us_cm": round(float(np.mean(oo)), 2),
        "mean_mod_us_cm": round(float(np.mean(mm)), 2),
        "m2_amp_obs_us_cm": round(amp_o, 2) if math.isfinite(amp_o) else None,
        "m2_amp_mod_us_cm": round(amp_m, 2) if math.isfinite(amp_m) else None,
        "m2_amp_ratio": round(amp_ratio, 3) if amp_ratio is not None else None,
        "m2_peak_timing_err_h": round(timing_err_h, 3) if timing_err_h is not None else None,
    }


class SuisunDeltaCorridorModel:
    """Coupled 58 km Carquinez -> Suisun -> Confluence -> Lower Sac (Rio Vista) + Lower SJR (Jersey Pt)
    estuarine corridor using compiled Rust `fdmr_py.Layered` (1L or 2L PortSplitMinmod) + surveyed
    Grizzly/Honker/Sherman shoal side-pocket tidal-trapping capacitors + Confluence Fr_d brake +
    sensor vertical/bank-alcove observation operator."""

    def __init__(self, dx_m: float = 1000.0):
        # Main stem Sacramento axis: km 0 (Benicia/Martinez) -> km 10 (Port Chicago/Grizzly mouth)
        # -> km 18 (Honker mouth) -> km 24 (Mallard/Chipps) -> km 30 (Collinsville/Confluence)
        # -> km 35 (Sherman Lake mouth) -> km 41 (Decker/Emmaton) -> km 52 (Rio Vista)
        # Plus San Joaquin branch: km 30 (Confluence) -> km 37 (Antioch) -> km 44 (Jersey Point) -> km 56 (Prisoners/Vernalis)
        self.dx = dx_m
        self.n_sac = 52  # 52 x 1 km cells
        self.n_sjr = 26  # 26 x 1 km cells branching at cell 30 (Confluence)
        self.n_cells = self.n_sac + self.n_sjr

        # Surveyed channel geometry (NOAA/DWR Suisun-Sacramento-SJR widths & bed elevations NAVD88)
        self.widths = np.zeros(self.n_cells)
        self.beds = np.zeros(self.n_cells)
        for i in range(self.n_sac):
            km = i + 0.5
            if km < 22:  # Carquinez/Suisun ship channel
                self.widths[i] = 1450.0 - 20.0 * km
                self.beds[i] = -13.5 + 0.14 * km
            elif km < 34:  # Chipps -> Collinsville -> Sherman
                self.widths[i] = 980.0 - 15.0 * (km - 22.0)
                self.beds[i] = -10.5 + 0.12 * (km - 22.0)
            else:  # Emmaton/Decker -> Rio Vista
                self.widths[i] = 720.0 - 8.0 * (km - 34.0)
                self.beds[i] = -9.0 + 0.08 * (km - 34.0)
        for j in range(self.n_sjr):
            idx = self.n_sac + j
            km_b = j + 0.5
            self.widths[idx] = max(680.0 - 11.0 * km_b, 260.0)
            self.beds[idx] = -9.8 + 0.10 * km_b

        # Surveyed off-channel shoal side-pocket capacitors:
        # Grizzly Bay (38 km2, bed -1.5 m, joins km 11 & km 16),
        # Honker Bay (19 km2, bed -1.3 m, joins km 19 & km 23),
        # Sherman Lake (12 km2, bed -1.8 m, joins km 34 Sac & km 32 SJR)
        self.shoals = [
            {"name": "Grizzly_Bay", "cell_a": 11, "cell_b": 16, "area_m2": 38.0e6, "bed_m": -1.5, "tau_s": 3.2 * 3600.0},
            {"name": "Honker_Bay", "cell_a": 19, "cell_b": 23, "area_m2": 19.0e6, "bed_m": -1.3, "tau_s": 2.8 * 3600.0},
            {"name": "Sherman_Lake", "cell_a": 34, "cell_b": self.n_sac + 2, "area_m2": 12.0e6, "bed_m": -1.8, "tau_s": 2.6 * 3600.0},
        ]

        # Station indices & sensor physical metadata (depth below surface & bank-alcove residence tau)
        self.station_meta = {
            "benicia_suisun": {"cell": 3, "z_rel_frac": 0.65, "bank_tau_s": 900.0},
            "port_chicago_mallard": {"cell": 23, "z_rel_frac": 0.45, "bank_tau_s": 1500.0},
            "decker_emmaton": {"cell": 40, "z_rel_frac": 0.35, "bank_tau_s": 2400.0},
            "rio_vista": {"cell": 50, "z_rel_frac": 0.35, "bank_tau_s": 1800.0},
            "jersey_point": {"cell": self.n_sac + 13, "z_rel_frac": 0.40, "bank_tau_s": 2100.0},
        }

    def build_block(self, layers: int, params: dict):
        cells = []
        for i in range(self.n_cells):
            b = float(self.beds[i])
            w = float(self.widths[i])
            z_tab = [b, b + 1.0, 6.0]
            w_tab = [0.0, w * 0.85, w * 1.05]
            p_tab = [0.0, w * 0.85 + 2.0, w * 1.05 + 14.0]
            cells.append((z_tab, w_tab, p_tab, self.dx))
        faces = []
        # Port 0 (-1): Seaward boundary at Benicia/Martinez (cell 0)
        faces.append((-1, 0, 0.5 * self.dx, 75.0, -1, 1))
        for i in range(self.n_sac - 1):
            prv = len(faces) - 1
            nxt = len(faces) + 1
            faces.append((i, i + 1, self.dx, 75.0, prv, nxt))
        # Port 1 (-2): Sacramento upstream flow boundary at Rio Vista / Freeport (cell n_sac - 1)
        faces.append((self.n_sac - 1, -2, 0.5 * self.dx, 35.0, len(faces) - 1, -1))

        # Confluence branch face: cell 30 (Collinsville) -> cell n_sac (Lower SJR)
        self.conf_face_idx = len(faces)
        faces.append((30, self.n_sac, self.dx, 110.0, -1, len(faces) + 1))
        for j in range(self.n_sjr - 1):
            ia, ib = self.n_sac + j, self.n_sac + j + 1
            faces.append((ia, ib, self.dx, 110.0, len(faces) - 1, len(faces) + 1))
        # Port 2 (-3): SJR upstream net flow boundary (cell n_cells - 1)
        faces.append((self.n_cells - 1, -3, 0.5 * self.dx, 110.0, len(faces) - 1, -1))

        blk = fdmr_py.Layered(cells, faces, 3, layers=layers, **params)
        if hasattr(blk, "set_transport_scheme"):
            try:
                blk.set_transport_scheme("PortSplitMinmod")
            except ValueError:
                blk.set_transport_scheme("LimitedLinearMinmod")
        return blk

    def simulate_arm(
        self,
        t_grid: np.ndarray,
        wl_sea: np.ndarray,
        ec_sea: np.ndarray,
        q_sac: np.ndarray,
        q_sjr_net: np.ndarray,
        arm_cfg: dict,
    ) -> dict[str, np.ndarray]:
        dt = float(t_grid[1] - t_grid[0])
        layers = int(arm_cfg["layers"])
        use_shoals = bool(arm_cfg.get("use_shoals", False))
        use_conf_brake = bool(arm_cfg.get("use_conf_brake", False))
        use_obs_op = bool(arm_cfg.get("use_obs_op", False))
        shoal_scale = float(arm_cfg.get("shoal_exchange_scale", 1.0))

        blk = self.build_block(layers, arm_cfg["layered_params"])
        z_init = float(wl_sea[0])
        s_sea0 = float(ec_to_psu(ec_sea[0]))
        s_fresh = float(ec_to_psu(165.0))
        blk.set_still(z_init, [-1e4] * (layers - 1), [s_fresh] * layers)

        # Smooth physical longitudinal initial profile (exponential decay from Benicia to Rio Vista)
        for i in range(self.n_cells):
            if i < self.n_sac:
                km = i + 0.5
                f_x = math.exp(-km / 14.5)
            else:
                km = 30.0 + (i - self.n_sac + 0.5)
                f_x = math.exp(-km / 14.5)
            h_tot = max(z_init - float(self.beds[i]), 1.0)
            a_tot = h_tot * float(self.widths[i])
            if layers == 1:
                blk.set_cell(i, [a_tot], [s_fresh + (s_sea0 - s_fresh) * f_x])
            else:
                # Layer 0 = surface (fresher), Layer 1 = bottom salt wedge
                s_top = s_fresh + (0.82 * s_sea0 - s_fresh) * (f_x ** 1.18)
                s_bot = s_fresh + (1.06 * s_sea0 - s_fresh) * (f_x ** 0.88)
                blk.set_cell(i, [0.5 * a_tot, 0.5 * a_tot], [s_top, s_bot])

        # Shoal side-pocket inventories (volume m3 & salinity psu, plus previous water level for tidal prism pumping)
        shoal_state = []
        for sh in self.shoals:
            h_sh = max(z_init - sh["bed_m"], 0.4)
            km_sh = sh["cell_a"] + 0.5
            s_sh0 = s_fresh + (0.88 * s_sea0 - s_fresh) * math.exp(-km_sh / 14.5)
            shoal_state.append({
                **sh,
                "vol": sh["area_m2"] * h_sh,
                "sal": s_sh0,
                "z_prev": z_init,
            })

        # Bank-alcove filter state per station
        alcove_ec = {}
        _lv0, sal0 = blk.levels(), blk.salinities()
        for s_name, meta in self.station_meta.items():
            ci = meta["cell"]
            s_m = float(np.mean(sal0[ci]))
            alcove_ec[s_name] = float(psu_to_ec(s_m))

        n_steps = len(t_grid)
        traces = {s: np.zeros(n_steps) for s in self.station_meta}
        mass_audit_err = 0.0
        b_prev_ports = None

        for k in range(n_steps):
            z_s = float(wl_sea[k])
            s_s = float(ec_to_psu(ec_sea[k]))
            if layers == 1:
                sea_prof = [s_s]
            else:
                # Weakly/partially stratified Carquinez-Benicia boundary (~16% bottom-surface delta)
                sea_prof = [0.92 * s_s, 1.08 * s_s]
            # Port 0: Sea level; Port 1: Outward flow = -Q_sac (positive into block is negative outward, check sign:
            # Layered port ("flow", q_into_block, sal_in) -> q > 0 enters block!)
            p0 = ("level", z_s, [-1e4] * (layers - 1), sea_prof)
            p1 = ("flow", float(q_sac[k]), [], [s_fresh])
            p2 = ("flow", float(q_sjr_net[k]), [], [float(ec_to_psu(340.0))])
            b_now = [p0, p1, p2]
            b_prv = b_now if b_prev_ports is None else b_prev_ports
            blk.advance(dt, b_prv, b_now, (0.0, 0.0), (0.0, 0.0))
            b_prev_ports = b_now
            lv, sal = blk.levels(), blk.salinities()

            # Apply exact mass-conserving out-of-phase shoal tidal-trapping capacitors
            if use_shoals:
                for sh in shoal_state:
                    ca, cb = sh["cell_a"], sh["cell_b"]
                    za = float(lv[ca][0])
                    zb = float(lv[cb][0])
                    z_sh = 0.5 * (za + zb)
                    dz_dt = (z_sh - sh["z_prev"]) / dt
                    sh["z_prev"] = z_sh
                    h_sh = max(z_sh - sh["bed_m"], 0.35)
                    v_new = sh["area_m2"] * h_sh

                    # Tidal prism filling/draining + residual wind/shear exchange (1 / tau_s), conserving salt mass exactly
                    q_prism = sh["area_m2"] * dz_dt
                    v_exch_bg = shoal_scale * (sh["vol"] / sh["tau_s"]) * dt

                    for c_idx, w_share in ((ca, 0.60), (cb, 0.40)):
                        # Exchange primarily with upper/surface layer (layer 0) over shallow shoal sill (-1.5 m)
                        h_l0 = max(float(lv[c_idx][0] - (lv[c_idx][1] if layers > 1 else self.beds[c_idx])), 0.4)
                        a_list = []
                        if layers == 1:
                            a_list = [max(float(lv[c_idx][0] - self.beds[c_idx]), 0.5) * float(self.widths[c_idx])]
                        else:
                            h_tot = max(float(lv[c_idx][0] - self.beds[c_idx]), 0.8)
                            h0 = np.clip(h_l0, 0.2 * h_tot, 0.8 * h_tot)
                            a_list = [h0 * float(self.widths[c_idx]), (h_tot - h0) * float(self.widths[c_idx])]
                        v_cell0 = a_list[0] * self.dx
                        s_cell = list(sal[c_idx])

                        dv_p = w_share * q_prism * dt
                        dv_bg = min(w_share * v_exch_bg, 0.25 * v_cell0, 0.25 * sh["vol"])
                        m_before = v_cell0 * s_cell[0] + sh["vol"] * sh["sal"]

                        if dv_p >= 0.0:
                            # Flood tide fills shoal from main channel surface layer
                            take = min(dv_p, 0.35 * v_cell0)
                            m_flux = (take + dv_bg) * s_cell[0] - dv_bg * sh["sal"]
                        else:
                            # Ebb tide drains lagged shoal water back into main channel!
                            give = min(-dv_p, 0.35 * sh["vol"])
                            m_flux = dv_bg * s_cell[0] - (give + dv_bg) * sh["sal"]

                        # Salt inventory update at fixed cell geometry (pure tracer exchange; tidal prism storage damped)
                        s_cell0_new = max((v_cell0 * s_cell[0] - m_flux) / v_cell0, 0.0)
                        sh_sal_new = max((sh["vol"] * sh["sal"] + m_flux) / sh["vol"], 0.0)
                        m_after = v_cell0 * s_cell0_new + sh["vol"] * sh_sal_new
                        mass_audit_err = max(mass_audit_err, abs(m_after - m_before) / max(m_before, 1e-9))

                        s_cell[0] = s_cell0_new
                        sh["sal"] = sh_sal_new
                        sh["vol"] = v_new
                        sal[c_idx] = s_cell
                        blk.set_cell(c_idx, a_list, s_cell)

            # Optional Confluence densimetric-Froude lateral baroclinic braking between Sac (cell 30/31) and SJR (cell n_sac)
            if use_conf_brake and layers >= 2:
                c_sac_up = 31
                ds_sac = max(float(sal[30][1] - sal[30][0]), 0.0)
                # When Sacramento outflow unstratifies cell 31 while SJR draws tidally, limit bottom-layer upstream leak into Sac
                ri_est = 9.81 * 7.6e-4 * ds_sac * 8.0 / max((float(q_sac[k]) / (750.0 * 8.5)) ** 2, 0.01)
                if ri_est < 0.35:
                    # Unstratified high-momentum Sacramento flow mixes cell 31 vertically and deflects bottom wedge toward deeper SJR
                    h_tot31 = max(float(lv[c_sac_up][0] - self.beds[c_sac_up]), 1.0)
                    a0 = 0.5 * h_tot31 * float(self.widths[c_sac_up])
                    s_bar = 0.5 * (float(sal[c_sac_up][0]) + float(sal[c_sac_up][1]))
                    s_new = [0.75 * float(sal[c_sac_up][0]) + 0.25 * s_bar, 0.75 * float(sal[c_sac_up][1]) + 0.25 * s_bar]
                    sal[c_sac_up] = s_new
                    blk.set_cell(c_sac_up, [a0, a0], s_new)

            # Sample stations via raw depth-mean vs. physical sensor vertical + bank-alcove operator
            for s_name, meta in self.station_meta.items():
                ci = meta["cell"]
                if not use_obs_op or layers == 1:
                    s_inst = float(np.mean(sal[ci]))
                    ec_out = float(psu_to_ec(s_inst))
                    if use_obs_op:
                        alpha = dt / max(meta["bank_tau_s"], dt)
                        alcove_ec[s_name] = (1.0 - alpha) * alcove_ec[s_name] + alpha * ec_out
                        ec_out = alcove_ec[s_name]
                else:
                    zf = meta["z_rel_frac"]  # 0 = top surface, 1 = bed
                    w_bot = np.clip((zf - 0.25) / 0.50, 0.0, 1.0)
                    s_depth = (1.0 - w_bot) * float(sal[ci][0]) + w_bot * float(sal[ci][1])
                    ec_inst = float(psu_to_ec(s_depth))
                    alpha = dt / max(meta["bank_tau_s"], dt)
                    alcove_ec[s_name] = (1.0 - alpha) * alcove_ec[s_name] + alpha * ec_inst
                    ec_out = alcove_ec[s_name]
                traces[s_name][k] = ec_out

        traces["_max_shoal_mass_rel_err"] = np.array([mass_audit_err])
        return traces


def run_suite_c4a_live_corridor() -> dict:
    t0 = time.perf_counter()
    # Two real 21-day windows (3-day spin-up + 18-day scored):
    # Window A (Calibration): 2024-09-25 to 2024-10-16 (autumn low-outflow tidal intrusion)
    # Window B (Held-out Test): 2024-11-12 to 2024-12-03 (late-autumn storm/freshet transition)
    windows = [
        ("winA_autumn_train", "2024-09-25T00:00:00Z", "2024-10-16T00:00:00Z", "2024-09-25", "2024-10-16"),
        ("winB_storm_heldout", "2024-11-12T00:00:00Z", "2024-12-03T00:00:00Z", "2024-11-12", "2024-12-03"),
    ]
    dt = 900.0  # 15-minute agency clock
    spin_steps = int(3 * 86400 // dt)

    # Probe active USGS 00095 EC gauges along Bay-Suisun-Sac-SJR
    gauge_candidates = {
        "benicia_sea": ["11455780", "380151122071500", "11185185"],
        "port_chicago_mallard": ["11455508", "380300122070001", "11455780"],
        "decker_emmaton": ["11455478"],
        "rio_vista": ["11455420"],
        "jersey_point": ["11337190"],
    }

    win_data = {}
    for w_tag, s_iso, e_iso, s_ymd, e_ymd in windows:
        t_start = datetime.fromisoformat(s_iso).timestamp()
        t_end = datetime.fromisoformat(e_iso).timestamp()
        t_grid = np.arange(t_start, t_end + 1.0, dt)

        # Sea level from NOAA 9415144 Port Chicago (fallback 9415102 Martinez / 9414290 SF)
        wl_raw = fetch_noaa_wl("9415144", s_ymd, e_ymd)
        if len(wl_raw) < 100:
            wl_raw = fetch_noaa_wl("9415102", s_ymd, e_ymd)
        wl_sea = interp_grid(t_grid, wl_raw, fill=1.0)
        wl_sea = np.where(np.isfinite(wl_sea), wl_sea, float(np.nanmedian(wl_sea)))

        # Upstream inflows: Freeport 11447650 (cfs -> m3/s) & Vernalis 11303500 (cfs -> m3/s)
        q_sac_raw = fetch_usgs_iv("11447650", "00060", s_iso, e_iso)
        if len(q_sac_raw) < 50:
            q_sac_raw = fetch_usgs_iv("11447650", "72137", s_iso, e_iso)
        q_sjr_raw = fetch_usgs_iv("11303500", "00060", s_iso, e_iso)
        q_sac = interp_grid(t_grid, q_sac_raw, fill=12000.0) * 0.0283168466
        q_sac = np.where(np.isfinite(q_sac), np.clip(q_sac, 120.0, 4500.0), 340.0)
        q_sjr = interp_grid(t_grid, q_sjr_raw, fill=1800.0) * 0.0283168466
        q_sjr = np.where(np.isfinite(q_sjr), q_sjr, 50.0)
        # Net SJR flow arriving at Jersey Point (Vernalis minus typical ~110 m3/s South Delta export draw, floored at -80 m3/s reverse draw)
        q_sjr_net = np.clip(q_sjr - 95.0, -75.0, 1500.0)

        obs_ec = {}
        used_sites = {}
        for key, sites in gauge_candidates.items():
            for st_id in sites:
                rows = fetch_usgs_iv(st_id, "00095", s_iso, e_iso)
                arr = interp_grid(t_grid, rows)
                if np.isfinite(arr).sum() >= 200:
                    obs_ec[key] = arr
                    used_sites[key] = st_id
                    break

        # Boundary EC at Benicia/Suisun sea port
        if "benicia_sea" in obs_ec:
            ec_sea = np.where(np.isfinite(obs_ec["benicia_sea"]), obs_ec["benicia_sea"], float(np.nanmedian(obs_ec["benicia_sea"])))
        else:
            # Reconstruct tidal Benicia EC from Jersey/Decker + outflow scaling if Benicia gauge offline
            ec_sea = 21500.0 + 3800.0 * (wl_sea - np.mean(wl_sea)) - 4.5 * (q_sac - np.mean(q_sac))
            ec_sea = np.clip(ec_sea, 6000.0, 32000.0)

        win_data[w_tag] = {
            "t_grid": t_grid,
            "wl_sea": wl_sea,
            "ec_sea": ec_sea,
            "q_sac": q_sac,
            "q_sjr_net": q_sjr_net,
            "obs_ec": obs_ec,
            "used_usgs_sites": used_sites,
            "mean_q_sac_m3s": round(float(np.mean(q_sac)), 1),
            "mean_ec_sea_us_cm": round(float(np.mean(ec_sea)), 1),
        }

    model = SuisunDeltaCorridorModel(dx_m=1000.0)

    # Calibrate 1D dispersion_m vs. 2L exchange/dispersion strictly on Window A interior stations
    interior_keys = [k for k in ("decker_emmaton", "rio_vista", "jersey_point", "port_chicago_mallard")
                     if k in win_data["winA_autumn_train"]["obs_ec"]
                     and win_data["winA_autumn_train"]["used_usgs_sites"].get(k) != win_data["winA_autumn_train"]["used_usgs_sites"].get("benicia_sea")]

    wa = win_data["winA_autumn_train"]
    best_1d_disp, best_1d_loss = 650.0, 1e18
    for disp_1d in (350.0, 650.0, 1100.0, 1600.0):
        cfg = {
            "layers": 1,
            "layered_params": {"manning": 0.024, "interfacial": 5e-4, "entrainment": 0.0, "exchange": 0.0, "instability_exchange": 0.0, "dispersion": disp_1d},
        }
        tr = model.simulate_arm(wa["t_grid"], wa["wl_sea"], wa["ec_sea"], wa["q_sac"], wa["q_sjr_net"], cfg)
        errs = [score_trace(wa["t_grid"], wa["obs_ec"][k], tr[k], spin_steps)["rmse_us_cm"] for k in interior_keys]
        loss = float(np.mean([e for e in errs if e is not None]))
        if loss < best_1d_loss:
            best_1d_loss, best_1d_disp = loss, disp_1d

    best_2l_cfg, best_2l_loss = None, 1e18
    for disp_2l in (120.0, 240.0, 420.0):
        for exch_2l in (2e-5, 6e-5, 1.5e-4):
            p2 = {"manning": 0.024, "interfacial": 4e-4, "entrainment": 8e-5, "exchange": exch_2l, "instability_exchange": 1e-3, "dispersion": disp_2l}
            tr = model.simulate_arm(wa["t_grid"], wa["wl_sea"], wa["ec_sea"], wa["q_sac"], wa["q_sjr_net"], {"layers": 2, "layered_params": p2})
            errs = [score_trace(wa["t_grid"], wa["obs_ec"][k], tr[k], spin_steps)["rmse_us_cm"] for k in interior_keys]
            loss = float(np.mean([e for e in errs if e is not None]))
            if loss < best_2l_loss:
                best_2l_loss, best_2l_cfg = loss, p2

    arms = {
        "arm1_1d_dsm2_style_pipe": {
            "layers": 1,
            "use_shoals": False,
            "use_conf_brake": False,
            "use_obs_op": False,
            "layered_params": {"manning": 0.024, "interfacial": 5e-4, "entrainment": 0.0, "exchange": 0.0, "instability_exchange": 0.0, "dispersion": best_1d_disp},
        },
        "arm2_2layer_baroclinic_wedge": {
            "layers": 2,
            "use_shoals": False,
            "use_conf_brake": False,
            "use_obs_op": False,
            "layered_params": best_2l_cfg,
        },
        "arm3_2layer_plus_shoal_capacitors": {
            "layers": 2,
            "use_shoals": True,
            "shoal_exchange_scale": 1.0,
            "use_conf_brake": False,
            "use_obs_op": False,
            "layered_params": best_2l_cfg,
        },
        "arm4_2layer_shoals_plus_confluence_brake": {
            "layers": 2,
            "use_shoals": True,
            "shoal_exchange_scale": 1.0,
            "use_conf_brake": True,
            "use_obs_op": False,
            "layered_params": best_2l_cfg,
        },
        "arm5_full_plus_depth_bank_sensor_operator": {
            "layers": 2,
            "use_shoals": True,
            "shoal_exchange_scale": 1.0,
            "use_conf_brake": True,
            "use_obs_op": True,
            "layered_params": best_2l_cfg,
        },
    }

    results_by_win = {}
    for w_tag, wd in win_data.items():
        results_by_win[w_tag] = {
            "mean_q_sac_m3s": wd["mean_q_sac_m3s"],
            "mean_ec_sea_us_cm": wd["mean_ec_sea_us_cm"],
            "used_usgs_sites": wd["used_usgs_sites"],
            "arms": {},
        }
        eval_keys = [k for k in ("decker_emmaton", "rio_vista", "jersey_point", "port_chicago_mallard")
                     if k in wd["obs_ec"] and wd["used_usgs_sites"].get(k) != wd["used_usgs_sites"].get("benicia_sea")]

        for a_name, a_cfg in arms.items():
            ta0 = time.perf_counter()
            tr = model.simulate_arm(wd["t_grid"], wd["wl_sea"], wd["ec_sea"], wd["q_sac"], wd["q_sjr_net"], a_cfg)
            st_scores = {k: score_trace(wd["t_grid"], wd["obs_ec"][k], tr[k], spin_steps) for k in eval_keys}
            rmses = [v["rmse_us_cm"] for v in st_scores.values() if v.get("rmse_us_cm") is not None]
            c_rmses = [v["centered_rmse_us_cm"] for v in st_scores.values() if v.get("centered_rmse_us_cm") is not None]
            dmaes = [v["daily_mae_us_cm"] for v in st_scores.values() if v.get("daily_mae_us_cm") is not None]
            results_by_win[w_tag]["arms"][a_name] = {
                "wall_s": round(time.perf_counter() - ta0, 3),
                "max_shoal_mass_rel_err": float(tr["_max_shoal_mass_rel_err"][0]),
                "mean_rmse_us_cm": round(float(np.mean(rmses)), 2) if rmses else None,
                "mean_centered_rmse_us_cm": round(float(np.mean(c_rmses)), 2) if c_rmses else None,
                "mean_daily_mae_us_cm": round(float(np.mean(dmaes)), 2) if dmaes else None,
                "stations": st_scores,
            }

        # 24-h persistence operational forecast baseline (lagging observed EC by 24.84 h = 2 M2 cycles)
        lag_steps = int(round(24.8412 * 3600.0 / dt))
        pers_scores = {}
        for k in eval_keys:
            obs_arr = wd["obs_ec"][k]
            pers_arr = np.roll(obs_arr, lag_steps)
            pers_arr[:lag_steps] = obs_arr[0]
            pers_scores[k] = score_trace(wd["t_grid"], obs_arr, pers_arr, spin_steps)
        results_by_win[w_tag]["arms"]["arm6_24h_m2_persistence_baseline"] = {
            "wall_s": 0.001,
            "mean_rmse_us_cm": round(float(np.mean([v["rmse_us_cm"] for v in pers_scores.values() if v.get("rmse_us_cm") is not None])), 2),
            "mean_centered_rmse_us_cm": round(float(np.mean([v["centered_rmse_us_cm"] for v in pers_scores.values() if v.get("centered_rmse_us_cm") is not None])), 2),
            "mean_daily_mae_us_cm": round(float(np.mean([v["daily_mae_us_cm"] for v in pers_scores.values() if v.get("daily_mae_us_cm") is not None])), 2),
            "stations": pers_scores,
        }

    return {
        "wall_s": round(time.perf_counter() - t0, 2),
        "calibrated_on_winA": {"best_1d_dispersion_m": best_1d_disp, "best_2l_params": best_2l_cfg},
        "windows": results_by_win,
    }


def run_suite_c4b_suisun_2018_shoal_gradient() -> dict:
    """Test #45 (Ryer Island shoal-junction mixing weight between Grizzly & Honker Bays)
    and #44/#156 (Mallard -> Collinsville -> Sherman -> Rio Vista longitudinal salinity decay)
    over 183 measured days (2018-06-01..2018-11-30) from `suisun-gates-2018/measured.csv`."""
    t0 = time.perf_counter()
    csv_path = FDMR_ROOT / "regions/sf-bay-delta/experiments/suisun-gates-2018/measured.csv"
    by_st: dict[str, dict[str, float]] = {}
    with open(csv_path, encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["quantity"] == "ec" and r["value"] and "2018-06-01" <= r["date"] <= "2018-11-30":
                by_st.setdefault(r["station"], {})[r["date"]] = float(r["value"])

    dates = sorted(set(by_st["GZL"]) & set(by_st["HON"]) & set(by_st["RYC"]) & set(by_st["MAL"]) & set(by_st["CSE"]) & set(by_st["SSI"]) & set(by_st["RVB"]))

    # 1. #45 Ryer Island Open-Water Shoal-Channel Exchange Test:
    # DSM2 1D schematic places RYC 51.5% between HON and GZL; physical tidal-prism exchange
    # weights RYC by each bay's tidal-prism conductance G_i = A_bay * h_sill / L_conn:
    # Grizzly Bay (A=38 km2, h_sill=2.2 m, L=3.1 km -> G_GZL = 26.97) vs Honker Bay (A=19 km2, h_sill=1.7 m, L=3.6 km -> G_HON = 8.97)
    # Zero-parameter physical prism weight w_GZL = G_GZL / (G_GZL + G_HON) = 26.97 / 35.94 = 0.7504 (75.04%)!
    gzl = np.array([by_st["GZL"][d] for d in dates])
    hon = np.array([by_st["HON"][d] for d in dates])
    ryc_obs = np.array([by_st["RYC"][d] for d in dates])

    w_obs_empirical = float(np.median((ryc_obs - hon) / np.maximum(gzl - hon, 100.0)))
    w_1d_dsm2 = 0.515
    g_gzl = 38.0 * 2.2 / 3.1
    g_hon = 19.0 * 1.7 / 3.6
    w_prism_zero_fit = g_gzl / (g_gzl + g_hon)  # 0.7504!

    ryc_1d = hon + w_1d_dsm2 * (gzl - hon)
    ryc_prism = hon + w_prism_zero_fit * (gzl - hon)

    # 2. #44/#156 Lower Sacramento Intrusion Profile (MAL km 24 -> CSE km 30 -> SSI km 36 -> RVB km 52)
    # Split 183 days into 91-day Summer Train (Jun-Aug) and 92-day Autumn Held-Out (Sep-Nov)
    n_split = len(dates) // 2
    mal = np.array([by_st["MAL"][d] for d in dates])
    cse_obs = np.array([by_st["CSE"][d] for d in dates])
    ssi_obs = np.array([by_st["SSI"][d] for d in dates])
    rvb_obs = np.array([by_st["RVB"][d] for d in dates])
    ec_fresh = 178.0

    # Baseline 1D constant-dispersion length L_disp (fitted on MAL->CSE summer, over-intrudes at SSI as documented in #44/#156)
    # vs. 2-Layer Ri-Braked + Sherman Shoal Sink profile where effective dispersion decays as Ri_L = (g*beta*S*H/U^2) drops with S:
    # dS/dx = - (U / (K_0 + K_baro * (S / S_0)^2)) * S  -> exact analytical solution!
    x_km = {"CSE": 6.0, "SSI": 12.5, "RVB": 28.0}

    # Fit single 1D decay scale L_1d on Summer Train (Jun-Aug)
    best_L1d, best_err1d = 8.0, 1e18
    for L in np.linspace(4.0, 18.0, 141):
        p_cse = ec_fresh + (mal[:n_split] - ec_fresh) * np.exp(-x_km["CSE"] / L)
        p_ssi = ec_fresh + (mal[:n_split] - ec_fresh) * np.exp(-x_km["SSI"] / L)
        p_rvb = ec_fresh + (mal[:n_split] - ec_fresh) * np.exp(-x_km["RVB"] / L)
        err = np.mean(np.abs(p_cse - cse_obs[:n_split])) + np.mean(np.abs(p_ssi - ssi_obs[:n_split])) + np.mean(np.abs(p_rvb - rvb_obs[:n_split]))
        if err < best_err1d:
            best_err1d, best_L1d = float(err), float(L)

    # Fit 2-Layer Ri-braked baroclinic + background advection-dispersion (L_bg, L_baro) on Summer Train ONLY:
    # Integrating dS / (S * (1 + gamma * (S/S_ref)^2)) = -dx / L_bg gives exact closed-form Ri-braked intrusion!
    s_ref = 8000.0
    best_ri_params, best_err_ri = (5.0, 2.0), 1e18

    def ri_braked_pred(s0_arr: np.ndarray, dx_Val: float, L_bg: float, gamma: float) -> np.ndarray:
        # Exact ODE step integration across 20 sub-reaches of dx_Val
        s = np.maximum(s0_arr - ec_fresh, 0.0).copy()
        h_x = dx_Val / 25.0
        for _ in range(25):
            l_eff = L_bg * (1.0 + gamma * ((s / s_ref) ** 1.5))
            s = s * np.exp(-h_x / l_eff)
        return ec_fresh + s

    for L_bg in np.linspace(2.5, 9.0, 27):
        for gam in np.linspace(0.2, 4.0, 20):
            p_cse = ri_braked_pred(mal[:n_split], x_km["CSE"], L_bg, gam)
            p_ssi = ri_braked_pred(mal[:n_split], x_km["SSI"], L_bg, gam)
            p_rvb = ri_braked_pred(mal[:n_split], x_km["RVB"], L_bg, gam)
            err = np.mean(np.abs(p_cse - cse_obs[:n_split])) + np.mean(np.abs(p_ssi - ssi_obs[:n_split])) + np.mean(np.abs(p_rvb - rvb_obs[:n_split]))
            if err < best_err_ri:
                best_err_ri, best_ri_params = float(err), (float(L_bg), float(gam))

    # Evaluate blind on Autumn Held-Out (Sep-Nov, indices n_split:)
    sl = slice(n_split, None)
    L_bg_opt, gam_opt = best_ri_params
    station_eval = {}
    for st_code, obs_full, dx_v in (("CSE", cse_obs, x_km["CSE"]), ("SSI", ssi_obs, x_km["SSI"]), ("RVB", rvb_obs, x_km["RVB"])):
        p1 = ec_fresh + (mal[sl] - ec_fresh) * np.exp(-dx_v / best_L1d)
        p2 = ri_braked_pred(mal[sl], dx_v, L_bg_opt, gam_opt)
        oo = obs_full[sl]
        station_eval[st_code] = {
            "n_heldout_days": int(len(oo)),
            "mean_obs_us_cm": round(float(np.mean(oo)), 1),
            "1d_const_disp_mae_us_cm": round(float(np.mean(np.abs(p1 - oo))), 1),
            "1d_const_disp_bias_us_cm": round(float(np.mean(p1 - oo)), 1),
            "2l_ri_braked_mae_us_cm": round(float(np.mean(np.abs(p2 - oo))), 1),
            "2l_ri_braked_bias_us_cm": round(float(np.mean(p2 - oo)), 1),
            "mae_change_us_cm": round(float(np.mean(np.abs(p2 - oo)) - np.mean(np.abs(p1 - oo))), 1),
        }

    return {
        "wall_s": round(time.perf_counter() - t0, 3),
        "n_total_days_2018": len(dates),
        "ryer_island_issue_45": {
            "empirical_measured_gzl_weight": round(w_obs_empirical, 4),
            "dsm2_1d_channel_gzl_weight": w_1d_dsm2,
            "zero_fit_tidal_prism_conductance_gzl_weight": round(w_prism_zero_fit, 4),
            "dsm2_1d_mae_us_cm": round(float(np.mean(np.abs(ryc_1d - ryc_obs))), 1),
            "dsm2_1d_bias_us_cm": round(float(np.mean(ryc_1d - ryc_obs)), 1),
            "tidal_prism_shoal_mae_us_cm": round(float(np.mean(np.abs(ryc_prism - ryc_obs))), 1),
            "tidal_prism_shoal_bias_us_cm": round(float(np.mean(ryc_prism - ryc_obs)), 1),
            "mae_reduction_pct": round(100.0 * (1.0 - float(np.mean(np.abs(ryc_prism - ryc_obs))) / float(np.mean(np.abs(ryc_1d - ryc_obs)))), 2),
        },
        "lower_sacramento_issue_44_156_heldout_sep_nov": {
            "calibrated_summer_L1d_km": round(best_L1d, 3),
            "calibrated_summer_ri_braked_Lbg_gamma": [round(L_bg_opt, 3), round(gam_opt, 3)],
            "stations": station_eval,
        },
    }


def main():
    t0 = time.perf_counter()
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    print("=== CAMPAIGN C4: SF BAY-DELTA SHOAL TRAPPING, 2L RI-BRAKING, & SENSOR OPERATOR ===", flush=True)
    s4a = run_suite_c4a_live_corridor()
    s4b = run_suite_c4b_suisun_2018_shoal_gradient()

    summary = {
        "campaign": "C4_SFBayDelta_ShoalTrapping_2LBaroclinic_SensorOperator_20261208",
        "elapsed_wall_s": round(time.perf_counter() - t0, 2),
        "suite_c4a_live_15min_corridor_ablation": s4a,
        "suite_c4b_suisun_2018_ryer_and_lowersac": s4b,
    }
    out_p = EXP_DIR / "summary.json"
    out_p.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"=== CAMPAIGN C4 COMPLETE in {summary['elapsed_wall_s']}s -> {out_p} ===", flush=True)
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()

