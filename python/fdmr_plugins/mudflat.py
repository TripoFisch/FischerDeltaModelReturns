"""Three-regime intertidal mudflat exposure state tracker & physical/sidecar couplers (#296).

Classifies shallow and intertidal cells from topobathymetric bed elevation `z_flat_m`
and local water level `z_water_m`, fuses remote-sensing water masks and daytime thermal
skin-temperature jumps (`+8 to +13 °C` on air-exposed mud vs adjacent submerged water),
and computes physical modifiers for `BioSideCar`, sediment erosion armoring, and first-flush
porewater release:

1. `EXPOSED_AIR_MUD` (`depth_m <= 0.05 m`):
   - `BioSideCar` SAV desiccation & filter-feeder valve closure (`valve_open_fraction = 0.0`),
   - Microphytobenthos diatom EPS biofilm consolidation (`1.0 -> 3.5x` critical shear `tau_c`),
   - Direct stranding + UV photolysis exposure, and evaporative porewater concentration
     building a `first_flush` pulse released on tidal re-wetting.
2. `JUST_SUBMERGED_FILM` (`0.05 < depth_m <= 0.45 m`):
   - Peak shallow wind-wave orbital bed-shear resuspension multiplier and rapid differential
     solar warming (`#297`).
3. `SUBMERGED_SHALLOW` (`depth_m > 0.45 m`):
   - Rooted SAV/eelgrass habitat window and full filter-feeder submergence (`valve_open_fraction = 1.0`).
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

FILM_MIN_DEPTH_M = 0.05  # air-exposure cutoff depth, m (#296)
SUBMERGED_MIN_DEPTH_M = 0.45  # transition from thin wave-resuspension film to submerged shallow, m (#296)
SKIN_JUMP_EXPOSED_MIN_C = 7.0  # minimum daytime thermal skin jump confirming air-exposed mudflat (+7.14 C mid-flat to +22.11 C upper flat), degC (#296)
MAX_EPS_BIOFILM_ARMOR_MULT = 3.5  # peak microphytobenthos EPS diatom critical-shear multiplier (#296)
FILM_WAVE_SHEAR_PEAK_MULT = 2.4  # shallow-film wave-orbital resuspension amplification (#296)

EXPOSED_AIR_MUD = 0
JUST_SUBMERGED_FILM = 1
SUBMERGED_SHALLOW = 2

REGIME_NAMES = {
    EXPOSED_AIR_MUD: "exposed_air_mud",
    JUST_SUBMERGED_FILM: "just_submerged_film",
    SUBMERGED_SHALLOW: "submerged_shallow",
}


def classify_depth_regime(depth_m: float | np.ndarray) -> int | np.ndarray:
    """Classify local water depth `z_water - z_flat` (m) into the three intertidal regimes (#296)."""
    if np.ndim(depth_m) == 0:
        d = float(depth_m)
        if d <= FILM_MIN_DEPTH_M:
            return EXPOSED_AIR_MUD
        if d <= SUBMERGED_MIN_DEPTH_M:
            return JUST_SUBMERGED_FILM
        return SUBMERGED_SHALLOW
    arr = np.asarray(depth_m, dtype=float)
    out = np.full(arr.shape, SUBMERGED_SHALLOW, dtype=int)
    out[arr <= SUBMERGED_MIN_DEPTH_M] = JUST_SUBMERGED_FILM
    out[arr <= FILM_MIN_DEPTH_M] = EXPOSED_AIR_MUD
    return out


def fuse_remote_sensing_exposure(
    z_water_m: np.ndarray,
    z_flat_m: np.ndarray,
    *,
    radar_wet_mask: np.ndarray | None = None,
    skin_temp_c: np.ndarray | None = None,
    adjacent_water_temp_c: float | np.ndarray | None = None,
    is_daytime_sunlit: bool = True,
) -> dict[str, np.ndarray | float]:
    """Fuse DEM + solver stage depth with surface-water masks and daytime thermal skin jump (#296).

    Returns per-cell `depth_m`, `regime` (`0, 1, 2`), `verified_exposed_mask`, `skin_jump_c`,
    and sensor agreement score (`agreement_fraction`).
    """
    zw = np.asarray(z_water_m, dtype=float)
    zf = np.asarray(z_flat_m, dtype=float)
    depth = zw - zf
    regime = classify_depth_regime(depth)
    model_exposed = regime == EXPOSED_AIR_MUD

    skin_jump = np.full(depth.shape, np.nan, dtype=float)
    thermal_exposed = None
    if skin_temp_c is not None and adjacent_water_temp_c is not None:
        skin_jump = np.asarray(skin_temp_c, dtype=float) - np.asarray(adjacent_water_temp_c, dtype=float)
        if is_daytime_sunlit:
            thermal_exposed = np.isfinite(skin_jump) & (skin_jump >= SKIN_JUMP_EXPOSED_MIN_C)

    verified_exposed = model_exposed.copy()
    checks = []
    if radar_wet_mask is not None:
        rw = np.asarray(radar_wet_mask)
        valid_r = np.isfinite(rw) & (rw >= 0) & (rw <= 1)
        if valid_r.any():
            radar_dry = rw == 0
            checks.append(float(np.mean(radar_dry[valid_r] == model_exposed[valid_r])))
            # When daytime thermal jump also confirms dry warm mud, promote thin-film ambiguity to exposed.
            if thermal_exposed is not None:
                promote = (regime == JUST_SUBMERGED_FILM) & radar_dry & thermal_exposed
                verified_exposed = verified_exposed | promote
                regime = np.where(promote, EXPOSED_AIR_MUD, regime)
    if thermal_exposed is not None:
        valid_t = np.isfinite(skin_jump)
        if valid_t.any():
            checks.append(float(np.mean(thermal_exposed[valid_t] == model_exposed[valid_t])))
            # Strong >= +8 C daytime skin jump overrides borderline thin-film stage bias.
            promote_t = (depth <= 0.15) & thermal_exposed
            verified_exposed = verified_exposed | promote_t
            regime = np.where(promote_t, EXPOSED_AIR_MUD, regime)

    agreement = float(np.mean(checks)) if checks else 1.0
    return {
        "depth_m": depth,
        "regime": regime,
        "verified_exposed": verified_exposed,
        "skin_jump_c": skin_jump,
        "agreement_fraction": round(agreement, 4),
    }


@dataclass
class MudflatExposureTracker:
    """Stateful multi-cell intertidal exposure, EPS biofilm consolidation, and first-flush tracker (#296)."""

    z_flat_m: np.ndarray
    air_exposure_hours_24h: np.ndarray | None = None
    sunlit_exposure_hours: np.ndarray | None = None
    porewater_conc_factor: np.ndarray | None = None
    was_exposed: np.ndarray | None = None

    def __post_init__(self) -> None:
        self.z_flat_m = np.asarray(self.z_flat_m, dtype=float)
        n = self.z_flat_m.shape
        if self.air_exposure_hours_24h is None:
            self.air_exposure_hours_24h = np.zeros(n, dtype=float)
        if self.sunlit_exposure_hours is None:
            self.sunlit_exposure_hours = np.zeros(n, dtype=float)
        if self.porewater_conc_factor is None:
            self.porewater_conc_factor = np.ones(n, dtype=float)
        if self.was_exposed is None:
            self.was_exposed = np.zeros(n, dtype=bool)

    def step(
        self,
        z_water_m: float | np.ndarray,
        dt_s: float,
        *,
        shortwave_w_m2: float = 0.0,
        evap_rate_mm_hr: float = 0.25,
        radar_wet_mask: np.ndarray | None = None,
        skin_temp_c: np.ndarray | None = None,
        adjacent_water_temp_c: float | None = None,
    ) -> dict[str, np.ndarray]:
        """Advance mudflat state by `dt_s` and return physical & `BioSideCar` coupling arrays."""
        dt_hr = max(float(dt_s), 0.0) / 3600.0
        zw = np.broadcast_to(np.asarray(z_water_m, dtype=float), self.z_flat_m.shape)
        sunlit = float(shortwave_w_m2) > 80.0
        fused = fuse_remote_sensing_exposure(
            zw,
            self.z_flat_m,
            radar_wet_mask=radar_wet_mask,
            skin_temp_c=skin_temp_c,
            adjacent_water_temp_c=adjacent_water_temp_c,
            is_daytime_sunlit=sunlit,
        )
        regime = np.asarray(fused["regime"], dtype=int)
        exposed = regime == EXPOSED_AIR_MUD
        film = regime == JUST_SUBMERGED_FILM
        submerged = regime == SUBMERGED_SHALLOW

        # Rolling 24-hour exponential window of air-exposure hours for BioSideCar SAV/bivalve gating.
        decay_24h = math.exp(-dt_hr / 24.0) if dt_hr < 240.0 else 0.0
        self.air_exposure_hours_24h = np.clip(
            self.air_exposure_hours_24h * decay_24h + np.where(exposed, dt_hr, 0.0),
            0.0,
            24.0,
        )

        # Sunlit exposure builds diatom EPS biofilm armoring (up to 3.5x tau_c), eroding slowly when submerged.
        self.sunlit_exposure_hours = np.where(
            exposed & sunlit,
            np.minimum(self.sunlit_exposure_hours + dt_hr, 18.0),
            self.sunlit_exposure_hours * math.exp(-dt_hr / 36.0),
        )
        eps_tau_c_mult = 1.0 + (MAX_EPS_BIOFILM_ARMOR_MULT - 1.0) * (1.0 - np.exp(-self.sunlit_exposure_hours / 4.0))

        # Evaporative porewater enrichment while exposed -> released as a first-flush pulse on re-wetting.
        rewetted = self.was_exposed & (~exposed)
        first_flush_pulse = np.where(rewetted, np.maximum(self.porewater_conc_factor - 1.0, 0.0), 0.0)
        self.porewater_conc_factor = np.where(
            exposed,
            np.minimum(self.porewater_conc_factor + max(float(evap_rate_mm_hr), 0.0) * 0.06 * dt_hr, 4.0),
            1.0,
        )
        self.was_exposed = exposed.copy()

        # Wave-orbital resuspension multiplier peaks in the 0.05..0.45 m just-submerged film.
        wave_resuspension_mult = np.where(
            exposed,
            0.0,
            np.where(film, FILM_WAVE_SHEAR_PEAK_MULT, 1.0),
        )
        valve_open_fraction = np.where(exposed, 0.0, np.where(film, 0.5, 1.0))
        sav_submergence_ok = submerged & (self.air_exposure_hours_24h < 3.0)

        return {
            "depth_m": np.asarray(fused["depth_m"], dtype=float),
            "regime": regime,
            "air_exposure_hours_24h": self.air_exposure_hours_24h.copy(),
            "eps_tau_c_multiplier": eps_tau_c_mult,
            "wave_resuspension_multiplier": wave_resuspension_mult,
            "first_flush_pulse": first_flush_pulse,
            "valve_open_fraction": valve_open_fraction,
            "sav_habitat_viable": sav_submergence_ok,
        }
