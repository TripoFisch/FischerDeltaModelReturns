Sturgeon 1.3.0 is the tagged **14-Day All-Published-Regions Bakeoff Release** (`v1.3.0`), pairing the exact frozen solver math with the complete 41-campaign Official Lab Notebook (`E1` + `C1–C40`) and the reproducible 14-day multi-region benchmark dataset (`2026-11-24` to `2026-12-08 UTC`) across all three published regions.

**Live:** [San Francisco Bay-Delta](https://tripofisch.com/sturgeon/bay-delta/), [Columbia River](https://tripofisch.com/sturgeon/columbia/), [Rhine-Meuse](https://tripofisch.com/sturgeon/rhine-meuse/), and [Official Lab Notebook](https://tripofisch.com/sturgeon/lab-notebook/).

## Tied 14-Day Bakeoff Math & Data (`C34`, `v1.3.0`)

- **Bakeoff window:** `2026-11-24T00:00:00Z to 2026-12-08T00:00:00Z (14.0 days)`
- **Canonical Lab Notebook entry:** `grand-last14days-all-published-regions-c34-20261208`
- **Committed data & runner receipt:** `tools/validation/grand_last14days_all_published_regions_c34_20261208/` (`evidence/summary.json`, `RESULTS.md`, `run_c34.py`)
- **Frozen Rust solver SHA-256 fingerprints (`crates/fdmr-math` & `crates/fdmr-py`):**
  - `crates/fdmr-math/src/layered.rs`: `b41b2df2ebf086a465b7997a2987f1cdc88e79f5463288c822504a120549a88e`
  - `crates/fdmr-math/src/ice.rs`: `c2ca85f7b9cc346756cab6ecaf8bd8a7b3f340a7071c16cc1a429448273e12e9`
  - `crates/fdmr-py/src/lib.rs`: `d4cfc6e6ab805f0a2e4520c8037908f428b2cde80da133971c006ae00f7c476a`

### Last-14-Days Scorecard vs Reality & Competing Operational Models (`Nov 24 – Dec 8, 2026`)

1. **San Francisco Bay-Delta (`sf-bay-delta`):**
   - **Offshore / SF Bar Waves (`NDBC 46026 -> 46237`):** Wave height RMSE `1.5217 m` vs `0.4767 m` raw offshore buoy and `0.4281 m` no-current shoaling.
   - **Strait, Shallows & Coupled Delta Salinity (`USGS 11455780`, `11455508`, `11337190`):** Benicia Strait EC RMSE `9175.79 uS/cm` (3L) vs `10976.07 uS/cm` (1D constant-dispersion); Port Chicago `None uS/cm` vs `None uS/cm` (1D); Jersey Point `None uS/cm` vs `None uS/cm` (1D); tidal-flow correlation `r = 0.67` (Rio Vista) and `r = 0.8207` (Jersey Point).
   - **Bay & Strait Water Levels vs Live NOAA 3D `SFBOFS` & Harmonics:** Richmond `{'noaa_operational_harmonics_centered_rmse_m': 0.0747, 'live_noaa_3d_sfbofs_centered_rmse_m': 0.0581, 'final_sturgeon_centered_rmse_m': 0.1107, 'n_sfbofs_nowcast_points': 3361}`; Port Chicago `{'noaa_operational_harmonics_centered_rmse_m': 0.1037, 'live_noaa_3d_sfbofs_centered_rmse_m': 0.0723, 'final_sturgeon_centered_rmse_m': 0.3861, 'n_sfbofs_nowcast_points': 3361}`.
   - **Shallow-Bay Water Temperature & Surface Mixing (`°C`):** `{'arm1_advection_only': {'benicia_strait_11455780_rmse_c': 0.956, 'redwood_city_shallow_bay_9414523_rmse_c': None}, 'arm4_full_2L_flats_wind_mixing': {'benicia_strait_11455780_rmse_c': 0.655, 'redwood_city_shallow_bay_9414523_rmse_c': None}}`.
2. **Columbia River & Bar (`columbia`):**
   - **Estuary Water Levels vs Live NOAA 3D `SSCOFS` & NOAA Harmonics:** `{'open_network_note': 'could not broadcast input array from shape (470,) into shape (440,)'}`.
   - **Columbia Bar Waves (`NDBC 46029 -> 46243`):** `{'n_hours': 336, 'mean_obs_hs_m': 3.173, 'raw_offshore_buoy_rmse_m': 0.5577, 'nocurrent_shoaling_rmse_m': 0.5487, 'final_sturgeon_surfacejet_wave_rmse_m': 0.6798}`.
3. **Rhine-Meuse / Rotterdam (`rhine-meuse`, `2026-11-23` to `2026-12-07` live RWS + KNMI):**
   - **Multi-Depth Chloride (`mg/L`) across all 5 RWS stations:** Final Sturgeon 3L (`PortSplitMinmod + Ri_g + tidally symmetric form drag + Botlek/Waalhaven harbours`) median RMSE **`626.5 mg/L`** (block-4 `659.0 mg/L`, windy `416.0 mg/L`, Willmott `0.469`, Kinderdijk `-5 m` median `[71, 107] mg/L`) vs 1D well-mixed baseline **`556.5 mg/L`** (block-4 `589.0 mg/L`, Willmott `0.477`).

## New in 1.3.0 since 1.2.0

- **Tidally symmetric map-derived strait form drag, `Ri_g` vertical braking, and inverted Stamukhi surface keels** (`crates/fdmr-math/src/layered.rs`, `#179`, `#274`, `#293`): optional `set_geometry_form_drag`, `set_ri_damping`, `set_face_surface_keel`, and `set_min_substep` preserve 100% bitwise default parity (`transport_baseline_identity`) while capturing two-sill Bosporus counter-exchange (`19,579 / 11,277 m³/s` vs `Jarosz 2011` `16,000–21,500 / 8,000–12,000 m³/s`), Rotterdam multi-depth salt-wedge stratification, and under-ice Stamukhi freshwater impoundment.
- **Beltaos Froude riffle ice-bridging gate** (`crates/fdmr-math/src/ice.rs`, `#273`): `froude_ice_bridging_factor` (`Fr_crit = 0.285`) preserves free-flowing winter river stage gains (`-65.3%` Yellowstone, `-31.7%` Aroostook, `-15.6%` St. John) while cutting steep-riffle over-bridging harm (`-33.7%` Piscataquis).
- **Compiled Rust 250-m spatial-grid shoreline ESI plume kernel & Berger-Colella `LTS v2` benchmark** (`crates/fdmr-py/src/lib.rs`, `#261`, `#237`, `#201`): `247.5×` parcel-shoreline speedup (`11.17M` parcel-steps/s across `2,053` `shoreline_esi.json` segments) and `5.89×` `M=8` local time-stepping speedup (`3.6e-16` water mass drift).
- **Complete 41-Campaign Official Lab Notebook (`E1` + `C1–C40`)** (`docs/lab-notebook/entries/`, `ui/public/lab-notebook/`): adds Wave 3 & Wave 4 completed records (`C21–C40`), including zero-core-contamination `BioSideCar` photoperiod/scour/timing/NOAA-CPC-ENSO validation (`C23, C33, C40`), decoupled mudflat wetting/drying storage across 4 estuaries (`C29, C38`), elevation-zoned canyon/Amazon/overbank terrain profiles vs blind AI (`C39`), 32-core Digital Twin blind historical attribution (`C27, C32`), seamless Days 1–14 HEFS + `#267` Csanady forecasts (`C25`), and the `C34` Last-14-Days All-Published-Regions Bakeoff.

## Licence

The software is GPL-3.0-or-later, the written content is CC BY 4.0, and data keep their own terms ([references](https://github.com/TripoFisch/FischerDeltaModelReturns/blob/v1.3.0/docs/references.md)).
