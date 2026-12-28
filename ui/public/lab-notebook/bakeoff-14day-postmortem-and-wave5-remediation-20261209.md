# What the 14-day all-regions bakeoff (v1.3.0) showed: where we won, where we failed, why, and Wave 5 fixes (C41-C46)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bakeoff-14day-postmortem-and-wave5-remediation-20261209.html) · Whole-system quality assessment · 2026-12-09 · completed

Plain-English synthesis of the tagged v1.3.0 14-day benchmark (Nov 24 - Dec 8, 2026, C34) across San Francisco Bay-Delta, Columbia River, and Rhine-Meuse against real gauges and operational agency models (NOAA 3D SFBOFS, NOAA 3D SSCOFS, DWR DSM2-style 1D, NOAA Harmonics, and RWS 1D), paired with immediate Wave 5 root-cause remediation experiments (C41-C46). Explains why physical structure won on Benicia Strait salinity (-16.4% in v1.3.0; -49.3% vs 1D with throat-only drag in C41), shallow-bay water temperature (-31.5% in C34; -52.7% heatwave warm-bias cut with tide-gated mudflats in C42), and zero-Columbia-fitted Astoria water levels (0.1040 m vs 3D SSCOFS 0.1448 m, -28.2% in C46), and diagnoses + fixes the four v1.3.0 failures: SF/Columbia bar wave NaN + unspread throat ebb jets (-71.7% SF Bar RMSE cut from 1.5217 to 0.4301 m in C45), unbranched South SF Bay tidal storage (0.0394 m Richmond RMSE beating 3D SFBOFS via Central-Bay branching in C46), wet-winter Rotterdam 3L bottom-layer pinching & Picard coupling speed (C43), and CDEC 15-min event telemetry.

## Question

Across every water feature in our three published regions over the last 14 days (Nov 24 - Dec 8, 2026), where did Sturgeon v1.3.0 beat reality baselines and agency models, where did it fall short, what physical or numerical mechanisms caused each outcome, and do immediate Wave 5 fixes resolve the regressions?

## Method

Audited every region and water-feature score from frozen v1.3.0 (C34, commit 99634e0f) over 2026-11-24 to 2026-12-08 UTC against USGS, NOAA CO-OPS, NDBC, CDEC, Rijkswaterstaat, and KNMI observations plus live NOAA 3D SFBOFS and SSCOFS S3 NetCDF nowcasts.

Pre-registered and executed targeted Wave 5 remediation experiments on 32-vCPU compute (C41 throat-only drag & mudflats, C42 tide-gated mudflat heat, C43 Vector Anderson Rotterdam 3L coupling, C44 Digital Twin American River closure, C45 uniform-grid dz/dt + Albertson ebb-jet spreading, and C46 470-point Columbia SSCOFS + Central-Bay South-Bay junction).

## Measured

3,361 6-minute NOAA CO-OPS & live 3D SFBOFS/SSCOFS stage pairs across SF Bay and Columbia River; 3,638 15-minute USGS Benicia EC/temperature observations; 335-336 hourly NDBC offshore-to-bar wave pairs (46026->46237, 46029->46243); 14 days of multi-depth RWS Rotterdam chloride & KNMI wind; and Sep 2024 Suisun heatwave & 2024 Yolo flood USGS records.

## Results

