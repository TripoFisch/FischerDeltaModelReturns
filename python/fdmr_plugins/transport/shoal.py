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
    """Exact mass-conserving step for an off-channel tidal-trapping shoal capacitor (#289, ref:boon1975)."""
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
    if not math.isfinite(dt_s) or dt_s <= 0.0 or channel_vol_m3 <= 0.0 or shoal_area_m2 <= 0.0 or tau_s <= 0.0:
        return max(float(channel_sal), 0.0), max(float(shoal_sal), 0.0)
    w = min(max(float(share), 0.0), 1.0)
    h_prev = max(float(z_prev_m) - float(shoal_bed_m), 0.35)
    v_shoal = float(shoal_area_m2) * h_prev
    dz_dt = (float(z_now_m) - float(z_prev_m)) / float(dt_s)
    dv_prism = w * float(shoal_area_m2) * dz_dt * float(dt_s)
    dv_bg = min(w * (v_shoal / float(tau_s)) * float(dt_s), 0.25 * float(channel_vol_m3), 0.25 * v_shoal)
    sc = max(float(channel_sal), 0.0)
    ss = max(float(shoal_sal), 0.0)
    if dv_prism >= 0.0:
        take = min(dv_prism, 0.35 * float(channel_vol_m3))
        m_flux = (take + dv_bg) * sc - dv_bg * ss
    else:
        give = min(-dv_prism, 0.35 * v_shoal)
        m_flux = dv_bg * sc - (give + dv_bg) * ss
    sc_new = max((float(channel_vol_m3) * sc - m_flux) / float(channel_vol_m3), 0.0)
    ss_new = max((v_shoal * ss + m_flux) / v_shoal, 0.0)
    return sc_new, ss_new


def step_ri_braked_profile(
    s_seaward: float | np.ndarray,
    s_fresh: float,
    dx_m: float,
    l_bg_m: float,
    gamma: float,
    s_ref: float,
    substeps: int = 25,
) -> float | np.ndarray:
    """Richardson-braked baroclinic salinity decay upstream over `dx_m` (#44, #156, #289)."""
    if np.ndim(s_seaward) == 0:
        val = float(s_seaward)
        if _native is not None and hasattr(_native, "step_ri_braked_profile"):
            return float(_native.step_ri_braked_profile(val, s_fresh, dx_m, l_bg_m, gamma, s_ref, substeps))
        if not math.isfinite(dx_m) or dx_m <= 0.0 or not math.isfinite(l_bg_m) or l_bg_m <= 0.0:
            return val
        excess = max(val - float(s_fresh), 0.0)
        if excess == 0.0:
            return float(s_fresh)
        n = max(int(substeps), 1)
        hx = float(dx_m) / n
        for _ in range(n):
            scale = 1.0 + (gamma * ((excess / s_ref) ** 1.5) if gamma > 0.0 and s_ref > 0.0 else 0.0)
            excess *= math.exp(-hx / (float(l_bg_m) * scale))
        return float(s_fresh) + excess

    arr = np.asarray(s_seaward, dtype=float)
    if not math.isfinite(dx_m) or dx_m <= 0.0 or not math.isfinite(l_bg_m) or l_bg_m <= 0.0:
        return arr.copy()
    excess = np.maximum(arr - float(s_fresh), 0.0)
    n = max(int(substeps), 1)
    hx = float(dx_m) / n
    for _ in range(n):
        scale = 1.0 + (gamma * ((excess / s_ref) ** 1.5) if gamma > 0.0 and s_ref > 0.0 else 0.0)
        excess = excess * np.exp(-hx / (float(l_bg_m) * scale))
    return float(s_fresh) + excess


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
