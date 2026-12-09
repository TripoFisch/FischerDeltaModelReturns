# Sturgeon 1.4.0 — Release Notes, Kernel Repairs & The 14-Day Multi-Climate All-Regions Bakeoff

Sturgeon **1.4.0** (`v1.4.0`) is the tagged **Post-Review Kernel Repair & Multi-Climate All-Shipping-Regions Bakeoff Release**, rolling up 42 post-`v1.3.0` diagnostics, mathematical audits, and cross-climate holdouts (`C41–C82`; **49 Official Lab Notebook entries covering 83 total campaigns `E1` + `C1–C82`**) while preserving Release **[`v1.3.0`](release-1.3.md)** permanently immutable at commit `99634e0f02f2f0bf7826b99aac84d6981d0d2297`.

**Live maps & public pages:** [Sturgeon Home](https://tripofisch.com/sturgeon/) · [San Francisco Bay-Delta](https://tripofisch.com/sturgeon/bay-delta/) · [Columbia River](https://tripofisch.com/sturgeon/columbia/) · [Rhine-Meuse](https://tripofisch.com/sturgeon/rhine-meuse/) · [Public Release Notes](https://tripofisch.com/sturgeon/release-notes/) · [Official Lab Notebook](https://tripofisch.com/sturgeon/lab-notebook/)

---

## 1. Tied 14-Day Bakeoff Math & Data (`C82`, `v1.4.0` vs Immutable `v1.3.0`)

- **Baseline tag preserved untouched:** `v1.3.0` (`99634e0f02f2f0bf7826b99aac84d6981d0d2297`, [`docs/release-1.3.md`](release-1.3.md))
- **Bakeoff window:** `2026-11-24T00:00:00Z` to `2026-12-08T00:00:00Z` (`14.0 days`; `2026-11-23` to `2026-12-07` complete UTC daily Rijkswaterstaat fortnight on `rhine-meuse`), paired with **8 out-of-sample multi-year climate & lunar spring/neap holdouts** (`Sep 2022` & `Oct 2022` severe droughts, `Jun 2023` snowmelt, `Jul 2023` perigean king tide, `Aug 2023` heatwave, `Jan 2024` king-tide storm, `Feb 2024` atmospheric-river flood, `Sep 2026` low-flow, and `Nov 13, 2026` North Sea storm)
- **Canonical Lab Notebook pages:**
  - [`grand-frozen-v140-last14days-all-shipping-regions-bakeoff-c82-20261209`](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v140-last14days-all-shipping-regions-bakeoff-c82-20261209.html) (`#49`)
  - [`multiclimate-lunar-dam-thermal-mudflat-floodplain-biosidecar-c76-c81-20261209`](https://tripofisch.com/sturgeon/lab-notebook/multiclimate-lunar-dam-thermal-mudflat-floodplain-biosidecar-c76-c81-20261209.html) (`#48`)
  - [`sill-aperture-kernel-repair-200m-parity-and-bosphorus-c70-c75-20261209`](https://tripofisch.com/sturgeon/lab-notebook/sill-aperture-kernel-repair-200m-parity-and-bosphorus-c70-c75-20261209.html) (`#47`)
  - [`out-of-sample-drought-storm-holdouts-and-two-depth-diagnostics-c68-c69-20261209`](https://tripofisch.com/sturgeon/lab-notebook/out-of-sample-drought-storm-holdouts-and-two-depth-diagnostics-c68-c69-20261209.html) (`#46`)
  - [`math-review-kernel-fixes-and-unconfounded-attribution-c61-c67-20261209`](https://tripofisch.com/sturgeon/lab-notebook/math-review-kernel-fixes-and-unconfounded-attribution-c61-c67-20261209.html) (`#45`)
- **Committed receipts:** `tools/validation/v140_grand_14day_multiclimate_bakeoff_20261209/evidence/` and `tools/validation/wave10_to_wave13_math_review_and_holdouts_20261209/evidence/`
- **Frozen `v1.4.0` SHA-256 kernel fingerprints (`C82`):**
  - `crates/fdmr-math/src/layered.rs`: `e667afc40cc8d3df6c605aa27c3c4a9c22e10241ed2f6e24329eaff101847602`
  - `crates/fdmr-math/src/waves.rs`: `1eae14dfe1777938d450f3efcae0691ccdd6d9ce1a9f843fb00a7d411e232cf3`
  - `crates/fdmr-math/src/biology.rs`: `1f5a866b7910891cd9029fb9277b64408b5313b4831c9ccfc58bfcc6da74cde6`
  - `crates/fdmr-math/src/ice.rs`: `c2ca85f7b9cc346756cab6ecaf8bd8a7b3f340a7071c16cc1a429448273e12e9`
  - `crates/fdmr-py/src/lib.rs`: `b7b792216b10a10ef9737e3b67d57323187daa142b11e7cff46d6b72759535f2`
  - `python/fdmr_plugins/transport/shoal.py`: `19455cc385dad6681e64b42855cba9136e57fd6dfd27b9e5e06421a247f3b7e8`

---

## 2. Six Foundational Physics & Numerical Repairs in `v1.4.0` (In Plain English)

Between `v1.3.0` (`C34`) and `v1.4.0` (`C82`), external mathematical peer review and targeted control-volume budgets uncovered six real physics and numerical defects — and fixing the underlying conservation laws improved accuracy across continents without site-specific curve fitting:

1. **Smooth above-sill overflow (`Block::layer_aperture_above` in `layered.rs`, `C71–C75`):**
   - *What was wrong:* Where a deep scour pocket (`-27.5 m` in Carquinez Strait or `-96 m` in Istanbul's Bosphorus) meets a shallower bedrock sill (`-14 m` or `-32.5 m`), the solver waited until the dense bottom layer rose `1 cm` (`H_MIN`) above the sill crest to open the face — and the instant it opened, multiplied velocity by the *entire* deep pocket's cross-sectional area (including `13.5 m` of water trapped behind solid rock!) while evaluating hydrostatic pressure inside the sill wall. In a 2-cell test, `1.1 cm` of overlap caused an instant `1,225x` jump in salt flow (`18.37 m³/s`) and triggered a spurious `42,697 µS/cm` late-flood bottom salt spike at Benicia.
   - *The fix:* Momentum and discharge across any bed step now see strictly the water area standing *at or above* `z_sill = max(bed_L, bed_R)` (returning flat-bed columns bit-identically). Sill overflow now opens smoothly at `0.015 m³/s`, cuts Days 10–14 Carquinez flood bottom-salt import by **`99.986%` (`6.61M t -> 993.5 t`)** on unmodified bathymetry, cuts Rotterdam drought stratification error by `-150 mg/L`, and doubles Istanbul's Mediterranean lower undercurrent (`1,230 -> 2,436 m³/s`).
2. **Throat-gated symmetric strait form drag (`Block::set_form_drag_max_width`, `#299`, `C41, C81`):**
   - *What was wrong:* Applying headland S-bend and Borda-Carnot constriction drag to `2.4–6.8 km` wide bays damped tides and over-retained salt upstream.
   - *The fix:* Gating symmetric map form drag to physical strait throats (`width <= form_drag_max_width_m`, e.g. Golden Gate `1,650 m` and Carquinez `950–1,400 m`) preserves real headland energy loss in narrow straits while letting wide bays breathe freely — beating 1D salinity at Benicia (`7,937.8` vs `8,465.8 µS/cm`, daily MAE `-67.0%`) and across all four climates.
3. **Constancy-preserving harbour & shoal exchange + transient branched 1D Delta reach (`shoal.rs` & `shoal.py`, `C63–C68`):**
   - *What was wrong:* Transferring tidal-prism salt without co-evolving water volume created artificial salinity differences out of uniform water, while steady algebraic inland salt profiles lacked multi-day tidal flushing memory.
   - *The fix:* `step_shoal_capacitor` and `step_shoal_fill_drain` co-evolve water volume and salt mass with exact constancy (`< 10^-14` drift), while `TransientBranchedSalinity1D` (`K_baro = 0` inland of the layered block + `14%` Threemile Slough Sacramento-to-San-Joaquin crossover) cut 4-station inland Delta salinity RMSE by **`-20.0%`** in Nov 2026, **`-28.3%`** in the Sep 2022 drought, and **`-77.7%`** in the Feb 2024 flood.
4. **Per-layer signed ocean mouth boundaries + inland river-port partitioning (`C61, C65b, C70, C72, C79`):**
   - *What was wrong:* Rising sea level is not the same as bottom-layer inflow: dense ocean water flows *inward* along the bed during `27%` of falling-tide steps (`48.1%` of gross inward bottom salt transport!). Meanwhile, injecting fresh river water into the deep bottom layer at Rotterdam's inland ports artificially flushed out the salt wedge.
   - *The fix:* Gating ocean boundary salinity by each layer's own signed volume flux (`v_in > v_out`) and delivering river inflow above `-4.5 m` (`[-4.5, closed]`) with spun-up Botlek, Eemhaven, and Waalhaven harbours pushed Rotterdam 3-layer ahead of 1D SOBEK in the wet-winter bakeoff (`523.5` vs `556.5 mg/L`) and across all 4 seasonal/drought/storm holdouts.
5. **Zero-allocation `LayeredScratch` & verified `200 m` Anderson-vs-Picard trajectory parity (`C67a, C70`):**
   - Reusable scratch buffers (`LayeredScratch`) plus safeguarded Vector Anderson `AA(m=4)` cut `dx = 200 m` 14-day runtime nearly in half (`2,596 -> 1,325.5 s`) and `750 m` runtime to **`130–144 s` (`~10x` faster than `v1.3.0`)**, while matching Picard's hourly chloride trajectories at `200 m` to **`0.000 mg/L` RMSE at Lekhaven** (`0.002 mg/L` max abs across 336 hours) and **`0.160–0.171 mg/L` at Spijkenisse** — permanently retiring the `C18` (`834 mg/L`) convergence discrepancy. Also unified Richardson-braked water, salt, and momentum entrainment (`layered.rs`) and replaced 25-substep profile integration with a 6-step exact Newton-halving implicit solver.
6. **Dam-regulated tailwater thermal memory (`#301`), matched `U = 0` bar waves (`#298`), wave-current + ETM mud, and 3-region `BioSideCar` (`C66, C67b, C76–C80`):**
   - Routing measured Bonneville Dam tailwater temperature at Dodson (`USGS 453630122021400`) + Willamette confluence inflow (`14211720`) with exact `kPa` vapour-pressure surface heat flux to Longview (`NOAA 9440422`, 119 km) cut Columbia temperature RMSE by **`-81.8%` in Nov 2026 (`1.494 -> 0.272 °C`)** and **`-64.1%` in the Aug 2023 summer heatwave (`3.118 -> 1.118 °C`, `100%` `20 °C` salmonid barrier match)**.
   - Unconfounded wave-action testing (`C66, C80, C82`) proved monotonic tide resampling + shelf friction + time-varying depth (`U = 0`) beats 1D collinear Doppler steepening on 2D offshore ebb shoals (`0.3426 m` SF Bar, `0.4552 m` Columbia Bar, `0.2236 m` Jan 2024 SF Bar storm).
   - Combined Soulsby wave-current bed shear (`tau_cw`) + flood-tide Estuarine Turbidity Maximum (`ETM`) import + `BioSideCar` bivalve filtration (`bio_step_benthic_filter`) cut Mallard turbidity RMSE by **`-18.1%` (`-35.2%` Week 2) in Nov 2026** and **`-48.3%` (`11.504 -> 5.949 NTU`)** in the untouched Jan 2024 storm with `1.16e-15` mass closure, while keeping `tools/check_seams.py` at **`0 problems`**.

---

## 3. The 14-Day All-Shipping-Regions Bakeoff (`Nov 24 – Dec 8, 2026`, `C82`): `v1.4.0` vs `v1.3.0` vs Agency Models vs Reality

 Live public forecasts continue to use their operational carriers by default (DWR's DSM2 in the Delta; NOAA's SFBOFS/WCOFS meshes in the Bay and coast; Sturgeon's Preissmann solver live every hour on Rhine-Meuse and Columbia) until a candidate block wins across all seasons and gauges.

| Shipping Region & Physical Zone | Competing Agency / 1D Baseline | Immutable `v1.3.0` (`C34`) | Frozen `v1.4.0` (`C82`) | Multi-Climate & Lunar Spring/Neap Verification |
| --- | --- | --- | --- | --- |
| **SF Bay-Delta · SF Bar Waves** (`NDBC 46026 -> 46237`, `335 h`) | Raw Offshore Buoy **`0.4767 m`** | `1.5217 m` (`NaN` + unspread jet) | **`0.3426 m` (`-77.5%` vs `v1.3.0`, `-28.1%` vs buoy)** | Spring `0.3871 m` / Neap `0.2973 m`; Jan 2024 King-Tide Storm **`0.2236 m`** vs `0.3495 m` raw (`-36.0%`) |
| **SF Bay-Delta · Central & South Bay Tides** (`Richmond 9414863`, `Alameda 9414750`, `Redwood City 9414523`, `Port Chicago 9415144`) | Live 3D **NOAA SFBOFS** `0.0581 m` (Rich.), `0.0723 m` (Pt Chi.); Harmonics `0.0747`, `0.0979`, `0.1063`, `0.1037 m` | `0.1107 m` (Rich.), `0.3861 m` (Pt Chi.), no South Bay | **Richmond `0.0362 m` (`-37.7%` vs 3D SFBOFS!)**; **Alameda `0.0780 m` (`-20.3%` vs Harm.)**; RWC `0.2131 m`; Pt Chi. `0.2386 m` | Richmond Spring `0.0371` / Neap `0.0350 m`; Jul 2023 Perigean King Tide Alameda **`0.0713 m` (`-60.3%`)** |
| **SF Bay-Delta · 5-Station 15-min Salinity & Flows** (`Benicia 71 ft`, `MAL`, `ANH`, `JER`, `EMM`; `Rio Vista` & `Jersey` flows) | DSM2-style 1D: **5-stn `3,280.1 uS/cm`**, 4-inland `1,983.7`, Benicia `8,465.8` (daily MAE `7,438.7`), flow `r = 0.649 / 0.797` | 5-stn `8,871.1 uS/cm`, Benicia `12,407.0`, flow `r = 0.670 / 0.821` | **5-stn `2,856.5 uS/cm` (`-67.8%` vs `v1.3.0`, `-12.9%` vs 1D)**; **4-inland `1,586.2` (`-20.0%`)**; **Benicia `7,937.8` (daily MAE `2,452.6`, `-67.0%`)**; **EMM `634.5`**; flow **`r = 0.678 / 0.825`** | Beats 1D across **Sep 2022 Drought** (`3,064.7 vs 4,121.8`, `-25.6%`), **Jun 2023 Snowmelt** (`1,844.0–2,520.1 vs 5,059.5`, `-50% to -64%`), & **Feb 2024 Flood** 4-inland (`329.5 vs 1,379.2`, `-76.1%`) |
| **SF Bay-Delta · Shallow-Bay Heat & Mud Turbidity** (`Benicia`, `Redwood City`, `Mallard`) | Unheated advection `0.783–0.956 °C`; current-only mud `9.338 NTU` | Benicia temp `0.655 °C` (`-31.5%`) | Benicia **`0.655–0.692 °C`**; Redwood City **`0.455–0.578 °C`**; Mallard mud **`7.648 NTU` (`-35.2%` Wk 2)** | Jan 2024 storm mud **`5.949 vs 11.504 NTU` (`-48.3%`)**; Feb 2024 storm `r: 0.453 -> 0.649`; `1.000` dry-mud thermal skin-jump match |
| **Columbia River · Estuary Water Levels** (`Astoria 9439040` + 3 upriver gauges, zero local fit `n = 0.026`) | Live 3D **NOAA SSCOFS `0.1448 m`** (Astoria), `0.1383–0.1563 m` upriver; Harmonics `0.1976 m`; legacy `n = 0.038` `0.1901 m` | Harness slice error (`470 vs 440`) | **Astoria `0.1040 m` (`-28.2%` vs 3D SSCOFS, `-47.4%` vs Harm.)**; St Helens **`0.2078 m` (`-34.3%` vs legacy)** | Astoria Spring `0.1069` / Neap `0.1013 m`; **Jan 2024 Storm `0.1320 m`** (`-21.2%` vs Harm. `0.1676 m`); **Aug 2023 `0.1030 m`**; beats legacy in **12/12** gauge-climates |
| **Columbia River · Columbia Bar Waves** (`NDBC 46029 -> 46243`, `336 h`) | Raw Offshore Buoy **`0.5577 m`** | `0.6798 m` | **`0.4552 m` (`-33.0%` vs `v1.3.0`, `-18.4%` vs buoy)** | Spring `0.5126` / Neap `0.3974 m`; **Jan 2024 `7.66 m` Mega-Storm** (`46050 -> 46243`): **`0.4899 vs 0.8462 m` (`-42.1%`)** |
| **Columbia River · Dam Tailwater Temperature** (`Dodson -> Longview`, `119 km`, `#301`) | Local air-equilibrium proxy **`1.494 °C`** (Nov), **`3.118 °C`** (Aug heatwave) | Not coupled | **Nov 2026: `0.272 °C` (`-81.8%`, bias `-0.093 °C`)** | **Aug 2023 Heatwave: `1.118 °C` (`-64.1%`**, `0.691 °C` pure advection, **`100%` `20 °C` salmonid barrier match**) |
| **Rhine-Meuse · 5-Station Multi-Depth Chloride & Runtime** (`RWS + KNMI`, `2026-11-23 .. 12-07`) | SOBEK-style 1D **`556.5 mg/L`** (windy `365.0`, Willmott `0.477`, `0` strat.) | `626.5 mg/L` (windy `416.0`, `0` strat., `14–24 min`) | **`523.5 mg/L` (`510.5` Pareto; beats 1D `-5.9%` & `v1.3.0` `-16.4%`)**; **windy `340.0`**; **Willmott `0.541`**; **`143.8 s` (`~10x` faster)** | Restores Lekhaven contrast (`473.1 vs 295.6 mg/L` obs; deep `-7 m` Spring `513.3` / Neap `681.3`); **Oct 2022 Drought `860.0 mg/L`**; **Sep 2026 `1,377.5`**; **Nov 13 Storm `1,273.5`**; `200 m` AA-Picard parity `0.000–0.171 mg/L` |

---

## 4. Where Gaps Still Remain in `v1.4.0` — and WHY (Honest Scientific Ledger)

1. **3D Unstructured Meshes Still Beat Reduced 1D Branches Inside Complex Upper Embayments:**
   - Even though `v1.4.0` beat live 3D `SFBOFS` at Richmond (`0.0362 vs 0.0581 m`) and live 3D `SSCOFS` at Astoria (`0.1040 vs 0.1448 m`), 3D `SFBOFS` still wins at Port Chicago (`0.0723 vs 0.1864–0.2386 m`), NOAA Harmonics wins at the southern tip of Redwood City (`0.1063 vs 0.2131 m`), and 3D `SSCOFS` wins upriver at Wauna/Longview/St Helens (`0.1383–0.1563 m` vs uniform unfitted `n = 0.026` `0.2078–0.3664 m`, where sand-wave bedforms roughen spatially upstream of Astoria). That is precisely why NOAA `SFBOFS` remains the live Bay carrier while reduced networks handle fast multi-region routing and what-ifs.
2. **Mallard `M2` Tidal-Discharge Phase Lag (`~109.6 deg`):**
   - `TransientBranchedSalinity1D` eliminated inland mean bias (`-26.6 uS/cm` at Mallard in `C64`, cutting daily MAE below 1D to `1,974 uS/cm`), revealing that almost all remaining quarter-hour Mallard RMSE (`3,341 uS/cm`) comes from an `M2` tidal phase offset when estimating oscillatory discharge from `d(eta)/dt` instead of full coupled channel momentum (`C67c`).
3. **Convex First-Flush Watershed Sediment Supply in Extreme Atmospheric Rivers (`> 1,500 m³/s`):**
   - Combined wave-current shear + ETM import cut moderate-storm turbidity RMSE by `-48.3%` (Jan 2024, `5.949 NTU`), but during the massive Feb 2024 atmospheric river (`35.1 NTU` mean), `81.8%` of residual MSE came from linear river SSC rating curves under-predicting rising-limb watershed washload.
4. **Upper-Column (`-2.5 m`) Rotterdam Fresh Bias in Extreme Multi-Month Droughts:**
   - Closing deep river injection (`[-4.5, closed]`) and restoring base entrainment (`C79`) cut regional drought error to `860 mg/L`, but upper `-2.5 m` Lekhaven water remains `~530–850 mg/L` fresher than observations when upstream 1D river boundaries stay pinned fresh.

---

## 5. Next Sprint Roadmap (After External Review)

- **Operational Columbia dam-tailwater ingestion (`#301`):** Wire live `USGS 453630122021400` (Dodson) + variable-pool selective-withdrawal reservoir profiles into `regions/columbia/` hourly cycles.
- **Coupled `SaintVenant` `Q(t)` feed into `TransientBranchedSalinity1D`:** Drive Western Delta tidal excursion directly from Preissmann channel discharge `Q(t)` to collapse Mallard's `M2` phase error.
- **Convex rising-limb watershed washload rating curves:** Separate rising-limb first-flush watershed SSC supply from estuarine resuspension during `> 1,500 m³/s` winter floods.
- **Live satellite mudflat submergence & thermal skin-jump checks (`#296, #297`):** Operationalize SWOT, OPERA DSWx, and ECOSTRESS passive validation against Sturgeon's 3-regime mudflat exposure masks.

## Licence

The software is GPL-3.0-or-later, the written content is CC BY 4.0, and data keep their own terms ([references](references.md)).
