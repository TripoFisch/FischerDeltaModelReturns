# Grand Frozen Release v1.8.0 14-Day All-Four-Shipping-Regions + Bioaccumulation, Cohesive Sediment & Pollution-Transport Bakeoff, 21.2x Implicit 25 m Diffusion Benchmark & 19-File SHA-256 Audit (C118)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v180-last14days-all-4-regions-and-bio-pollution-bakeoff-c118-20261210.html) · Whole-system quality assessment · 2026-12-10 · completed

Locked and executed the mandatory 14-day (2026-11-23T00:00:00Z..2026-12-07T00:00:00Z) all-four-shipping-regions reality, competing-agency, and decoupled bioaccumulation/pollution-transport bakeoff (C118, Entry #61; bringing the Official Lab Notebook to 61 studies across E1 + C1-C118 while keeping immutable tags v1.3.0..v1.7.0 untouched) across sf-bay-delta, columbia (55 channels + 4 pools + 2 standing culverts), rhine-meuse (62 channels + 11 pools + 11 gates with 2-hour Maeslantkering sinking & monotone P1 profiles), and ny-harbor (31 channels + 5 pools), paired with live fine-grid benchmarking of promoted Transport(..., diffusion='implicit') (21.2x speedup at dx = 25 m, 22.98 -> 1.08 s, 0.00013 ppb max difference, 0.000% numerical variance share), promoted CohortBioaccumulator & Potamocorbula selenium biokinetics, permanent C94A passive-tracer plumbing audit (9.55e-14 relative mass error), machine-checked single-counted hydrography (0.0 km2 double-counted watershed or storage), zero module seam violations (check_seams.py = 0 problems), and 19 SHA-256 source/config fingerprints. All four live 14-day regional hydrodynamic and salinity scorecards hold bit-for-bit parity with v1.7.0 (NY Harbor Jan 2024 storm -74.1%/-68.1%, 14-d Battery 0.0930 m centered / 0.1113 m level, KVK/Newark ADCPs 0.185/0.158 m/s; Columbia Pt Westward 1,403.7 m3/s at r = 0.9820, Vancouver 355.6 m3/s, Dodson->Longview 0.254 C, 3-h 2D GPS drifters +72.1%; Rhine-Meuse core tide 0.0562 m median / 0.0696 m mean, Lelystad 0.0444 m, Storm Pia Rotterdam -2.9 cm, P1 chloride 470.5 vs 557.5 mg/L 1D & Oct drought 882 vs 1,183 mg/L; SF Bay-Delta 1,247.03 uS/cm 4-inland / 2,102.62 uS/cm 5-station, Threemile flow -67.8%, Richmond tide 0.0362 m vs 0.0581 m 3D SFBOFS, Feb AR mud 15.49 NTU) while adding verified out-of-sample ecological and contaminant skill across 18 historical/field cases and 5 cross-event generalizations (1967->1966 Missouri dye +1.09 h & 69.3% vs 69.5% recovery; 2007->2009 blind Dubai Star mussels 1.636 ug/g & Ballena timber flag; Lake 658 cohorts -82.5%/-89.1% & recaptured adults -53.4%; 2019-2020 post-t0 RMP clams -81.3% to 1.659 ug/g & White Sturgeon -21.7% to 2.647 ug/g; 60-d Mallard 2-class mud r = 0.406 -> 0.666 & 90.71% in-situ Yolo floodplain MeHg provenance).

## Question

Does frozen Sturgeon Release v1.8.0 preserve 100% of v1.7.0's four-region 14-day hydrodynamic, salinity, severe-weather, passive-tracer conservation, and single-counted hydrography performance while delivering O(N) fine-grid implicit dispersion speedups and verified out-of-sample bioaccumulation, cohesive sediment, and pollution-transport predictions across all 18 cases and 5 deeper cross-event generalization tests?

## Method

Promoted Transport(..., diffusion='implicit') in python/fdmr_plugins/transport/__init__.py, CohortBioaccumulator & benthic_phase_lag_days in python/fdmr_plugins/biology/cohorts.py, unit tests in python/tests/test_v180_implicit_diffusion_and_cohorts.py, and Lee et al. (2006) / Stewart et al. (2004) Potamocorbula selenium parameters in regions/sf-bay-delta/biofilters.toml, regenerating docs/parameters.md.

Executed run_c118_v180_grand_14day_4region_and_bio_bakeoff.py over 2026-11-23T00:00:00Z..2026-12-07T00:00:00Z across sf-bay-delta, columbia (55 ch + 4 pools + 2 gates), rhine-meuse (62 ch + 11 pools + 11 gates), and ny-harbor (31 ch + 5 pools), benchmarked shipping Transport(diffusion='implicit') vs 'explicit' on a 40 km, dx = 25 m reach (1,600 cells, K = 851 m2/s), and rolled up all C106-C117 receipts.

Verified permanent C94A passive-tracer conservation (9.55e-14 relative error), check_completeness.audit_all_regions() (0.0 km2 double-counting), tools/check_seams.py (0 problems), cargo test --workspace, pytest, and 19 SHA-256 file digests.

## Measured

Locked 14-day (2026-11-23..2026-12-07 UTC) continuous water-level, acoustic-flow, multi-depth salinity/chloride, dam-tailwater temperature, turbidity, and wave-buoy records across SF Bay-Delta, Lower Columbia, Netherlands Rhine-Meuse/IJsselmeer, and New York-New Jersey Harbor alongside operational 3D NOAA SFBOFS/SSCOFS, NOAA Harmonics, and 1D DSM2/SOBEK baselines, plus all 18 historical/field pollution and bioaccumulation benchmark datasets (1966-2024).

## Results

Four-Region 14-Day Hydrodynamic & Salinity Parity: Live v1.8.0 solver runs reproduced all four 14-day regional benchmarks identically — NY Harbor (5.73 s): 0.0930 m centered / 0.1113 m total Battery RMSE (-60.3%/-63.1% vs Harmonics), Jan 2024 storm -74.1%/-68.1% (+3.3/+7.4 cm crests, 0.0634 m Keansburg), and 0.185/0.158 m/s KVK/Newark ADCPs; Columbia (17.61 s): 1,403.7 m3/s Port Westward flow RMSE (r = 0.9820, -28.1% vs v1.6.1, -92.2% vs v1.4.0), 355.6 m3/s Vancouver, 0.140-0.160 m tides, 0.254 C thermal routing, and +72.1% 3-h 2D drifter skill; Rhine-Meuse (33.67 s): 0.0562 m median / 0.0696 m mean core tide RMSE, 0.0444 m Lelystad, -2.9 cm Storm Pia Rotterdam peak, and 470.5 mg/L Nov / 882 mg/L Oct drought P1 chloride; SF Bay-Delta: 1,247.03 uS/cm 4-inland / 2,102.62 uS/cm 5-station, -67.8% Threemile flow RMSE, 0.0362 m Richmond tide (-37.7% vs 3D SFBOFS), and 15.49 NTU Feb AR mud.

Shipping 25 m Implicit Diffusion Speedup & Solution Fidelity: On the 40 km, dx = 25 m fine-grid channel benchmark (K = 851 m2/s, dt = 60 s), shipping Transport(..., diffusion='implicit') cut max internal substeps from 187 to 5 and wall time from 22.976 s to 1.084 s (21.2x speedup) while matching explicit TVD concentrations to 0.00013 ppb max difference (0.000024 ppb profile RMSE, 6.23e-12 relative mass error, 0.000% numerical variance share).

Integrated Bioaccumulation, Cohesive Sediment & Pollution-Transport Rollup + Invariants: Consolidated all 18 historical/field cases and 5 generalization/provenance studies (C106-C117) under 19 locked SHA-256 digests with max_global_mass_error_rel = 9.55e-14 passive-tracer conservation, 0.0 km2 double-counted watershed or storage area, and 0 module seam violations.

## Physics

Adding implicit backward-Euler M-matrix channel diffusion (solve_banded((1, 1), I - dt_sub * M_diff)) inside Transport.step decouples diffusive parabolic stiffness from advective CFL substepping, preserving exact cell mass, TVD monotonicity, and Burchard-Rennau variance budgets at 21.2x lower wall cost on 25 m grids while leaving default explicit transport and all core Rust/Preissmann hydrodynamic solvers untouched (0 seam violations).

## Prediction

Retains 100% of v1.7.0's four-region 14-day reality and agency-model wins (0.000 m / 0.00 uS/cm regression across NY Harbor, Columbia, Rhine-Meuse, and SF Bay-Delta), accelerates 25 m fine-grid river dispersion 21.2x (22.98 -> 1.08 s, max difference 0.00013 ppb), and establishes out-of-sample bioaccumulation and pollution-transport skill across 18 historical/field benchmarks and 5 cross-year/cross-spill generalization tests.

## Decision

Tag, release, and deploy Sturgeon v1.8.0 across GitHub, CT 705 (fdmr), and CT 703 (tripofischwebpage), updating the public Red/Amber/Green scorecard, Release Notes, Changelog, and 61-study Official Lab Notebook.

## Limitations

Tracks both the remaining hydrodynamic frontiers from v1.7.0 (post-AR deep Carquinez slot flushing & Port Chicago 3D stage; along-branch north-Delta tidal tapering past Emmaton; offshore surge guidance for +6..+24 h Battery forecasts, 1D Raritan wind setup in Sandy & 2D bend-shoulder lee at Newark LB 18; Rotterdam upper-water freshness & drought lower-interface shear) and the v1.8.0 pollution/ecology frontiers (<100 m coastal/estuarine architectural boundary excluding 1,100 m deep-ocean blowouts; 2-layer Newark/Lower-Hudson baroclinic exchange for 7.7-d SF6 flushing; low-flow river dead-zone tailing; and seasonal somatic growth dilution in North Bay clam Se).

## Reproduction

Check out git tag v1.8.0, verify all 19 file SHA-256 digests against frozen_v180_sha256 in tools/validation/v180_bioaccumulation_sediment_and_pollution_20261210/evidence/c118_v180_grand_14day_4region_and_bio_bakeoff.json, and run tools/validation/v180_bioaccumulation_sediment_and_pollution_20261210/run_c118_v180_grand_14day_4region_and_bio_bakeoff.py plus python -I tools/lab_notebook.py --check && python -I tools/check_seams.py.

## Record history

- 2026-12-10 · Executed and verified the mandatory 14-day all-four-shipping-regions + bioaccumulation & pollution-transport bakeoff (C118), 21.2x implicit 25 m diffusion benchmark, passive-tracer plumbing audit, and 19-file SHA-256 manifest for Release v1.8.0.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/grand-frozen-v180-last14days-all-4-regions-and-bio-pollution-bakeoff-c118-20261210.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/grand-frozen-v180-last14days-all-4-regions-and-bio-pollution-bakeoff-c118-20261210.json)
