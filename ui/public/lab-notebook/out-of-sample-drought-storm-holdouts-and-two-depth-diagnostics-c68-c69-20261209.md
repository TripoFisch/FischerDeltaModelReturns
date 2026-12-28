# Out-of-sample drought & winter-storm holdout validation across SF Bay-Delta and Rotterdam, plus two-depth Benicia & Lekhaven vertical diagnostics (C68-C69)

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/out-of-sample-drought-storm-holdouts-and-two-depth-diagnostics-c68-c69-20261209.html) · Forecast verification · 2026-12-09 · completed

Tested the frozen v4 candidates (zero parameter adjustments) across four untouched historical hydrological extremes with 25-hour tidal-block bootstrap 95% confidence intervals (C68), followed by paired two-depth vertical diagnostics at USGS 11455780 Benicia (71 ft & 19 ft above bed) and Rijkswaterstaat Lekhaven (-2.5 m & -7.0 m, C69). In SF Bay-Delta, frozen C64b beat 1D on all 4 inland stations in both extremes — reducing 4-inland RMSE by 28.3% (2,825.6 -> 2,025.7 uS/cm; 5-station -34.0%, 4,121.8 -> 2,721.0 uS/cm; Antioch -750.4, Jersey -529.8 uS/cm) in the Sep 2022 drought and by 77.7% (1,379.2 -> 308.2 uS/cm, all four 95% CIs excluding zero) in the Feb 2024 atmospheric-river flood — and beat the 5-station 1D benchmark across all 3/3 windows under geometric fractional-depth (sigma = 71/80) Benicia sampling while isolating Days 10-14 Carquinez bottom-toe flushing arrest. Frozen combined wave-current + ETM turbidity cut untouched Feb 2024 storm RMSE from 31.96 to 28.00 NTU (r: 0.453 -> 0.649). In Rotterdam, frozen v4_arm8 beat v4_arm2 by -7.7% (1,175.0 -> 1,084.0 mg/L, stratification RMSE 402 -> 373 mg/L, 107.9% ebb harbour salt release, -19.1% Days 5-14 post-turnover Beerenplaat gain) in the Oct 2022 Rhine drought and by -7.4% (1,819.5 -> 1,685.0 mg/L, stratification RMSE 1,282 -> 1,176 mg/L) in Sep 2026 low-flow, while C69 bracketed Lekhaven deep salt intrusion between 3-layer-open (arm8) and surface-only (arm9, Nov RMSE 465.0 mg/L, Willmott 0.684) inland river-port partitioning.

## Question

Do the promoted K_baro = 0 branched inland reach (C64b), combined wave-current + ETM sediment model (C67b), and corrected per-layer signed mouth + spun-up harbour configuration (v4_arm8) hold their accuracy gains without retuning on unseen multi-year droughts and atmospheric-river winter floods, and what explains the remaining vertical salinity residuals at Benicia and Lekhaven?

## Method

Executed C68 across four untouched 14-day windows (1,344 quarter-hour evaluation steps after 384 spin-up steps) using frozen wheel_biowaves_v4 parameters and 400-replicate 25-hour block-bootstrap confidence intervals.

Rescored frozen C64b against both upper (71 ft above bed, sigma = 0.8875) and lower (19 ft above bed, sigma = 0.2375) USGS 11455780 Benicia sensors across all three windows and storm limbs, and ran C69 measuring Lekhaven's same-layer squared-stratification-error fraction, gross/net mouth bottom salt transport, Days 1-4 vs Days 5-14 harbour turnover persistence, and surface-only inland river inflow (arm9).

## Measured

16,128 out-of-sample quarter-hour CDEC/USGS Bay-Delta EC & turbidity observations (Sep 2022 drought & Feb 2024 storm, including dual-elevation USGS 11455780 sensors) plus 28 days of multi-depth Rijkswaterstaat Rotterdam chloride across Oct 2022 drought and Sep 2026 low-flow.

## Results

