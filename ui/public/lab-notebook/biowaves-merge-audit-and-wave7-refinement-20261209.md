# Head-to-head merge audit of bio-filters, 3-regime mudflats, and Ri-braked dispersion (Wave 6 C47-C51) and Wave 7 fixes (C52-C55)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/biowaves-merge-audit-and-wave7-refinement-20261209.html) · Whole-system quality assessment · 2026-12-09 · completed

Pre-merge A/B benchmark of candidate branch feat/bio-filters-climate-burndown (bd1cdf37 atop v1.3.0) against 9,122 real 15-minute CDEC & NOAA observations (Nov 24 - Dec 8, 2026) across Waves 6 (C47-C51) and 7 (C52, C54, C55). Confirms improvements in shallow-flat Rio Vista water temperature (0.651 -> 0.611 degC), 3-regime mudflat exposure & porewater pulses, zero-core-contamination BioSideCar multi-region bio-filters & 1,394x marsh MeHg anoxia flip, and 3-gauge South SF Bay tidal stage (Richmond 0.0363 m beating 3D SFBOFS by 37.5%, Redwood City 0.1980 m, Port Chicago 0.1993 m in C55), while catching and fixing two pre-merge regressions: unbounded shallow-channel salinity stretching in step_ri_braked_profile (5-station EC RMSE cut 57.5% from 13,464 to 5,721 uS/cm in C52, bringing Jersey Point to 1,101 uS/cm and Emmaton to 1,295 uS/cm) and missing NaN weather-dropout guards in step_two_layer_flat_thermal (fixed in C54).

## Question

When integrating the sibling development branch (3-regime mudflats, SI kPa thermal coupling, Ri-braked dispersion, elevation-zoned overbank profiles, and multi-region BioSideCar bio-filters) onto v1.3.0, which water features improve against real 15-minute gauges, what regresses, and do immediate Wave 7 physical refinements resolve the regressions before merging to main?

## Method

Compiled feat/bio-filters-climate-burndown (bd1cdf37 atop 99634e0f / v1.3.0) on 32-vCPU Linux compute, passing check_seams.py (0 core-contamination issues) and 140/140 Rust fdmr-math unit tests, and prefetched 9,122 real 15-minute CDEC event-duration observations (MRZ, MAL, ANH, JER, EMM, RVB, FPT, SJR) for Nov 20 - Dec 8, 2026.

Executed Wave 6 head-to-head A/B campaigns C47 (5-station Delta EC & 4-segment South Bay funnel), C48 (3-regime mudflat & kPa thermal across 6 stations), C49 (3-region BioSideCar bio-filters, depuration, & marsh MeHg), C50 (elevation-zoned gorge vs floodplain & bar-wave guards), and C51 (integrated scorecard).

Immediately launched Wave 7 targeted fixes: C52 (non-double-counted 3L dispersion + depth-cubed/outflow baroclinic toe), C54 (NaN-safe thermal input guard + Suisun Mallard clam turbidity A/B), and C55 (dissipative South SF Bay funnel friction Pareto sweep).

## Measured

9,122 real 15-minute CDEC EC, water temperature, and turbidity readings across 8 Delta stations paired with 3,638 USGS 11455780 Benicia observations and 3,361 6-minute NOAA CO-OPS & 3D SFBOFS stage readings at Presidio, Richmond, Redwood City, and Port Chicago.

## Results

South SF Bay & Suisun 3-gauge Pareto win (C47 -> C55): Replacing C47's slick n = 0.014 South Bay bed (which cut Redwood City to 0.2470 m but reflected energy to Port Chicago 0.4084 m) with dissipative mudflat friction in C55 achieved 0.0363 m at Richmond (-37.5% vs 3D SFBOFS 0.0581 m), 0.1980 m at Redwood City (-70.3% vs uniform branch, 1.226x amplification), and 0.1993 m at Port Chicago (-48.4% vs v1.3.0) in 0.10 s.

Interior-Delta salinity over-stretch caught & cut 57.5% (C47 -> C52): Unbounded salinity-stretched mixing length in bd1cdf37's step_ri_braked_profile pushed 5-station EC RMSE to 13,464.15 uS/cm (15,645 uS/cm at fresh Emmaton). Removing duplicate upstream 3L dispersion and scaling the baroclinic toe by (h/h_strait)^3 and river outflow in C52 dropped 5-station RMSE to 5,721.10 uS/cm (Antioch 1,546.0, Jersey Point 1,100.6, Emmaton 1,295.5 uS/cm).

3-regime mudflats, NaN-safe thermal, & BioSideCar filtration (C48, C49, C54): Improved Rio Vista temperature RMSE from 0.6506 to 0.6106 degC, verified NaN weather-dropout immunity in C54, avoided 0.50 NTU wet-winter clam over-clearing at Mallard (6.501 vs 7.003 NTU), and verified 1,394x anoxic marsh MeHg production strictly outside core math.

## Physics

Dissipative converging South-Bay Helmholtz funneling, depth-cubed and river-advection-bounded baroclinic dispersion toes, NaN-hardened SI air-water-mudflat heat exchange, and strictly quarantined BioSideCar benthic filtration and wetland redox chemistry.

## Prediction

C55 achieves simultaneous 3-gauge SF Bay stage accuracy (Richmond 0.0363 m vs 3D SFBOFS 0.0581 m; Redwood City 0.1980 m; Port Chicago 0.1993 m). C48/C54 improve Rio Vista temperature RMSE to 0.6106 degC with verified NaN dropout immunity. C52 cuts bd1cdf37's 5-station Delta EC error by 57.5% (13,464.15 -> 5,721.10 uS/cm; Antioch 1,546, Jersey 1,101, Emmaton 1,295 uS/cm) and isolates the Suisun-to-Mallard tidal dispersion handoff.

## Decision

Hold direct merge of unpatched bd1cdf37 until C52's depth/outflow-bounded baroclinic toe, C54's is_finite() thermal guard, and C55's dissipative South-Bay funnel friction are patched directly into the branch alongside #298-#300.

## Limitations

Zeroing horizontal dispersion immediately upstream of Benicia in C52 starved Carquinez/Suisun tidal trapping export, raising Benicia mean EC (+10,728 uS/cm bias vs C41's 5,570.2 uS/cm RMSE); C56 tests retaining Suisun tidal dispersion up to Mallard while gating baroclinic stretching by channel depth.

Coarsening both Saint-Venant and 3L meshes to DX = 1,000 m in Rotterdam (C53) dried shallow channel 2 at step 1,181; C53b keeps Saint-Venant at 200 m while coarsening only the 3L baroclinic Block to 1,000 m.

## Reproduction

Inspect tools/validation/wave6_wave7_biowaves_audit_20261209/RESULTS.md and evidence/c47_summary.json through c55_summary.json.

## Record history

- 2026-12-09 · Completed Wave 6 pre-merge A/B audit (C47-C51) of feat/bio-filters-climate-burndown (bd1cdf37) against 9,122 15-min CDEC & NOAA gauges.
- 2026-12-09 · Completed Wave 7 fixes C52, C54, and C55 on runpod-bay and launched C53b + C56.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/biowaves-merge-audit-and-wave7-refinement-20261209.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/biowaves-merge-audit-and-wave7-refinement-20261209.json)
