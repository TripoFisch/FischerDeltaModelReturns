# Sturgeon 1.3.0 — Release Notes & The 14-Day All-Published-Regions Bakeoff

Sturgeon **1.3.0** (`v1.3.0`, commit `99634e0f02f2f0bf7826b99aac84d6981d0d2297`) is the tagged **14-Day All-Published-Regions Bakeoff Release**, permanently pairing the frozen Rust physics engine with the 41-campaign Official Lab Notebook (`E1` + `C1–C40`) and the reproducible 14-day reality and competing-models benchmark (`2026-11-24` to `2026-12-08 UTC`) across all three live published regions.

**Live maps & public pages:** [Sturgeon Home](https://tripofisch.com/sturgeon/) · [San Francisco Bay-Delta](https://tripofisch.com/sturgeon/bay-delta/) · [Columbia River](https://tripofisch.com/sturgeon/columbia/) · [Rhine-Meuse](https://tripofisch.com/sturgeon/rhine-meuse/) · [Public Release Notes](https://tripofisch.com/sturgeon/release-notes/) · [Official Lab Notebook](https://tripofisch.com/sturgeon/lab-notebook/)

---

## 1. Tied 14-Day Bakeoff Math & Data (`C34`, `v1.3.0`)

- **Immutable Git tag & commit:** `v1.3.0` (`99634e0f02f2f0bf7826b99aac84d6981d0d2297`)
- **Bakeoff window:** `2026-11-24T00:00:00Z` to `2026-12-08T00:00:00Z` (`14.0 days`; `2026-11-23` to `2026-12-07` for complete daily Rijkswaterstaat telemetry on `rhine-meuse`)
- **Canonical Lab Notebook pages:** [`grand-last14days-all-published-regions-c34-20261208`](https://tripofisch.com/sturgeon/lab-notebook/grand-last14days-all-published-regions-c34-20261208.html) and [`bakeoff-14day-postmortem-and-wave5-remediation-20261209`](https://tripofisch.com/sturgeon/lab-notebook/bakeoff-14day-postmortem-and-wave5-remediation-20261209.html)
- **Committed data & runner receipts:** `tools/validation/grand_last14days_all_published_regions_c34_20261208/` and `tools/validation/wave5_bakeoff_remediation_20261209/`
- **Frozen Rust solver SHA-256 fingerprints (`crates/fdmr-math` & `crates/fdmr-py` at `v1.3.0`):**
  - `crates/fdmr-math/src/layered.rs`: `b41b2df2ebf086a465b7997a2987f1cdc88e79f5463288c822504a120549a88e`
  - `crates/fdmr-math/src/ice.rs`: `c2ca85f7b9cc346756cab6ecaf8bd8a7b3f340a7071c16cc1a429448273e12e9`
  - `crates/fdmr-py/src/lib.rs`: `d4cfc6e6ab805f0a2e4520c8037908f428b2cde80da133971c006ae00f7c476a`

---

## 2. What Is Going On in the Water — Feature by Feature, in Plain English

Live public forecasts continue to use their stable operational carriers by default (such as DWR's DSM2 in the Delta and NOAA's SFBOFS/WCOFS meshes in the Bay and coast) until a new physics block beats them cleanly across wet, dry, and windy seasons. Here is what the `1.3.0` engine models at each kind of water feature and why:

1. **Rivers, steep canyons, and wide jungle or valley floodplains (`C39`, `#295`):**
   - A flood wave travels 1.5–1.7x faster down a river than the actual water carrying mud or a dissolved chemical spill, so wave speed and water speed are solved separately.
   - During extreme or unusual floods, what sits *beside and above* the normal riverbank changes the physics completely. In a **deep, steep canyon**, the river never reaches a flat floodplain — rising water climbs boulder slopes and tree trunks that rarely get wet (on a `+10 m` rise in a `38 deg` gorge, top width grows only `+18.2%`, rough walls slow core speed by `-27.1%`, and bank-to-center velocity shear stretches a spill cloud `4.62x` faster). On a **broad valley or tropical forest floodplain** (such as California's Yolo Bypass or an Amazon *várzea* flood), width expands `12.0x`, damping flood-wave speed by `-91.6%` and trapping `67.9%` of suspended silt on the floodplain.
   - Tested blind on the top 10% extreme Sacramento River floods (`>= P90`) across `942` real USGS days after training only on ordinary flows (`< P75`), reading mapped hillside and floodplain profiles cut extreme-flood water-level error by **`-34.0%` against a blind data-only AI** (`1.381 m` vs. `2.092 m` RMSE; worst peak error `1.847 m` vs. `5.795 m`).
2. **Cold-winter rivers, floating ice roofs, and grounded coastal ice keels (`C21, C22, C32`, `#273–#275`):**
   - When a river freezes over, flowing water rubs against both the riverbed below and a rough floating ice ceiling above while 90% of the ice thickness displaces liquid room underneath. Modeling that floating roof cut 2024 winter freeze-up stage error by **`-82.0%`** on the Yellowstone River (`0.651 -> 0.117 m`) and **`-79.5%`** on Maine's Aroostook River (`0.721 -> 0.148 m`) with zero air-temperature inputs (`C32`), while Beltaos's Froude speed gate (`Fr < 0.285`, `C21`) keeps fast steep rapids from falsely freezing shut (`-33.7%` Piscataquis error).
   - Offshore on polar shelves, grounded ice ridges (*stamukhi* keels hanging `5.5 m` down from the surface) act like upside-down dams, impounding an `11.7-m`-deep freshwater lake under the ice all the way back to the river mouth (`C22`).
3. **Branching tidal deltas and parallel Digital Twin diagnosis (`C1, C27, C32, C44`, `#201, #223`):**
   - Ocean tides push flat delta channels uphill twice a day across looping sloughs, gates, and pumps. Our 1D Preissmann network solver runs live every hour on the Rhine-Meuse and the Columbia River — carrying the Rhine-Meuse's roughness (`manning = 0.026`) directly onto the Columbia with **zero parameters fitted to the Columbia**.
   - Parallel 32-core Digital Twin runs (`C32, C44`) detect winter river ice jams blind, track unmeasured Yolo Bypass spills (exposing where intervening American River and Sacramento Weir inflows must be closed), and show honestly why daily-averaged salinity gauges cannot separate a rock drought barrier from agricultural return drains without 15-minute tidal velocity swings.
4. **Narrow straits through bays — Golden Gate, Carquinez, and Istanbul's Bosporus (`C22, C36, C37, C41`, `#179, #293`):**
   - Heavy ocean water creeps landward along the bottom of deep straits while lighter river water rides out on top. A single well-mixed 1D layer misses that bottom salt wedge completely.
   - To avoid overtuning strait equations to the Golden Gate, we tested the exact same 3-layer solver across **Istanbul's Bosporus** — a two-sill strait where fresher Black Sea water flows south over a salty Mediterranean undercurrent flowing north. Because tides reverse twice a day in estuaries, headland S-bend and throat-squeeze drag (`set_geometry_form_drag`) must be **100% tidally symmetric** so it never acts like a one-way tidal salt pump. With zero tuned constants, symmetric map drag reproduced measured Bosporus upper outflow (`19,579 m³/s` vs. `16,000–21,500 m³/s` measured) and lower undercurrent (`11,277 m³/s` vs. `8,000–12,000 m³/s`, South Sill interface `-16.54 m`, `C37`), while cutting Rotterdam drought chloride RMSE by `-34.1%` vs. 1D (`1,312` vs. `1,991 mg/L`, `C22`).
5. **Shallow bays, exposed vs. submerged mudflats, solar heat, and wind mixing (`C29, C30, C38, C42`, `#296, #297`):**
   - An intertidal mudflat exposed to air at low tide behaves completely differently from one covered by 20 cm of water: water and salt exchange with the channel shuts off, settled mud consolidates, floating oil strands on the bed, shorebird/bivalve habitat flips state, and sunlight bakes the exposed dark sediment (`C38`).
   - Coupling an SI bulk air-water heat budget (solar shortwave, sky longwave, wind evaporation, conduction) with elevation-banded mudflat submergence cut 14-day Benicia water-temperature RMSE by **`-31.5%`** (`0.956 -> 0.655 °C`, `C34`) and cut late-summer Suisun heatwave warm bias more than in half (`+0.275 -> +0.130 °C`, `C42`).
6. **Offshore subsurface currents and river-mouth bar waves (`C3, C31, C45`, `#263, #298`):**
   - Wind drives the top meter of ocean water (sampled by HF radar and ridden by floating oil) differently from subsurface shelf water 15–50 m down (`C31`).
   - Over shallow river-mouth sandbars (Clatsop Spit and the San Francisco Bar), ocean swell shoals and breaks (`H_s <= 0.55 d`, `-25.8%` blind 709-hour Clatsop Spit RMSE in `C3`), while outgoing ebb jets fan out sideways and decay by bottom friction as they travel seaward from the throat (`C45`).
7. **The strictly separated Biology Side-Car ("the biocar", `C5, C23, C33, C40`, `#276, #288, #294`):**
   - Core flow, transport, sediment, and fate solvers (`crates/fdmr-math`) contain **zero** species names, weed rules, months, lunar phases, or climate indices.
   - All seasonal day-length growth/die-back, 14.77-day lunar spring-neap clarity and larval vertical swimming clocks, two-way riverbed flood-scour recovery hysteresis (where a high-shear flood blows the bottom clean, helping gravel spawners afterward while stripping rooted weeds for weeks), wrong-timed flood penalties, and background NOAA CPC El Niño / La Niña regimes live exclusively in `BioSideCar` (`crates/fdmr-math/src/biology.rs`, `python/fdmr_plugins/biology`, `contract/x-biology.toml`), passing only plain physical numbers (`delta_manning_n`, `delta_critical_shear_pa`, `vertical_migration_m_s`, `benthic_do_demand_mg_l_day`) to the water blocks.

---

## 3. The 14-Day Bakeoff Report (`Nov 24 – Dec 8, 2026`): Where We Did Well — and WHY

| Region & Water Feature | Measured Reality / Competing Operational Model | Frozen `v1.3.0` (`C34`) / Wave 5 Verified Result | Why Physically |
| --- | --- | --- | --- |
| **SF Bay-Delta · Benicia Strait Salinity** (`USGS 11455780`, `n = 3,638` 15-min pts) | 1D constant-dispersion RMSE **`10,976.1 uS/cm`** (`-10,193 uS/cm` fresh bias) | `v1.3.0` 3L: **`9,175.8 uS/cm` (`-16.4%`)**; Wave 5 `C41` throat-only drag + mudflats: **`5,570.2 uS/cm` (`-49.3%` vs. 1D**, daily MAE `3,430.5 uS/cm`) | Heavy ocean salt creeps landward along the `-24 m` Carquinez bed underneath fresh river outflow; 1D depth-averaging misses the bottom salt wedge completely. |
| **SF Bay-Delta · Shallow-Bay & Strait Water Temp** (`USGS 11455780`) | Unheated advection RMSE **`0.956 °C`** | `v1.3.0` 2L + flats + SI air-water heat + wind mixing: **`0.655 °C` (`-31.5%`)** | Shallow San Pablo and Suisun flats exchange solar radiation, longwave sky cooling, and wind evaporation far faster than deep channel inflow alone. |
| **SF Bay-Delta · Western Delta Reversing Tidal Flows** (`USGS 11455420`, `11337190`) | 1D tidal-flow correlation `r = 0.649` (Rio Vista), `r = 0.797` (Jersey Pt) | `v1.3.0` 3L + shallows + 18-branch Delta: **`r = 0.670`** (Rio Vista), **`r = 0.821`** (Jersey Pt) | Baroclinic strait exchange and off-channel tidal storage improve tidal prism timing entering the Sacramento-San Joaquin confluence. |
| **Columbia River · Estuary Water Levels** (`Astoria 9439040` & `St Helens 9439201`, `n = 3,361` pts, `C46`) | Live NOAA 3D **SSCOFS** **`0.1448 m`** (Astoria) / `0.1563 m` (St Helens); NOAA Harmonics `0.1976 m` / `0.2003 m`; legacy `n = 0.038` `0.1901 m` / `0.3164 m` | Zero-Columbia-fitted Sturgeon `n = 0.026`: **`0.1040 m` at Astoria (`-28.2%` vs. live 3D SSCOFS**, `-47.4%` vs. Harmonics) and **`0.2078 m` at St Helens (`-34.3%` vs. legacy)** | NOAA CUDEM surveyed cross-sections plus the Rhine-Meuse's sand-bed roughness (`0.026`, zero local tuning) propagate the macrotidal Columbia wave accurately. |
| **Rhine-Meuse · Kinderdijk Drinking-Water Limit & Drought Wedge** (`RWS + KNMI`) | Measured Kinderdijk `-5 m` median **`71 mg/L`**; 1D drought RMSE `1,991 mg/L` | `v1.3.0` 3L Kinderdijk median **`107 mg/L`** (1D `108 mg/L`); blind drought `C22` 3L RMSE **`1,312 mg/L` (`-34.1%` vs. 1D)** | Richardson-braked 3-layer exchange + Botlek/Waalhaven harbour side-pockets hold deep harbour salt wedges in drought while flushing fresh in winter. |

---

## 4. Where We Failed or Fell Short in `v1.3.0` — and WHY

1. **San Francisco Bay Water Levels vs. Live 3D NOAA `SFBOFS` (`0.1107 m` at Richmond and `0.3861 m` at Port Chicago vs. `SFBOFS` `0.0581 m` and `0.0723 m`):**
   - *Why we failed:* Our experimental 1-corridor Golden Gate-to-Delta setup omitted the entire **`450 km²` South San Francisco Bay** Helmholtz tidal basin and lumped `6.8-km`-wide San Pablo Bay and `5.2-km`-wide Suisun Bay into 1D momentum cells where width jumps created artificial form drag.
2. **San Francisco Bar & Columbia Bar Wave Heights (`1.5217 m` vs. `0.4281 m` no-current on SF Bar; `0.6798 m` vs. `0.5487 m` on Columbia Bar):**
   - *Why we failed:* Wave 5 (`C45`) uncovered two exact root causes:
     1. Differentiating raw NOAA 6-minute tide timestamps containing irregular/duplicate intervals via `np.gradient` produced `NaN`, and Python's `max(0.48, NaN)` silently evaluates to `0.48` — locking peak ebb wave steepening (`1.443x`) onto every single wave for 14 straight days.
     2. The San Francisco Bar buoy (`NDBC 46237`) sits **`10.2 km` seaward** of the `1.65-km` Golden Gate throat, where the outgoing ebb jet has already fanned out sideways from `1.35 m/s` down to `0.243 m/s`.
3. **Wet-Winter Rotterdam 3-Layer Stratification & Coupling Speed (`626.5 mg/L` vs. 1D `556.5 mg/L`, Lekhaven `p95` stratification `0 mg/L` vs. `1,113 mg/L` measured, and `14–24 min` runtime):**
   - *Why we failed:* Initializing interior 3-layer interfaces at `[-1e4, -1e4]` (`-10,000 m`) put 100% of initial water into Layer 0 and `0.0 m²` into Layers 1 and 2; during late-November high winter Rhine discharge, strong surface outflow kept the bottom two layers pinched shut at Lekhaven (`21 km` inland). Meanwhile, unaccelerated scalar Picard port coupling ran `18–30` full 3-layer evaluations per 300-s step.
4. **Two Data-Harness Gaps in `C34`:**
   - California CDEC stations (`MAL`, `JER`) were queried with hourly code `dur_code="H"` instead of 15-minute event code `"E"`, returning `n = 0`, and `C34`'s Columbia `open_network` wrapper hit a `470 vs. 440` point-buffer slice mismatch (fixed in `C46`).

---

## 5. What We Are Doing About It — Wave 5 Remediation (`C41–C47`) & Roadmap

Wave 5 experiments (`C41–C47`) kicked off immediately on our active 32-core RunPod and are tracked for production promotion in issues `#294–#300`:

- **Bar waves fixed (`C45` -> `#298`):** Uniform monotonic tide resampling + zero-fit Albertson frictional plane-jet spreading (`1.35 -> 0.243 m/s` at `10.2 km` SF Bar; `1.55 -> 0.809 m/s` at Columbia Bar) cut 14-day **SF Bar wave RMSE by `-71.7%` (`1.5217 -> 0.4301 m`)** and **Columbia Bar RMSE by `-16.8%` (`0.6798 -> 0.5657 m`)**.
- **Central-Bay South-Bay resonator + throat-only strait drag (`C41, C46, C47` -> `#299, #300`):** Connecting the `450 km²` South SF Bay branch at its real **Central Bay (`node 0`, Presidio)** junction (rather than choking it inland of Richmond as in `C41`) with wetting/drying North Bay mudflats dropped 14-day **Richmond stage RMSE to `0.0394 m` (`0.0 min` phase lag — beating live 3D NOAA `SFBOFS` `0.0581 m` by `-32.2%`)** and cut **Port Chicago stage RMSE by `-51.7%` (`0.3861 -> 0.1864 m`)**, while throat-only form drag + hypsometric mudflats slashed **Benicia Strait salinity RMSE to `5,570.2 uS/cm` (`-49.3%` vs. 1D)**. `C47` is actively testing a 4-segment converging South Bay funnel to capture Redwood City's `1.358x` quarter-wave tidal amplification.
- **Tide-gated mudflat exposure heat & satellite mudflat sensing (`C42` -> `#296, #297`):** Submergence-gated 5-band mudflat heating cut September heatwave Mallard warm bias more than in half (`+0.275 -> +0.130 °C`, RMSE `0.410 °C`) while cutting Jersey Point temperature RMSE by `-38.6%` (`2.264 -> 1.391 °C`).
- **Safeguarded Vector Anderson `AA(m=4)` 3L coupling & unpinched winter pycnoclines (`C43` -> `#299`):** Multi-port Vector Anderson coupling (`<= 4` iterations/step) + finite initial layer interfaces (`[-3.5, -6.75 m]`) target hourly production runtime and wet-winter Rotterdam stratification.
- **Expanded `BioSideCar` ecology (`#294`):** Adding benthic bivalve filtration and contaminant depuration half-lives, marsh/SAV biofiltration, two-way post-scour gravel/weed hysteresis, NOAA CPC ENSO background regimes, and plain-English fish-activity advisories strictly outside `fdmr-math`.

## Licence

The software is GPL-3.0-or-later, the written content is CC BY 4.0, and data keep their own terms ([references](references.md)).