SF Bay-Delta drought & storm holdouts (C68 + fractional-depth rescore): In Sep 2022 drought (Q_Sac = 271.2 m3/s), frozen C64b beat 1D at all 5 stations (5-station 4,121.8 -> 2,721.0 uS/cm, -34.0%; Antioch -750.4, CI [-1,265.2, -193.9]; Jersey -529.8, CI [-896.1, -86.7]). In Feb 2024 flood (Q_Sac = 1,538.5 m3/s), 4-inland RMSE fell 77.7% (1,379.2 -> 308.2 uS/cm; Mallard 891.0, Antioch 165.4, Jersey 110.6, Emmaton 66.0). Under sigma = 71/80 fractional depth, C64b beat the 5-station 1D mean in all 3/3 windows while lower-sensor (19 ft) storm limbs matched Days 1-3 (18,011 vs 19,608) and Days 4-9 peak (13,175 vs 13,141 uS/cm) before revealing Days 10-14 bottom flushing arrest (14,018 vs 1,542 uS/cm).

Untouched Feb 2024 storm turbidity holdout: Frozen wave-current shear + ETM import reduced RMSE from 31.96 to 28.00 NTU (-12.4%) and lifted correlation from 0.453 to 0.649 (3.62e-16 mass closure), with 81.8% of remaining MSE in mean watershed storm washload supply (9.79 vs 35.12 NTU).

Rotterdam holdouts, post-turnover persistence & river-port bracket (C68, C69): Frozen v4_arm8 lowered Oct 2022 drought median RMSE 1,175.0 -> 1,084.0 mg/L (stratification 402 -> 373 mg/L, -87.2M psu*m3 net harbour salt release, Days 5-14 Beerenplaat 416.5 -> 336.9 mg/L, -19.1%) and Sep 2026 low-flow 1,819.5 -> 1,685.0 mg/L (stratification 1,282 -> 1,176 mg/L). Same-layer occupancy explained 24.8% (Nov) and 53.7% (Oct 2022) of arm8's Lekhaven squared stratification error; surface-only river inflow (arm9) cut Nov RMSE to 465.0 mg/L (Willmott 0.684) and flipped deep Lekhaven bias from -962/-1,148 to +483/+498 mg/L while leaving upper -2.5 m bias near -649/-955 mg/L.

## Physics

Out-of-sample conservation-law generalization across 6x river discharge swings (Sacramento 271 to 1,679 m3/s; 2022 European Rhine drought), harbour salt drawdown and post-turnover ebb release, geometric fractional-depth (sigma = z_above_bed / H) observation mapping across scour-hole vs width-averaged bathymetry, and inland river-port vertical inflow partitioning.

## Prediction

With zero retuning, C64b beats 1D across all 4 inland Delta gauges in both Sep 2022 drought (-28.3%) and Feb 2024 flood (-77.7%) and beats the 5-station 1D mean in all 3/3 windows under sigma = 71/80 Benicia upper-sensor mapping (3,166.1 vs 3,280.1; 2,736.5 vs 4,121.8; 2,123.6 vs 2,131.5 uS/cm); Feb 2024 storm turbidity correlation rises from 0.453 to 0.649 (-12.4% RMSE); and Rotterdam v4_arm8 beats v4_arm2 in both Oct 2022 drought (-91.0 mg/L, -7.7%) and Sep 2026 low-flow (-134.5 mg/L, -7.4%) with persistent Days 5-14 post-turnover gains.

## Decision

Retain frozen C64b and v4_arm8 as production defaults on main; target next vertical refinements at late-flood (Days 10-14) Carquinez bottom-layer flushing, nonlinear first-flush river watershed SSC rating curves during >1,500 m3/s storms, and upper/middle inland river-port discharge splitting at Rotterdam (C70).

## Limitations

Sustained multi-week flood outflows (>1,600 m3/s in Days 10-14 of Feb 2024) require stronger seaward Carquinez bottom-wedge flushing.

Linear river SSC rating curves under-predict convex first-flush watershed sediment supply during atmospheric-river floods, and upper-column Lekhaven salt delivery remains ~650-950 mg/L fresh regardless of deep wedge position.

## Reproduction

Inspect tools/validation/wave10_to_wave13_math_review_and_holdouts_20261209/evidence/c68_*.json, c69_*.json, and benicia_3window_fractional_depth_rescore.json.

## Record history

- 2026-12-09 · Completed C68 out-of-sample drought/storm holdouts, C69 Lekhaven/turnover diagnostics, and 3-window dual-sensor Benicia fractional-depth rescore.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/out-of-sample-drought-storm-holdouts-and-two-depth-diagnostics-c68-c69-20261209.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/out-of-sample-drought-storm-holdouts-and-two-depth-diagnostics-c68-c69-20261209.json)
