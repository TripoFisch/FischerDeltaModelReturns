# Campaign C5: Franks Tract 2D CSTARS SAV Drag & Isolated `BioSideCar` Season/Month/Lunar Multi-Clock

## Architectural Separation Verified
- **Tested commit:** `2d1a035220d6eaa04145ea98205ef0b164f0bf61`
- **Core Solver Isolation:** `core_solver_biology_contamination = false`. `SaintVenant` and `shallow2d` (`Flooded`) accepted **only** pure physical numbers (`drag_per_m`, `cover_0_to_1`, `manning_n`). All species envelopes, UC Davis CSTARS spatial cover (`regions/sf-bay-delta/vegetation/franks_tract.json`), calendar season/month, `29.53-d` lunar phase, `14.77-d` spring-neap beat, and fast triggers ran strictly inside `BioSideCar`.
- **CPU Overhead Audit (`1,359` wet `100 m` 2D cells, `13.59 km2`):** `0.0641 s` for 7 daily slow-clock structural ticks + 28 (6-hourly) fast-clock evaluations vs. `28.425 s` for 2D `shallow2d` hydrodynamics (**`0.225%` overhead**, `4.4x` below the `1%` budget).

## Suite C5-A: Coupled 1D-2D Franks Tract Circulation Across 7 Channels (`Days 2..7` after 48-h Spin-Up)

| Arm | `BioSideCar` State | Effective Mean Drag (`1/m`) | `FAL` Net (`m3/s`) | `OSJ` Export Net (`m3/s`) | `ORQ` Quimby Net (`m3/s`) | `West Margin` Net (`m3/s`) | Flushing `tau` (d) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Bare Bed (Zero Biology) | `0.0000` | `0.00000` | `+317.55` | `+295.40` | `-117.70` | `+77.90` | `0.469` |
| Winter Dormant (`Jan 15`) | `0.0944` | `0.00424` | `+243.78` | `+271.51` | `-170.81` | `+101.10` | `0.490` |
| **Summer CSTARS Spatial (`Jul 24`)** | **`0.8713`** | **`0.03909`** | **`+166.53` (`-47.6%`)** | **`+217.16` (`-26.5%`)** | **`-198.50` (`+68.6%`)** | **`+119.36` (`+53.2%`)** | **`0.542` (`+15.6%`)** |
| Uniform Scalar Manning (`n + 0.025`, no spatial map) | n/a | uniform | `+193.63` | `+230.12` | `-179.05` | `+113.66` | `0.526` |

## Suite C5-B: Season, Month, Lunar Cycle (`14.77-d` Spring-Neap & `29.53-d` STST), and Flow-Relative Fast Clocks
1. **Lunar Spring-Neap Clarity Window (`365-day` SAV emergence at identical annual-mean background SSC):**
   - Lunar-coupled `BioSideCar` swings April bed light from `1.04%` (spring resuspension) to **`16.41%` (neap settling)**, crossing the `11%` benthic threshold to reach `50%` biomass on **Day `233`** (`June 1` state `0.1152`, peak `0.620`), whereas lunar-blind mean-SSC forcing stays light-starved (`June 1` state `0.0119`, never reaching `50%` biomass; **`-132 days` emergence shift**).
2. **Lunar + Seasonal Selective Tidal Stream Transport (`5,000` parcels over 30-day March migration window):**
   - Passive neutral parcels wash **`-286.15 km`** seaward (`0.0%` estuary retention); lunar-nocturnal STST (`march_score = 1.0` vs `august = 0.3`) retains **`100.0%`** inside the estuary (`+75.72 km` net up-estuary transport).
3. **Flow-Relative Fast Clocks:**
   - **Diurnal `MobileDisturber` (Water Buffalo `12:00-17:00`):** `delta_n = 0.055`, `blockage = 32%`, `+190.0 mg/L` hoof turbidity pulse, afternoon backwater stage rise, and dusk exit release wave.
   - **Flash-Flood Scour (`36 h` at `U = 1.65 m/s`):** Strips `0.90 -> 0.0041` (`99.5%` removal) of floating canopy mats.
   - **`Lazy Manager` Herbicide vs. Mechanical Clearing:** Chemical spray after 14 choked days injects **`7.96 mg/L` acute BOD** (`DO` drops from `7.84` to `5.58 mg/L` in aerated flow vs `7.84 mg/L` under mechanical harvesting).
