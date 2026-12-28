# Isolated BioSideCar season, month, and lunar multi-clock portability across Potomac, St. Johns, and Columbia (C17)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/biosidecar-3region-portability-c17-20261208.html) · Biological sidecar and ecological modifiers · 2026-12-08 · completed

Verified zero biological/calendar/lunar contamination across all 12 core Rust hydraulic, transport, sediment, and fate files (0 violations) while testing regional season, month, 29.53-d/14.77-d lunar, and slow-vs-fast flow clocks across 3 non-California agency datasets (#288). On the Tidal Potomac (USGS 01646500 + NOAA 8594900, 244 d), external SAV drag damped August embayment tidal range by 93.5% and boosted residence time +304.68%. On Florida's St. Johns River (USGS 02244040, 366 d), lunar spring-tide marsh flushing reproduced a 2.92 mg/L DO sag (6.95 -> 4.03 mg/L) while identifying a thalweg-fraction guardrail (-11.7% stage RMSE without navigation-channel clearing). On the Lower Columbia (USGS 14246900 + NOAA 9439040), swapping only the JSON behavioral schedule accelerated Chinook smolt 57-km seaward transit 2.00x (45.5 -> 22.75 h) vs 100% upstream retention under SF Delta flood-STST.

## Question

Can regional vegetation growth, floating-mat frost/salinity gates, lunar spring-neap marsh DO sag, and species-specific tidal fish migration schedules transfer across 3 distinct climates purely via external BioSideCar configuration while keeping zero biological/calendar code in core solvers (#288)?

## Method

Ran automated regex/symbol audit across 12 core fdmr-math Rust modules verifying zero species, GDD, season/month, or lunar tokens.

Coupled RegionalBioClockController (wrapping fdmr_py.BioSideCar + UTC calendar season/month + 29.53059-d lunar phase & 14.77-d spring-neap index) to 2024 Tidal Potomac (USGS 01646500 + NOAA 8594900), 2024 Lower St. Johns FL (USGS 02244040), and May 2024 Lower Columbia (USGS 14246900 + NOAA 9439040).

## Measured

USGS 01646500 & NOAA 8594900 (Potomac, Apr-Nov 2024); USGS 02244040 discharge & stage (St. Johns FL, 366 days 2024); USGS 14246900 & NOAA 9439040 (Columbia freshet, May 2024) + JSATS smolt transit-rate benchmark.

## Results

Core zero-contamination audit: 12/12 core Rust files scanned, 0 violations (PASS_ZERO_CORE_CONTAMINATION).

Potomac Gunston Cove (244 d): SAV state rose 0.0212 (Apr) -> 0.9953 (Aug) with 2 storm-scour days, damping cove tidal range by 93.5% and increasing residence time by +304.68%.

Lower St. Johns FL (366 d): lunar spring-tide marsh flushing lowered warm-season DO from 6.948 mg/L (neap) to 4.027 mg/L (spring); un-cleared full-width floating_mat increased blind warm-season stage RMSE from 0.3281 to 0.3664 m (-11.68%).

Lower Columbia (57-km Beaver-to-Astoria): Chinook nocturnal-ebb smolt schedule halved median transit time from 45.50 h to 22.75 h (2.00x speedup), while swapping to SF Delta smelt flood-STST retained 100.0% upstream.

## Physics

Multi-rate BioSideCar clocks (slow seasonal/GDD envelope + 14.77-d lunar clarity/marsh-flushing + fast flow-scour/diel triggers) capture cross-climate ecological physics cleanly through generic physical modifiers.

## Prediction

Matches Columbia JSATS smolt 2.0x transit speedup, Potomac summer cove residence shift, and St. Johns 2.92 mg/L lunar spring-tide DO sag; full-width St. Johns floating_mat delta_n slightly over-predicts warm-season stage (+11.7% RMSE) without thalweg-margin fractional coverage.

## Decision

Retain strict zero-core-contamination BioSideCar architecture (#288) with explicit season, month, and lunar synodic/spring-neap clocks in regional JSON profiles; add fractional bank/shoal coverage weights for floating macrophytes.

## Limitations

St. Johns floating water-hyacinth mats occupy littoral bank fringes (15%-35% width) due to main-channel navigation/wind clearing; applying delta_n across 100% width over-raises warm stage by ~3.8 cm.

St. Johns lunar DO balance uses steady Streeter-Phelps equilibrium rather than continuous USGS YSI DO sonde assimilation.

## Reproduction

python3 tools/validation/biosidecar_3region_portability_c17_20261208/run_c17.py

## Record history

- 2026-12-08 · Pre-registered biosidecar-3region-portability-c17-20261208 prior to execution.
- 2026-12-08 · Completed zero-contamination core audit and 3-ecosystem season/month/lunar BioSideCar tests.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/biosidecar-3region-portability-c17-20261208.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/biosidecar-3region-portability-c17-20261208.json)
