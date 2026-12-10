"""Zero-fit tidal-prism shoal conductance, mass-conserving off-channel shoal
capacitors, and Richardson-braked baroclinic dispersion (#44, #45, #156, #289).

Delegates to `fdmr_py` native Rust functions when available, with exact floating-point
Python parity so unit checks run with or without a compiled extension.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

try:
    import fdmr_py as _native
except ImportError:  # pragma: no cover - Windows pure-Python test path
    _native = None


def shoal_prism_conductance(area_m2: float, sill_depth_m: float, connector_length_m: float) -> float:
    """Zero-parameter tidal-prism conductance `G = A_bay * h_sill / L_conn` (m²; ref:boon1975)."""
    if _native is not None and hasattr(_native, "shoal_prism_conductance"):
        return float(_native.shoal_prism_conductance(area_m2, sill_depth_m, connector_length_m))
    if (
        not (math.isfinite(area_m2) and math.isfinite(sill_depth_m) and math.isfinite(connector_length_m))
        or area_m2 <= 0.0
        or sill_depth_m <= 0.0
        or connector_length_m <= 0.0
    ):
        return 0.0
    return float(area_m2 * sill_depth_m / connector_length_m)


def shoal_junction_weights(bays: list[tuple[float, float, float]]) -> list[float]:
    """Normalized zero-fit tidal-prism conductance weights across connecting shoal bays (#45, #289).

    Each item is `(area_m2, sill_depth_m, connector_length_m)`.
    """
    gs = [shoal_prism_conductance(a, h, length) for a, h, length in bays]
    tot = sum(gs)
    if tot <= 0.0:
        return [1.0 / len(bays)] * len(bays) if bays else []
    return [g / tot for g in gs]


def step_shoal_capacitor(
    channel_vol_m3: float,
    channel_sal: float,
    shoal_area_m2: float,
    shoal_bed_m: float,
    z_prev_m: float,
    z_now_m: float,
    shoal_sal: float,
    tau_s: float,
    share: float,
    dt_s: float,
) -> tuple[float, float]:
    """Exact mass-conserving, constancy-preserving two-compartment shoal exchange step (#289, ref:boon1975)."""
    if _native is not None and hasattr(_native, "step_shoal_capacitor"):
        sc, ss = _native.step_shoal_capacitor(
            channel_vol_m3,
            channel_sal,
            shoal_area_m2,
            shoal_bed_m,
            z_prev_m,
            z_now_m,
            shoal_sal,
            tau_s,
            share,
            dt_s,
        )
        return float(sc), float(ss)
    if (
        not math.isfinite(dt_s)
        or dt_s <= 0.0
        or not (math.isfinite(channel_vol_m3) and math.isfinite(shoal_area_m2) and math.isfinite(tau_s))
        or channel_vol_m3 <= 0.0
        or shoal_area_m2 <= 0.0
        or tau_s <= 0.0
        or not (math.isfinite(channel_sal) and math.isfinite(shoal_sal) and math.isfinite(z_prev_m) and math.isfinite(z_now_m))
    ):
        return max(float(channel_sal), 0.0), max(float(shoal_sal), 0.0)
    w = min(max(float(share), 0.0), 1.0) if math.isfinite(share) else 0.0
    h_mean = max(0.5 * (float(z_prev_m) + float(z_now_m)) - float(shoal_bed_m), 0.35)
    v_shoal = float(shoal_area_m2) * h_mean
    dv_prism = abs(w * float(shoal_area_m2) * (float(z_now_m) - float(z_prev_m)))
    dv_bg = w * (v_shoal / float(tau_s)) * float(dt_s)
    dv_drive = 0.5 * dv_prism + dv_bg
    sc = max(float(channel_sal), 0.0)
    ss = max(float(shoal_sal), 0.0)
    if dv_drive <= 0.0 or abs(sc - ss) <= 1e-15 * max(sc, ss, 1.0):
        return sc, ss
    v_eq = (float(channel_vol_m3) * v_shoal) / (float(channel_vol_m3) + v_shoal)
    dv_exch = -v_eq * math.expm1(-dv_drive / v_eq)
    m_flux = dv_exch * (sc - ss)
    sc_new = max((float(channel_vol_m3) * sc - m_flux) / float(channel_vol_m3), 0.0)
    ss_new = max((v_shoal * ss + m_flux) / v_shoal, 0.0)
    return sc_new, ss_new


def step_shoal_fill_drain(
    channel_vol_m3: float,
    channel_sal: float,
    shoal_vol_m3: float,
    shoal_sal: float,
    dv_into_shoal_m3: float,
    dv_bg_m3: float = 0.0,
) -> tuple[float, float, float, float]:
    """Coupled evolving-volume and salt-inventory fill/drain step `(V_ch', S_ch', V_sh', S_sh')` (#289)."""
    if _native is not None and hasattr(_native, "step_shoal_fill_drain"):
        vc, sc, vs, ss = _native.step_shoal_fill_drain(
            channel_vol_m3, channel_sal, shoal_vol_m3, shoal_sal, dv_into_shoal_m3, dv_bg_m3
        )
        return float(vc), float(sc), float(vs), float(ss)
    vc0 = max(float(channel_vol_m3), 1e-6)
    vs0 = max(float(shoal_vol_m3), 1e-6)
    sc0 = max(float(channel_sal), 0.0)
    ss0 = max(float(shoal_sal), 0.0)
    dv = min(max(float(dv_into_shoal_m3), -0.85 * vs0), 0.85 * vc0) if math.isfinite(dv_into_shoal_m3) else 0.0
    if dv >= 0.0:
        vc1, vs1 = vc0 - dv, vs0 + dv
        sc1, ss1 = sc0, (vs0 * ss0 + dv * sc0) / vs1
    else:
        ret = -dv
        vc1, vs1 = vc0 + ret, vs0 - ret
        sc1, ss1 = (vc0 * sc0 + ret * ss0) / vc1, ss0
    bg = max(float(dv_bg_m3), 0.0) if math.isfinite(dv_bg_m3) else 0.0
    if bg > 0.0 and abs(sc1 - ss1) > 1e-15 * max(sc1, ss1, 1.0):
        v_eq = (vc1 * vs1) / (vc1 + vs1)
        dv_ex = -v_eq * math.expm1(-bg / v_eq)
        mf = dv_ex * (sc1 - ss1)
        sc1 = max((vc1 * sc1 - mf) / vc1, 0.0)
        ss1 = max((vs1 * ss1 + mf) / vs1, 0.0)
    return vc1, sc1, vs1, ss1


def baroclinic_depth_attenuation(depth_m: float, ref_strait_depth_m: float) -> float:
    """Shallow-channel cubic depth attenuation `(depth_m / ref_strait_depth_m)^3` (`<= 1.0`; #289)."""
    if not (math.isfinite(depth_m) and math.isfinite(ref_strait_depth_m)) or ref_strait_depth_m <= 0.0:
        return 1.0
    if depth_m <= 0.0:
        return 0.0
    return min(max(float(depth_m) / float(ref_strait_depth_m), 0.0), 1.0) ** 3


def step_ri_braked_profile(
    s_seaward: float | np.ndarray,
    s_fresh: float,
    dx_m: float,
    l_bg_m: float,
    gamma: float,
    s_ref: float,
    substeps: int = 25,
    *,
    depth_m: float = 0.0,
    ref_strait_depth_m: float = 0.0,
) -> float | np.ndarray:
    """Richardson-braked baroclinic salinity decay upstream over `dx_m` (#44, #156, #289).

    When `ref_strait_depth_m > 0`, scales `gamma` by `(depth_m / ref_strait_depth_m)^3`
    so deep-strait gravitational dispersion collapses cleanly in shallow river channels.
    """
    gamma_eff = float(gamma) * baroclinic_depth_attenuation(depth_m, ref_strait_depth_m)
    if np.ndim(s_seaward) == 0:
        val = float(s_seaward)
        if _native is not None and hasattr(_native, "step_ri_braked_profile"):
            return float(
                _native.step_ri_braked_profile(
                    val, s_fresh, dx_m, l_bg_m, gamma, s_ref, substeps, depth_m, ref_strait_depth_m
                )
            )
        if not math.isfinite(dx_m) or dx_m <= 0.0 or not math.isfinite(l_bg_m) or l_bg_m <= 0.0:
            return val
        excess = max(val - float(s_fresh), 0.0)
        if excess == 0.0:
            return float(s_fresh)
        d = float(dx_m) / float(l_bg_m)
        if gamma_eff <= 0.0 or s_ref <= 0.0:
            return float(s_fresh) + excess * math.exp(-d)
        p = 1.5
        a = gamma_eff * ((excess / float(s_ref)) ** p)
        lo, hi = 0.0, d
        q = min(max(d / (1.0 + a), 0.0), d)
        for _ in range(12):
            f = q - (a / p) * math.expm1(-p * q) - d
            if abs(f) <= 1e-14 * max(d, 1.0):
                break
            if f < 0.0:
                lo = q
            else:
                hi = q
            cand = q - f / (1.0 + a * math.exp(-p * q))
            q = cand if (lo < cand < hi) else 0.5 * (lo + hi)
        return float(s_fresh) + excess * math.exp(-q)

    arr = np.asarray(s_seaward, dtype=float)
    if not math.isfinite(dx_m) or dx_m <= 0.0 or not math.isfinite(l_bg_m) or l_bg_m <= 0.0:
        return arr.copy()
    return np.array(
        [
            step_ri_braked_profile(
                float(v),
                s_fresh,
                dx_m,
                l_bg_m,
                gamma,
                s_ref,
                substeps,
                depth_m=depth_m,
                ref_strait_depth_m=ref_strait_depth_m,
            )
            for v in arr
        ],
        dtype=float,
    )


@dataclass
class ShoalCapacitor:
    """Stateful off-channel shoal side-pocket coupled to one or more network/layered cells (#289)."""

    id: str
    area_m2: float
    bed_m: float
    tau_s: float
    connections: list[tuple[int, float]]  # [(cell_index, conductance_share), ...]
    salinity: float = 0.0
    z_prev_m: float = 0.0

    def step_cells(
        self,
        cell_volumes_m3: list[float],
        cell_salinities: list[float],
        cell_levels_m: list[float],
        dt_s: float,
    ) -> list[float]:
        """Advance coupled channel cells and shoal inventory over `dt_s`, returning updated cell salinities."""
        if not self.connections:
            return list(cell_salinities)
        out = list(cell_salinities)
        w_tot = sum(max(w, 0.0) for _, w in self.connections) or 1.0
        z_now = sum(max(w, 0.0) * float(cell_levels_m[idx]) for idx, w in self.connections) / w_tot
        z_prev = self.z_prev_m
        for idx, raw_w in self.connections:
            share = max(raw_w, 0.0) / w_tot
            out[idx], self.salinity = step_shoal_capacitor(
                float(cell_volumes_m3[idx]),
                float(out[idx]),
                self.area_m2,
                self.bed_m,
                z_prev,
                z_now,
                self.salinity,
                self.tau_s,
                share,
                dt_s,
            )
        self.z_prev_m = z_now
        return out


@dataclass
class TransientBranchedSalinity1D:
    """Conservative implicit finite-volume Y-network + crossover salinity reach (`#300`).

    Solves a coupled estuarine trunk + north branch + south branch + inter-branch
    crossover channel with harmonic face diffusive transmissibility (`K_baro = 0`),
    donor-upwind signed advection, and exact continuity-consistent tidal-prism
    excursion discharge `Q(x, t) = Q_river(x, t) - dV_landward(x, t) / dt` so uniform
    salinity `S == const` is preserved to machine precision under rising and falling tides.
    """

    dx_m: float = 1500.0
    n_trunk: int = 13
    n_north: int = 14
    n_south: int = 15
    k_trunk_m2_s: float = 265.0
    k_north_m2_s: float = 235.0
    k_south_m2_s: float = 115.0
    crossover_share: float = 0.14
    diversion_share: float = 0.18
    upstream_north_prism_area_m2: float = 2.6e7
    upstream_south_prism_area_m2: float = 4.2e7
    trunk_lateral_prism_area_m2: float = 0.0
    crossover_in_sv: bool = False
    time_order: int = 1
    tide_lag_s: float = 5400.0

    def __post_init__(self) -> None:
        n_tot = self.n_trunk + self.n_north + self.n_south
        self.h_m = np.zeros(n_tot, dtype=float)
        self.w_m = np.zeros(n_tot, dtype=float)
        self.k_m2_s = np.zeros(n_tot, dtype=float)
        for i in range(self.n_trunk):
            f = i / max(self.n_trunk - 1, 1)
            self.h_m[i] = 13.5 * (1.0 - f) + 9.2 * f
            self.w_m[i] = 2100.0 * (1.0 - 0.35 * f)
            self.k_m2_s[i] = self.k_trunk_m2_s
        for i in range(self.n_north):
            idx = self.n_trunk + i
            self.h_m[idx] = 8.4 - 0.08 * i
            self.w_m[idx] = 680.0 - 12.0 * i
            self.k_m2_s[idx] = self.k_north_m2_s
        for i in range(self.n_south):
            idx = self.n_trunk + self.n_north + i
            self.h_m[idx] = 9.4 - 0.06 * i
            self.w_m[idx] = 820.0 - 14.0 * i
            self.k_m2_s[idx] = self.k_south_m2_s

        self.edges: list[tuple[int, int, str]] = [(i, i + 1, "trunk") for i in range(self.n_trunk - 1)]
        self.edges.append((self.n_trunk - 1, self.n_trunk, "north"))
        self.edges += [(self.n_trunk + i, self.n_trunk + i + 1, "north") for i in range(self.n_north - 1)]
        self.edges.append((self.n_trunk - 1, self.n_trunk + self.n_north, "south"))
        self.edges += [(self.n_trunk + self.n_north + i, self.n_trunk + self.n_north + i + 1, "south") for i in range(self.n_south - 1)]
        self.s_psu = np.full(n_tot, 0.14, dtype=float)
        self.z_prev_m: float | None = None

    def initialize_profile(self, s_mouth_psu: float, s_north_psu: float = 0.11, s_south_psu: float = 0.16) -> None:
        for i in range(self.n_trunk):
            self.s_psu[i] = s_north_psu + (s_mouth_psu - s_north_psu) * math.exp(-i * self.dx_m / 14000.0)
        s_conf = float(self.s_psu[self.n_trunk - 1])
        for i in range(self.n_north):
            self.s_psu[self.n_trunk + i] = s_north_psu + (s_conf - s_north_psu) * math.exp(-(i + 1) * self.dx_m / 7000.0)
        for i in range(self.n_south):
            self.s_psu[self.n_trunk + self.n_north + i] = s_south_psu + (s_conf - s_south_psu) * math.exp(-(i + 1) * self.dx_m / 6500.0)

    def step(
        self,
        dt_s: float,
        z_tide_m: float,
        s_mouth_psu: float,
        q_north_m3_s: float,
        q_south_m3_s: float,
        *,
        s_north_psu: float = 0.10,
        s_south_psu: float = 0.16,
        south_exports_m3_s: float = 135.0,
        enable_tidal_prism: bool = True,
        sv_flows: tuple[float, float, float] | None = None,
        tvd_minmod: bool = False,
    ) -> dict[str, float]:
        """Advance one implicit conservative finite-volume step and return station & flux diagnostics.

        When `sv_flows = (q_north_seaward_m3_s, q_south_seaward_m3_s, q_crossover_n2s_m3_s)` is
        supplied from a momentum-coupled `SaintVenant` network, uses those exact dynamic tidal
        discharges while preserving machine-precision finite-volume continuity `(V_new - V_old)/dt`.
        """
        z_now = float(z_tide_m)
        use_prism = enable_tidal_prism or (sv_flows is not None)
        z_old = z_now if (self.z_prev_m is None or not use_prism) else float(self.z_prev_m)
        self.z_prev_m = z_now

        area_old = np.maximum(self.h_m + 0.75 * z_old, 0.5) * self.w_m
        area_new = np.maximum(self.h_m + 0.75 * z_now, 0.5) * self.w_m
        vol_old = area_old * self.dx_m
        vol_new = area_new * self.dx_m
        dz_dt = 0.75 * (z_now - z_old) / dt_s
        if self.trunk_lateral_prism_area_m2 > 0.0:
            # Single-counted lateral shallow-embayment tidal prism distributed across middle trunk cells 3..10:
            lat_cells = slice(3, min(11, self.n_trunk))
            n_lat = max(1, min(11, self.n_trunk) - 3)
            a_lat_each = float(self.trunk_lateral_prism_area_m2) / float(n_lat)
            vol_old = vol_old.copy()
            vol_new = vol_new.copy()
            vol_old[lat_cells] += a_lat_each * max(1.6 + 0.75 * z_old, 0.15)
            vol_new[lat_cells] += a_lat_each * max(1.6 + 0.75 * z_now, 0.15)
        dvol_dt = (vol_new - vol_old) / dt_s

        qn = max(float(q_north_m3_s), 90.0)
        q_div = self.diversion_share * qn
        q_x_net = self.crossover_share * qn
        qn_upper_net = max(60.0, qn - q_div)
        qs_upper_net = max(30.0, float(q_south_m3_s) + q_div - float(south_exports_m3_s))

        # Continuity-exact seaward discharge Q_seaward (positive = seaward ebb, negative = landward flood):
        # For every cell i, (V_i^{new} - V_i^{old})/dt = sum(Q_into_i) - sum(Q_out_of_i).
        n_tr, n_no, n_so = self.n_trunk, self.n_north, self.n_south
        i_no_x = n_tr + 10
        i_so_x = n_tr + n_no + 10

        if sv_flows is not None:
            q_up_no = float(sv_flows[0])
            q_up_so = float(sv_flows[1])
            q_cross = float(sv_flows[2]) if self.crossover_share > 0.0 else 0.0
        else:
            q_up_no = qn_upper_net - (self.upstream_north_prism_area_m2 * dz_dt if enable_tidal_prism else 0.0)
            q_up_so = qs_upper_net - (self.upstream_south_prism_area_m2 * dz_dt if enable_tidal_prism else 0.0)
            q_cross = q_x_net + (0.22 * self.upstream_south_prism_area_m2 * dz_dt if enable_tidal_prism else 0.0)

        q_edge: dict[tuple[int, int], float] = {}
        x_in_continuity = not (sv_flows is not None and self.crossover_in_sv)
        q_cur_no = q_up_no
        for j in range(n_no - 1, -1, -1):
            idx = n_tr + j
            q_out_seaward = q_cur_no - float(dvol_dt[idx]) - (q_cross if (x_in_continuity and idx == i_no_x) else 0.0)
            i_sea = (n_tr - 1) if j == 0 else (n_tr + j - 1)
            q_edge[(i_sea, idx)] = q_out_seaward
            q_cur_no = q_out_seaward

        q_cur_so = q_up_so
        for j in range(n_so - 1, -1, -1):
            idx = n_tr + n_no + j
            q_out_seaward = q_cur_so - float(dvol_dt[idx]) + (q_cross if (x_in_continuity and idx == i_so_x) else 0.0)
            i_sea = (n_tr - 1) if j == 0 else (n_tr + n_no + j - 1)
            q_edge[(i_sea, idx)] = q_out_seaward
            q_cur_so = q_out_seaward

        q_cur_tr = q_edge[(n_tr - 1, n_tr)] + q_edge[(n_tr - 1, n_tr + n_no)]
        for i in range(n_tr - 1, 0, -1):
            q_out_seaward = q_cur_tr - float(dvol_dt[i])
            q_edge[(i - 1, i)] = q_out_seaward
            q_cur_tr = q_out_seaward
        q_mouth_seaward = q_cur_tr - float(dvol_dt[0])

        theta = 0.55 if int(self.time_order) >= 2 else 1.0
        om_th = 1.0 - theta
        mat = np.diag(vol_new / dt_s)
        rhs = (vol_old / dt_s) * self.s_psu.copy()

        # Seaward mouth boundary at cell 0 (signed donor upwind + harmonic diffusion):
        t_bc = (area_new[0] * self.k_m2_s[0]) / (0.5 * self.dx_m)
        mat[0, 0] += theta * t_bc
        rhs[0] += t_bc * float(s_mouth_psu) - om_th * t_bc * float(self.s_psu[0])
        if q_mouth_seaward >= 0.0:
            mat[0, 0] += theta * q_mouth_seaward
            rhs[0] -= om_th * q_mouth_seaward * float(self.s_psu[0])
        else:
            rhs[0] += (-q_mouth_seaward) * float(s_mouth_psu)

        # Upstream north & south river boundaries (signed donor upwind):
        idx_no_top = n_tr + n_no - 1
        if q_up_no >= 0.0:
            rhs[idx_no_top] += q_up_no * float(s_north_psu)
        else:
            mat[idx_no_top, idx_no_top] += theta * (-q_up_no)
            rhs[idx_no_top] -= om_th * (-q_up_no) * float(self.s_psu[idx_no_top])

        idx_so_top = n_tr + n_no + n_so - 1
        if q_up_so >= 0.0:
            rhs[idx_so_top] += q_up_so * float(s_south_psu)
        else:
            mat[idx_so_top, idx_so_top] += theta * (-q_up_so)
            rhs[idx_so_top] -= om_th * (-q_up_so) * float(self.s_psu[idx_so_top])

        # Inter-branch crossover link between north (i_no_x) and south (i_so_x):
        l_x = 5600.0
        a_x = 1350.0
        k_x = 95.0 if self.crossover_share > 0.0 else 0.0
        t_x = (a_x * k_x) / l_x
        if self.crossover_share > 0.0:
            mat[i_no_x, i_no_x] += theta * t_x
            mat[i_no_x, i_so_x] -= theta * t_x
            mat[i_so_x, i_so_x] += theta * t_x
            mat[i_so_x, i_no_x] -= theta * t_x
            if om_th > 0.0:
                df_x = om_th * t_x * float(self.s_psu[i_no_x] - self.s_psu[i_so_x])
                rhs[i_no_x] -= df_x
                rhs[i_so_x] += df_x
            if x_in_continuity:
                if q_cross >= 0.0:
                    mat[i_no_x, i_no_x] += theta * q_cross
                    mat[i_so_x, i_no_x] -= theta * q_cross
                    if om_th > 0.0:
                        af_x = om_th * q_cross * float(self.s_psu[i_no_x])
                        rhs[i_no_x] -= af_x
                        rhs[i_so_x] += af_x
                else:
                    mat[i_so_x, i_so_x] += theta * (-q_cross)
                    mat[i_no_x, i_so_x] -= theta * (-q_cross)
                    if om_th > 0.0:
                        af_x = om_th * (-q_cross) * float(self.s_psu[i_so_x])
                        rhs[i_so_x] -= af_x
                        rhs[i_no_x] += af_x
            else:
                # Continuity already closed at SV port nodes; exchange equal-volume net dilution flux across crossover:
                q_ex = abs(q_cross)
                if q_cross >= 0.0:
                    mat[i_so_x, i_so_x] += theta * q_ex
                    mat[i_so_x, i_no_x] -= theta * q_ex
                    if om_th > 0.0:
                        rhs[i_so_x] += om_th * q_ex * float(self.s_psu[i_no_x] - self.s_psu[i_so_x])
                else:
                    mat[i_no_x, i_no_x] += theta * q_ex
                    mat[i_no_x, i_so_x] -= theta * q_ex
                    if om_th > 0.0:
                        rhs[i_no_x] += om_th * q_ex * float(self.s_psu[i_so_x] - self.s_psu[i_no_x])

        for idx_e, (i_sea, i_land, _) in enumerate(self.edges):
            qf = q_edge[(i_sea, i_land)]
            tf = 1.0 / (
                0.5 * self.dx_m / max(area_new[i_sea] * self.k_m2_s[i_sea], 1e-3)
                + 0.5 * self.dx_m / max(area_new[i_land] * self.k_m2_s[i_land], 1e-3)
            )
            mat[i_sea, i_sea] += theta * tf
            mat[i_sea, i_land] -= theta * tf
            mat[i_land, i_land] += theta * tf
            mat[i_land, i_sea] -= theta * tf
            if om_th > 0.0:
                df_e = om_th * tf * float(self.s_psu[i_sea] - self.s_psu[i_land])
                rhs[i_sea] -= df_e
                rhs[i_land] += df_e
            if qf >= 0.0:
                mat[i_land, i_land] += theta * qf
                mat[i_sea, i_land] -= theta * qf
                if om_th > 0.0:
                    af_e = om_th * qf * float(self.s_psu[i_land])
                    rhs[i_land] -= af_e
                    rhs[i_sea] += af_e
            else:
                mat[i_sea, i_sea] += theta * (-qf)
                mat[i_land, i_sea] -= theta * (-qf)
                if om_th > 0.0:
                    af_e = om_th * (-qf) * float(self.s_psu[i_sea])
                    rhs[i_sea] -= af_e
                    rhs[i_land] += af_e
            if tvd_minmod and abs(qf) > 1e-3:
                # Minmod TVD antidiffusive deferred-correction flux removing 1st-order upwind smearing:
                af = 0.5 * (float(area_new[i_sea]) + float(area_new[i_land]))
                cfl_f = min(abs(qf) * dt_s / max(af * self.dx_m, 1.0), 0.95)
                ds_face = float(self.s_psu[i_land] - self.s_psu[i_sea])
                i_up2 = (i_land + 1) if (qf >= 0.0 and i_land + 1 < len(self.s_psu) and idx_e + 1 < len(self.edges) and self.edges[idx_e + 1][0] == i_land) else (
                    (i_sea - 1) if (qf < 0.0 and i_sea - 1 >= 0 and idx_e > 0 and self.edges[idx_e - 1][1] == i_sea) else None
                )
                if i_up2 is not None and abs(ds_face) > 1e-12:
                    ds_up = float(self.s_psu[i_up2] - self.s_psu[i_land]) if qf >= 0.0 else float(self.s_psu[i_sea] - self.s_psu[i_up2])
                    r_slope = ds_up / ds_face
                    phi = max(0.0, min(1.0, r_slope))
                    # Both ds_face = S[i_land] - S[i_sea] and the rhs update (-f_anti on i_sea,
                    # +f_anti on i_land) are oriented in (i_sea -> i_land):
                    # - landward flow (qf < 0, donor i_sea): S_face = S_sea + 0.5*(1-cfl)*phi*ds_face -> f_anti = +0.5*|qf|*(1-cfl)*phi*ds_face
                    # - seaward flow  (qf > 0, donor i_land): S_face = S_land - 0.5*(1-cfl)*phi*ds_face -> less salt leaves i_land for i_sea -> f_anti = +0.5*|qf|*(1-cfl)*phi*ds_face
                    f_anti = 0.5 * abs(qf) * (1.0 - cfl_f) * phi * ds_face
                    # Conservative opposite-sign contribution across face (i_sea -> i_land):
                    f_max = 0.45 * min(float(vol_old[i_sea]) * float(self.s_psu[i_sea]), float(vol_old[i_land]) * float(self.s_psu[i_land])) / dt_s
                    f_anti = max(-f_max, min(f_max, f_anti))
                    rhs[i_sea] -= f_anti
                    rhs[i_land] += f_anti

        self.s_psu = np.maximum(np.linalg.solve(mat, rhs), 0.0)
        s_no_x = float(self.s_psu[i_no_x])
        s_so_x = float(self.s_psu[i_so_x])
        adv_flux_x = (q_cross * s_no_x if q_cross >= 0.0 else q_cross * s_so_x) if self.crossover_share > 0.0 else 0.0
        disp_flux_x = (t_x * (s_no_x - s_so_x)) if self.crossover_share > 0.0 else 0.0
        return {
            "confluence_psu": float(self.s_psu[n_tr - 1]),
            "north_mid_psu": float(self.s_psu[n_tr + 9]),
            "south_lower_psu": float(self.s_psu[n_tr + n_no + 6]),
            "south_upper_psu": float(self.s_psu[n_tr + n_no + 12]),
            "q_mouth_seaward_m3_s": float(q_mouth_seaward),
            "q_crossover_north_to_south_m3_s": float(q_cross if self.crossover_share > 0.0 else 0.0),
            "crossover_adv_salt_psu_m3_s": float(adv_flux_x),
            "crossover_disp_salt_psu_m3_s": float(disp_flux_x),
        }

