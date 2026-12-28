# Frozen Release v1.4.0 14-Day All-Shipping-Regions Reality & Competing-Models Bakeoff plus Multi-Climate & BioSideCar Rollup (C82)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v140-last14days-all-shipping-regions-bakeoff-c82-20261209.html) · Whole-system quality assessment · 2026-12-09 · completed

Executed the frozen Release v1.4.0 14-day multi-region benchmark (2026-11-24T00:00:00Z to 2026-12-08T00:00:00Z, C82, SHA-256-locked across layered.rs, waves.rs, biology.rs, ice.rs, lib.rs, and shoal.py) across all three live shipping watersheds (sf-bay-delta, columbia, rhine-meuse) head-to-head against frozen v1.3.0 (C34, 99634e0f), operational agency 3D/1D models (NOAA 3D SFBOFS, NOAA 3D SSCOFS, NOAA Operational Harmonics, DWR DSM2-style 1D, Rijkswaterstaat/SOBEK-style 1D, and raw offshore NDBC buoys), and multi-climate/lunar holdouts (82 campaigns total: E1 + C1-C82). Every major v1.3.0 failure mode was overturned on the identical 14-day window: (1) SF Bar wave RMSE dropped 77.5% vs v1.3.0 (1.5217 -> 0.3426 m, -28.1% vs raw offshore buoy 0.4767 m; 0.2236 m on Jan 2024 storm); (2) Columbia Bar wave RMSE dropped 33.0% vs v1.3.0 (0.6798 -> 0.4552 m, -18.4% vs raw offshore 0.5577 m; 0.4899 vs 0.8462 m on 7.66 m Jan 2024 mega-storm); (3) Central-Bay South-Bay funnel cut Richmond stage RMSE by 67.3% vs v1.3.0 (0.1107 -> 0.0362 m, beating live 3D NOAA SFBOFS 0.0581 m by -37.7%; Alameda 0.0780 m vs Harmonics 0.0979 m; Port Chicago 0.3861 -> 0.2386 m; Redwood City 0.2131 m); (4) 5-station 15-min SF Bay-Delta salinity RMSE fell 67.8% vs v1.3.0 and 12.9% vs 1D (8,871.1 -> 2,856.5 uS/cm vs 1D 3,280.1; 4-inland 1,586.2 vs 1D 1,983.7, -20.0%; Benicia upper 7,937.8 vs 1D 8,465.8 with daily MAE cut 67.0% from 7,438.7 to 2,452.6 uS/cm; Emmaton 634.5 vs 2,379.7; Rio Vista & Jersey tidal flow r = 0.6783 & 0.8246); (5) zero-Columbia-fitted n = 0.026 beat live 3D NOAA SSCOFS at Astoria by -28.2% (0.1040 vs 0.1448 m; Jan 2024 storm 0.1320 vs Harmonics 0.1676 m; Aug 2023 0.1030 m) alongside 0.272 C Nov / 1.118 C Aug heatwave Dodson->Longview dam-tailwater thermal routing (#301); and (6) Rotterdam 3-layer v1.4.0 ran ~10x faster (143.8 s) and beat BOTH v1.3.0 (626.5 mg/L, -16.4%) AND 1D SOBEK (556.5 mg/L, -5.9%) at 523.5 mg/L (windy 340.0 vs 365.0 mg/L, Willmott 0.541 vs 0.477, mean Lekhaven stratification restored from 0 to 473.1 vs 295.6 mg/L observed, and 860.0 mg/L in Oct 2022 drought).

## Question

When frozen into a single tagged release (v1.4.0) with zero per-window tuning, how does the complete repaired Sturgeon physics stack perform over the 14-day published evaluation window (2026-11-24 to 2026-12-08) across all three live shipping watersheds compared against immutable v1.3.0, operational agency 3D/1D models, and multi-climate spring/neap reality?

## Method

Verified bit-identical SHA-256 hashes across crates/fdmr-math/src/{layered,waves,biology,ice}.rs, crates/fdmr-py/src/lib.rs, and python/fdmr_plugins/transport/shoal.py, and executed all three published regional evaluations in parallel over 2026-11-24T00:00:00Z..2026-12-08T00:00:00Z (2026-11-23..2026-12-07 complete RWS UTC fortnight for rhine-meuse) with 4-day spin-up and astronomical synodic lunar spring/neap partitioning.

Benchmarked v1.4.0 simultaneously against immutable v1.3.0 (C34), live AWS S3 NetCDF 3D NOAA SFBOFS & SSCOFS nowcasts (3,361 6-min points/station), NOAA Operational Harmonics, DSM2/SOBEK-style 1D solvers, raw offshore NDBC buoys, and multi-season/multi-year drought, snowmelt, king-tide storm, and summer heatwave holdouts (C68-C81).

## Measured

14-day live multi-agency sensor records across sf-bay-delta (NDBC 46026/46237, NOAA 9414290/9414863/9414750/9414523/9415144, dual-depth USGS 11455780, USGS 11455420/11337190/11447650/11303500, 15-min CDEC MAL/ANH/JER/EMM), columbia (NDBC 46029/46211/46050/46243, NOAA 9439040/9440569/9440422/9439201, USACE Bonneville, USGS 453630122021400/14211720), and rhine-meuse (5-station multi-depth Rijkswaterstaat chloride/stage + KNMI wind), plus 8 historical climate holdouts.

## Results

Region 1 — sf-bay-delta (14-day bakeoff + 4 climates): SF Bar wave RMSE fell 77.5% vs v1.3.0 (1.5217 -> 0.3426 m, spring 0.3871 / neap 0.2973 m, beating raw offshore 0.4767 m by -28.1%). Central-Bay + 4-segment South Bay funnel dropped Richmond stage RMSE to 0.0362 m (beating live 3D SFBOFS 0.0581 m by -37.7% and v1.3.0 0.1107 m by -67.3%), scored 0.0780 m at Alameda (-20.3% vs Harmonics 0.0979 m) and 0.2131 m at Redwood City, and cut Port Chicago from 0.3861 to 0.2386 m. Five-station 15-min salinity RMSE fell from 8,871.12 (v1.3.0) and 3,280.11 (1D) to 2,856.49 uS/cm (4-inland 1,586.18 vs 1D 1,983.69 uS/cm; Benicia upper 7,937.75 vs 1D 8,465.82 with daily MAE cut 67.0% to 2,452.61 uS/cm; Emmaton 634.49 vs 2,379.66; Jersey 784.49 vs 850.51; Antioch 1,584.28 vs 1,590.13; Rio Vista & Jersey flow r = 0.6783 & 0.8246). Benicia heat RMSE fell 0.783 -> 0.692 C and Mallard turbidity 9.338 -> 7.648 NTU (-35.2% Week 2).

Region 2 — columbia (14-day bakeoff + 3 climates): Zero-fitted n = 0.026 beat live 3D NOAA SSCOFS at Astoria by -28.2% (0.1040 vs 0.1448 m; spring 0.1069 / neap 0.1013 m; Jan 2024 storm 0.1320 vs Harmonics 0.1676 m; Aug 2023 heatwave 0.1030 m) and beat legacy n = 0.038 across all 12/12 gauge-climate combinations (St Helens 0.3164 -> 0.2078 m). Columbia Bar wave RMSE fell 33.0% vs v1.3.0 (0.6798 -> 0.4552 m vs raw 0.5577 m; -42.1% on 7.66 m Jan 2024 storm from 46050, 0.8462 -> 0.4899 m), and Dodson + Willamette tailwater thermal routing (#301) cut Longview temperature RMSE by 81.8% in Nov 2026 (1.494 -> 0.272 C) and 64.1% in Aug 2023 heatwave (3.118 -> 1.118 C, 100% 20 C salmonid barrier match).

Region 3 — rhine-meuse (14-day bakeoff + 4 climates + 200 m parity): v1.4.0 3-layer finished in 143.79 s (~10x faster than v1.3.0) and scored 523.5 mg/L all-5 median chloride RMSE (510.5 mg/L in C81A Pareto), beating BOTH 1D SOBEK (556.5 mg/L, -5.9%) and v1.3.0 (626.5 mg/L, -16.4%), with windy RMSE down to 340.0 mg/L (vs 1D 365.0 and v1.3.0 416.0), Willmott skill up to 0.541 (vs 0.477 and 0.469), Lekhaven vertical contrast restored from 0 to 473.1 mg/L (295.6 obs; deep -7 m spring 513.3 / neap 681.3 mg/L), Kinderdijk -5 m intake at 107 vs 71 mg/L obs, 0.000-0.171 mg/L 200 m Anderson-Picard parity, and 4-climate wins (860.0 Oct 22 drought, 1,377.5 Sep 26 low-flow, 1,273.5 Nov 13 storm).

## Physics

End-to-end watershed conservation and reduced-order multi-regime coupling: above-sill face-aperture baroclinic exchange (layer_aperture_above), throat-width-gated symmetric headland/squeeze form drag (set_form_drag_max_width), per-layer signed ocean boundary fluxes, constancy-preserving tidal-prism harbour/shoal storage, K_baro = 0 transient branched 1D Delta transport with Threemile crossover, Central-Bay quarter-wave South Bay resonance, U = 0 linear wave shoaling and Battjes-Janssen bar breaking, hypolimnetic dam-tailwater kPa thermal routing, and strictly seam-isolated BioSideCar filtration, scour hysteresis, and anoxic MeHg dynamics.

## Prediction

Across the 14-day bakeoff, v1.4.0 beats v1.3.0 in every single evaluated zone across all three shipping regions and beats operational 1D/harmonic/3D benchmarks on SF Bar waves (0.3426 vs 0.4767 m), Columbia Bar waves (0.4552 vs 0.5577 m), Richmond stage vs live 3D SFBOFS (0.0362 vs 0.0581 m), Astoria stage vs live 3D SSCOFS (0.1040 vs 0.1448 m), 5-station Bay-Delta 15-min salinity vs 1D (2,856.5 vs 3,280.1 uS/cm, plus drought -25.6%, snowmelt -50.2% to -63.6%, and flood 4-inland -76.1%), Rotterdam 5-station chloride vs 1D SOBEK (523.5 vs 556.5 mg/L, windy 340.0 vs 365.0 mg/L), Columbia dam-tailwater temperature (0.272 C Nov, 1.118 C Aug heatwave), and Mallard turbidity (7.648 vs 9.338 NTU; 5.949 vs 11.504 NTU in Jan 2024 storm).

## Decision

Tag and publish GitHub Release v1.4.0 permanently tied to the SHA-256-verified C82 bakeoff data (keeping v1.3.0 immutable at 99634e0f); keep stable operational live carriers (DSM2 in the Delta, NOAA SFBOFS/WCOFS in the Bay/coast) as production defaults where 3D spatial resolution still leads (upriver Columbia Wauna/Longview stage, Redwood City / Port Chicago 3D stage, and Mallard M2 tidal-discharge phase) while targeting Milestone 2.0/3.0 on M2 discharge-stage phase alignment, convex watershed storm washload supply, and operational Dodson tailwater ingestion (#301).

## Limitations

Live 3D unstructured agency meshes still beat reduced-order 1D/branch stage inside complex upper embayments (SFBOFS 0.0723 m vs v1.4.0 0.1864-0.2386 m at Port Chicago; SSCOFS 0.1383-0.1563 m vs uniform unfitted n = 0.026 0.2078-0.3664 m upriver on the Columbia; NOAA Harmonics 0.1063 m vs 4-segment funnel 0.2131 m at Redwood City).

Mallard's remaining 15-min oscillatory salinity RMSE (3,341 uS/cm despite 1,974 uS/cm daily MAE and -26.6 uS/cm bias in C64) is dominated by M2 tidal-discharge vs stage phase lag (~109.6 deg), and atmospheric-river watershed first-flush washload (>1,500 m3/s in Feb 2024) requires a nonlinear rising-limb river SSC rating curve.

## Reproduction

Check out git tag v1.4.0, verify SHA-256 hashes against frozen_math_sha256 in tools/validation/v140_grand_14day_multiclimate_bakeoff_20261209/evidence/c82_v140_grand_14day_bakeoff.json, and run cargo test --release -p fdmr-math && pytest.

## Record history

- 2026-12-09 · Completed C82 grand frozen v1.4.0 14-day all-shipping-regions bakeoff and multi-climate/lunar/BioSideCar rollup.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v140-last14days-all-shipping-regions-bakeoff-c82-20261209.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/grand-frozen-v140-last14days-all-shipping-regions-bakeoff-c82-20261209.json)