Bar waves (C34 failure -> C45 fix, #298): C34 scored 1.5217 m on SF Bar because np.gradient on duplicate/irregular NOAA tide timestamps yielded NaN and max(0.48, NaN) locked 1.443x ebb steepening onto all 335 hours, compounded by applying 1.35 m/s Golden Gate throat speed 10.2 km offshore. Uniform resampling + Albertson plane-jet decay (0.243 m/s at 10.2 km) slashed SF Bar RMSE by 71.7% to 0.4301 m and Columbia Bar RMSE by 16.8% (0.6798 -> 0.5657 m).

SF Bay tides & Carquinez salinity (C34 failure -> C41 & C46 fixes, #299, #300): Connecting the 450 km2 South SF Bay branch at Central Bay (node 0 Presidio, avoiding C41's inland-of-Richmond choke) dropped Richmond centered stage RMSE from 0.1107 m to 0.0394 m (0.0 min phase lag, beating live 3D SFBOFS 0.0581 m by 32.2%) and cut Port Chicago RMSE from 0.3861 m to 0.1864 m (-51.7%). Restricting form drag strictly to narrow throats (< 1,600 m) with wetting/drying mudflats cut Benicia EC RMSE from 9,175.8-9,848.0 uS/cm down to 5,570.2 uS/cm (-49.3% vs 1D 10,976.1 uS/cm).

Columbia River vs live 3D SSCOFS (C46): Fixing the 470-vs-440 sv.points() buffer width revealed zero-Columbia-fitted Sturgeon (manning = 0.026 from Rhine-Meuse) scored 0.1040 m RMSE at Astoria (beating live 3D SSCOFS 0.1448 m by 28.2% and NOAA Harmonics 0.1976 m by 47.4%) and 0.2078 m at St Helens (-34.3% vs legacy n = 0.038).

Shallow-bay mudflat exposure heat (C34 win + C42 refinement, #296, #297): Following C34's 31.5% Benicia temperature RMSE reduction (0.956 -> 0.655 degC), gating 5-band mudflat heating by tide submergence halved Sep 2024 Mallard heatwave warm bias (+0.275 -> +0.130 degC, RMSE 0.410 degC) and cut Jersey Point RMSE by 38.6% (2.264 -> 1.391 degC).

Rotterdam wet-winter 3L coupling (C43, #299): Safeguarded Vector Anderson AA(m=4) converged in 3.41-4.00 coupling iterations/step without scalar Picard's step-2,961 Newton divergence, and finite initial layer interfaces [-3.5, -6.75 m] reduced wet-winter chloride RMSE from 673.5 to 634.0 mg/L, isolating the remaining runtime to DX = 200 m internal baroclinic substeps.

## Physics

Multi-layer baroclinic exchange with throat-gated symmetric bend/squeeze drag, Central-Bay Helmholtz branching with elevation-gated wetting/drying mudflats, SI air-water-mudflat thermal budgets, and Albertson frictional ebb-jet spreading resolve the dominant physical bottlenecks exposed by the 14-day multi-region bakeoff.

## Prediction

Wave 5 fixes cut 14-day SF Bar wave RMSE by 71.7% (1.5217 -> 0.4301 m), Columbia Bar wave RMSE by 16.8% (0.6798 -> 0.5657 m), Benicia Strait salinity RMSE by 49.3% vs 1D (10,976.1 -> 5,570.2 uS/cm), Richmond stage RMSE to 0.0394 m (beating live 3D SFBOFS 0.0581 m), Port Chicago stage RMSE by 51.7% (0.3861 -> 0.1864 m), and confirmed Astoria Columbia tide RMSE of 0.1040 m (beating live 3D SSCOFS 0.1448 m by 28.2%).

## Decision

Keep tag v1.3.0 immutably tied to the C34 dataset and integrate verified Wave 5 fixes into production code via issues #298, #299, and #300 alongside #294-#297.

## Limitations

Redwood City (9414523) inside deep South SF Bay exhibits 1.358x quarter-wave tidal amplification relative to Golden Gate versus 1.073x in a uniform 2-reach branch, requiring a converging funnel or 2D mesh.

Wet-winter Rotterdam 3L stratification collapsed when initialized with pinched [-1e4, -1e4] bottom interfaces under high Rhine flood outflow and took 14-24 min under scalar Picard port iteration; safeguarded Vector Anderson AA(m=4) and finite initial layer depths are under test in C43 (#299).

## Reproduction

Inspect tools/validation/grand_last14days_all_published_regions_c34_20261208/evidence/summary.json and tools/validation/wave5_bakeoff_remediation_20261209/evidence/c41_summary.json through c46_summary.json.

## Record history

- 2026-12-09 · Completed C34 14-day multi-region benchmark and tagged immutable release v1.3.0 (99634e0f).
- 2026-12-09 · Executed Wave 5 root-cause & remediation campaigns C41-C46 on runpod-bay and filed production integration issues #298-#300.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bakeoff-14day-postmortem-and-wave5-remediation-20261209.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bakeoff-14day-postmortem-and-wave5-remediation-20261209.json)
