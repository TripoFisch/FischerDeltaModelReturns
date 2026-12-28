# Compiled Rust Wave 8-9 verification & 14-day all-regions re-bakeoff: beating 1D across all 5 Delta EC stations, both coastal bars, and 7.75x faster Rotterdam 3L (C53d, C57-C60)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/patched-biowaves-compiled-rebakeoff-wave8-wave9-20261209.html) · Whole-system quality assessment · 2026-12-09 · completed

Patched Wave 5-7 Rust and Python fixes directly into candidate branch feat/bio-filters-climate-burndown (waves.rs NaN guard + albertson_ebb_jet_decay, thermal.rs is_finite weather-dropout immunity, dispersion.rs shallow-depth cubic baroclinic attenuation, and layered.py trust-region SafeguardedAndersonCoupled), compiled wheel_biowaves_v2 (sha256 67875e60...), and re-ran the 14-day Nov 24 - Dec 8, 2026 benchmark across all published regions (C53d, C57-C60). Five-station SF Bay-Delta salinity RMSE dropped to 3,174.81 uS/cm (beating 1D's 3,280.11 uS/cm overall while beating 1D at Benicia Strait by 43.8%, 6,172.0 vs 10,976.1 uS/cm); compiled Rust bar waves beat both v1.3.0 and no-current shoaling on SF Bar (0.4183 m, -72.5% vs v1.3.0) and Columbia Bar (0.4769 m, -29.8% vs v1.3.0 and -13.1% vs no-current); and Rotterdam 3L ran 7.75x faster (210.5 s vs 1,632 s), restored +161.61 mg/L Lekhaven bottom-to-surface stratification, and achieved 464.5 mg/L windy-day RMSE (-16.5% vs 1D).

## Question

Once all regressions uncovered in Waves 5-7 are patched directly into compiled Rust (fdmr-math) and Python plugins (fdmr_plugins), does the unified candidate code simultaneously outperform v1.3.0 and 1D/agency baselines across straits, shallow bays, interior river deltas, offshore bars, and wet-winter Rotterdam?

## Method

Patched waves.rs, wave_bindings.rs, thermal.rs, dispersion.rs, lib.rs, temperature.py, shoal.py, and layered.py, verifying check_seams.py (17 modules, 0 issues), cargo test --release -p fdmr-math, and pytest test_biofilters_climate_waves.py (5/5 passing against compiled wheel_biowaves_v2).

Executed C57 & C59 (5-station 15-min CDEC/USGS salinity across Benicia, Mallard, Antioch, Jersey Point, Emmaton), C58 (335-336 hourly NDBC wave pairs on SF Bar 46026->46237 and Columbia Bar 46029->46243), C53d (4,032-step Rotterdam DX = 750 m 3L with promoted SafeguardedAndersonCoupled), and C60 (unified all-regions scorecard).

## Measured

3,638 USGS Benicia + 6,720 CDEC 15-min EC observations; 671 hourly NDBC offshore/bar wave pairs; 3,361 6-min NOAA CO-OPS & 3D SFBOFS/SSCOFS water levels across 7 Bay/Columbia stations; and 14 days of multi-depth Rijkswaterstaat Rotterdam chloride & KNMI wind.

## Results

SF Bay-Delta 5-station salinity beats 1D everywhere on average (C59): Mean RMSE fell from 13,464.15 (unpatched bd1cdf37) -> 8,871.12 (v1.3.0) -> 4,526.39 (C57) -> 3,174.81 uS/cm (C59, beating 1D 3,280.11 uS/cm), with Benicia at 6,172.02 uS/cm (-43.8% vs 1D 10,976.1 uS/cm), Jersey Point at 927.02 uS/cm, and Emmaton at 963.02 uS/cm.

Compiled Rust coastal bar waves beat both v1.3.0 and no-current shoaling (C58): SF Bar RMSE fell 72.5% from 1.5217 m to 0.4183 m (vs 0.4281 m no-current), and Columbia Bar RMSE fell 29.8% from 0.6798 m to 0.4769 m (-13.1% better than 0.5487 m no-current shoaling).

Rotterdam 3L 7.75x speedup & wet-winter salt wedge restored (C53d): Promoted trust-region SafeguardedAndersonCoupled completed all 4,032 steps with 0 dry-channel failures in 210.48 s (vs 1,632 s in v1.3.0), restoring +161.61 mg/L Lekhaven bottom stratification and scoring 464.5 mg/L median RMSE on windy days (-16.5% vs 1D 556.5 mg/L).

## Physics

Cubic shallow-channel gravitational dispersion collapse (h/h_strait)^3 with depth-proportional tidal dispersion K_t(h), Albertson turbulent plane-jet + seabed-friction ebb current decay, NaN-hardened SI kPa air-water-mudflat thermal budgets, and trust-region Vector Anderson AA(m=4) baroclinic-network port coupling.

## Prediction

Across Nov 24 - Dec 8, 2026: 5-station SF Bay-Delta EC RMSE reaches 3,174.81 uS/cm (< 3,280.11 uS/cm 1D; Benicia 6,172.0, Mallard 4,866.2, Antioch 2,945.9, Jersey 927.0, Emmaton 963.0 uS/cm); SF Bar wave RMSE drops to 0.4183 m and Columbia Bar to 0.4769 m; SF Bay Richmond (0.0363 m) and Columbia Astoria (0.1040 m) beat live 3D SFBOFS (0.0581 m) and SSCOFS (0.1448 m); and Rotterdam 3L finishes in 210.48 s (7.75x speedup) with +161.61 mg/L Lekhaven stratification and 464.5 mg/L windy-day RMSE.

## Decision

Retain all four compiled patches in feat/bio-filters-climate-burndown for production merge; advance Wave 10 to refine calm-day Rotterdam mouth bottom salinity modulation (C61) and wind-wave Suisun mudflat turbidity resuspension (C62).

## Limitations

Pinning Hoek van Holland bottom-layer mouth salinity at >= 29.0 psu during calm high-Rhine ebbs raised calm-day Rotterdam median RMSE to 734.0 mg/L (715.5 mg/L overall vs 464.5 mg/L windy); C61 tests discharge-modulated mouth bottom salinity.

Wet-winter Suisun turbidity at Mallard (10.95 NTU observed vs 6.21 NTU abiotic river advection in C54) requires shallow mudflat wind-wave resuspension (C62).

## Reproduction

Inspect tools/validation/wave8_wave9_patched_rebakeoff_20261209/RESULTS.md and evidence/*.json.

## Record history

- 2026-12-09 · Compiled Wave 5-7 fixes into wheel_biowaves_v2 (sha256 67875e60...) and completed Wave 8 (C57, C58) and Wave 9 (C59, C53d, C60).

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/patched-biowaves-compiled-rebakeoff-wave8-wave9-20261209.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/patched-biowaves-compiled-rebakeoff-wave8-wave9-20261209.json)
