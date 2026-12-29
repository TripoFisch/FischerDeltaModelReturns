# Does a more physical inlet improve the Eastern Scheldt?

**The wider opening helped upriver, but the barrier alone did too little at Marollegat and made the inside observation at Roompot worse.** Holding the coefficient at 0.82 and changing the complete geometry gives the most credible follow-up. We withhold an operational change.

![Ordinary and storm stage errors in centimetres](replay.png)

## Where the data start

The [previous control](../scorecard_20261225/zeeland.py) used a 300 s step and linear interpolation to read 600 s records. Its first 79 hours in the ordinary run inherited a constant exterior level, including 31 hours in the nominal scoring window. A measured exterior tide was unavailable for that interval. Scoring Stavenisse or Marollegat against that artificial boundary can amplify their errors. The pre-existing [results](../scorecard_20261225/evidence/zeeland.json) and raw station records are unchanged.

| Support | Sample count per gauge | Equal station error |
| --- | ---: | ---: |
| Earlier ordinary comparison, including target interpolation and initial held boundary | 3,661 to 3,951 | 65.24 cm |
| Exact target readings, including initial held boundary | 1,831 to 1,976 | 65.27 cm |
| Exact common clock, ordinary, legacy initialization | 1,831 of 2,017 | 54.78 cm |
| Exact common clock after restarting at exterior availability and allowing 48 h | 1,543 of 1,543 | 54.20 cm |
| Storm Pia, exact common clock | 361 of 361 | 49.14 cm |

The old interpolation scores at each gauge agree with the independently extracted component to within 0.1 mm. Excluding the unsupported period changes which readings are compared. **That is a change in support, not a gain in physics.** After the 48-hour delay, the resulting control is within 0.001 mm of the original run when scored only over the same hours. The common ordinary mask covers 90.78% of a nominal fortnight. There is no fully driven 14-day verdict.

The ordinary records span 25 November 2026 07 UTC to 8 December 00 UTC at all four stations. The restart uses the first 48 hours only for stabilization and scores 27 November 07 UTC through 8 December 00 UTC. The earlier 24 November start remains in the [legacy ledger](control-ordinary-300.json). Pia starts at 20 December 2023 00 UTC and scores from 21 December 00 UTC through 23 December 12 UTC. These intervals overlap earlier development work. All targets are measured inside levels. Only the exterior series drives the water.

## Every alternative on the same clocks

Values below are centimetres of RMS error at exact readings. Compute that error separately at each site, then average the three numbers equally. The code 00 column keeps only pairs with that suffix at both gauges. A positive worst change means the largest station regression relative to the current model. Negative means every gauge improved. Only carry the exterior on exact pairs as an explicit measurement control.

### Continuous ordinary tide

| Device or control | Roompot | Stavenisse | Marollegat | Mean | Code 00 | Worst change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exterior copied inland | 37.81 | 50.94 | 65.29 | 51.35 | 51.55 | — |
| Current | 17.90 | 34.50 | 110.20 | 54.20 | 54.43 | — |
| Overhead beam only | 18.11 | 34.91 | 110.28 | 54.44 | 54.66 | 1.19% |
| Open width and sill only | 18.71 | 26.33 | 107.89 | 50.98 | 51.19 | 4.52% |
| Width, sill and beam | 18.56 | 26.64 | 107.98 | 51.06 | 51.27 | 3.65% |
| Unit coefficient only | 17.82 | 28.18 | 108.48 | 51.50 | 51.71 | -0.45% |
| Geometry and unit | 22.08 | 21.83 | 106.33 | 50.08 | 50.28 | 23.32% |
| Geometry and 0.92 | 20.47 | 23.70 | 107.00 | 50.39 | 50.60 | 14.34% |
| 17,900 m² and unit | 22.41 | 21.47 | 106.20 | 50.02 | 50.23 | 25.16% |
| Shift down 10 cm | 22.28 | 21.60 | 106.25 | 50.04 | 50.24 | 24.43% |
| Shift up 10 cm | 21.87 | 22.07 | 106.41 | 50.12 | 50.32 | 22.17% |
| Three gaps, high side | 22.10 | 21.81 | 106.32 | 50.08 | 50.28 | 23.45% |
| Three gaps, mean | 21.83 | 22.11 | 106.42 | 50.12 | 50.32 | 21.91% |
| Three gaps, low side | 21.53 | 22.45 | 106.52 | 50.17 | 50.37 | 20.28% |

### Storm Pia

| Device or control | Roompot | Stavenisse | Marollegat | Mean | Code 00 | Worst change |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Exterior copied inland | 67.79 | 71.46 | 77.49 | 72.25 | 72.37 | — |
| Current | 30.32 | 30.99 | 86.12 | 49.14 | 49.12 | — |
| Overhead beam only | 28.64 | 30.90 | 86.17 | 48.57 | 48.54 | 0.05% |
| Open width and sill only | 33.62 | 28.00 | 84.28 | 48.63 | 48.64 | 10.89% |
| Width, sill and beam | 31.82 | 27.47 | 84.29 | 47.86 | 47.86 | 4.96% |
| Unit coefficient only | 32.53 | 28.48 | 84.74 | 48.58 | 48.58 | 7.27% |
| Geometry and unit | 35.06 | 26.59 | 83.09 | 48.24 | 48.26 | 15.61% |
| Geometry and 0.92 | 33.68 | 26.81 | 83.56 | 48.02 | 48.03 | 11.09% |
| 17,900 m² and unit | 35.30 | 26.55 | 83.00 | 48.28 | 48.30 | 16.43% |
| Shift down 10 cm | 35.10 | 26.52 | 83.03 | 48.22 | 48.23 | 15.77% |
| Shift up 10 cm | 35.00 | 26.66 | 83.15 | 48.27 | 48.29 | 15.44% |
| Three gaps, high side | 35.08 | 26.59 | 83.08 | 48.25 | 48.27 | 15.71% |
| Three gaps, mean | 35.04 | 26.67 | 83.13 | 48.28 | 48.29 | 15.56% |
| Three gaps, low side | 34.99 | 26.76 | 83.18 | 48.31 | 48.33 | 15.40% |

## Why the results matter

The 62-span opening with the beam and original coefficient cut continuous mean error 5.80% and storm mean error 2.61%. Both ordinary halves improved, as did pairs on the rising and falling exterior tide. This holds when code 25 is removed from the paired evaluation. The exterior series itself is unchanged, so those flagged observations can still influence the simulation. On the incomplete legacy calendar the same geometry increased the Roompot error by **5.43%**, above the 5% ceiling. The larger apertures with the laboratory coefficient all clearly failed that ceiling. Half-size steps preserve the trade-off.

During the control's closed period, the new geometry made the three-station error **worse**, 41.17 to 46.04 cm. During open hours the error changed from 48.42 to 46.38 cm. The closure dates are identical for this pair, from 21 December 19:20 UTC through 22 December 00:45 UTC at the main step. There is no leakage. The difference comes from the changed state of water in the basin, including conditions before closure. Comparing these intervals separately matters. RMS within subsets and an average across gauges do not combine as a simple average over hours. No earlier warning or modified gate policy was used.

At Marollegat, the largest measured ordinary tide reaches 2.33 m. The current model's corresponding window maximum reaches only 1.35 m and occurs 160 minutes later. A geometry-only correction still leaves 108 cm RMS error. The built channel from Stavenisse to Marollegat has **11 of 12 cross sections flagged unsurveyed**, and its two candidate gauge locations project to the same section. The next independent test should recover the real flow path, separate channels and flats, and measure travel time and tidal storage. A change in gate coefficient is a poor substitute.

## What was held fixed

The complete connected graph has seven junctions, four channels, three pools and two gates, including Veerse Meer and Zandkreeksluis. Channels and their section order, basin openings, roughness, the 2.75 m closure trigger, one-hour minimum shut time, datum and initial state calculation are preserved in the [component](zeenetwork.py). The two Marollegat entries generate the same sample and do not count twice. Configured and observed coordinates differ. [Input identities and positions](replay-inputs.json) include RWS coordinates from the storm source and all assigned model locations.

The ordinary archive contains metres but lacks its own datum field. We rely on the network's NAP convention. Those readings are labeled unchecked. The Pia files explicitly identify NAP and centimetres. The UTC+01 offsets match independently parsed epochs, and all archived sequences are regular at ten minutes within their covered periods. Identical values around tidal extrema last at most 30 minutes at the exterior. Code 25 is retained and tested separately without declaring failure. The [availability plan](dutch-zeeland-support-plan.md) distinguishes missing history, exact targets and unsupported exterior readings. During initialization the native driver averages the first day's forced levels and ramps over six hours. No calculation here represents an issued forecast.

## Device and solver

The [native law](../../../crates/fdmr-math/src/saint_venant/gate.rs) uses the higher water surface above the sill, limited by a specified opening height, and a signed square-root pressure response. The original multiplier operates on an uncapped 1,800 m width with sill at −7.5 m. Here 62 × 39.5 m yields 2,449 m net width. The primary sill corresponds to 17,600 m² below approximate mean level at that width. The +1 m overhead beam limits the active height. The two level shifts move the sill and beam together. The original and revised geometries are equivalent rectangles, not detailed representation of individual bays.

The [parallel tests](barrier.py) distribute the net area across three gaps with independent measured model coefficients for ebb and flood. Each opening contributes the area above its approximate sill at the higher, average or lower of two beam-limited levels. A ratio calculated from the model's prior step rescales the native high-side opening. The solver still updates both discharge and pressure implicitly. Both nodes share one flow. No measured target controls the ratio.

Across 78 main solves the largest channel-to-gate continuity discrepancy was below 10⁻¹² m³/s. Summed storage drift over the checked step pairs stayed below 2 × 10⁻¹¹ of a representative half-tide exchange. Every simulation had zero closed flow and no adverse gate work below −1 W. This is numerical mass consistency, not a measured discharge check. The actual ordinary control exchange is only about 547 million m³ per half tide. The historical post-construction figure of about 880 million m³ is useful context, with a different tide and era.

### Precision at slack water

Reevaluating the device formula directly showed a worst instantaneous discrepancy of 46.79 m³/s in the main series. The [separate precision test](dutch-zeeland-convergence-plan.md) kept 300 s steps, both fully supported windows, the current control and four alternatives. The large discrepancy was concentrated where the head was below 0.1 mm. Outside that range the worst was 0.21 m³/s. Tightening the numerical tolerance from 10⁻⁴ to 10⁻⁶ reduced the overall maximum to 0.037 m³/s, and 10⁻⁸ brought it below 0.000001 m³/s. At the worst step the head was under 0.0001 mm. The computed −19.20 m³/s and reevaluated +27.59 m³/s even had opposite signs. Three case-steps at default tolerance breached the extra sign diagnostic in these ten runs, defined by adverse head times flow exceeding 0.000001 m⁴/s. None did at either tighter tolerance. These small numerical reversals are relevant for subsequent tracer transport checks. No station RMS changed by 0.000001 m. Order, fixed-step closure times and the local screens all remained the same. The gate trade-off survives. [Detailed precision output](convergence.json) and [precision checks](precision-checks.txt) retain those 30 tests.

## Ledgers

| Window | Current 300 s | Alternatives 300 s | Current 150 s | Alternatives 150 s |
| --- | --- | --- | --- | --- |
| Original | [Control](control-ordinary-300.json) | [Cases](barriers-ordinary-300.json) | [Control](control-ordinary-150.json) | [Cases](barriers-ordinary-150.json) |
| Fully supported | [Control](control-continuous-300.json) | [Cases](barriers-continuous-300.json) | [Control](control-continuous-150.json) | [Cases](barriers-continuous-150.json) |
| Pia | [Control](control-pia-300.json) | [Cases](barriers-pia-300.json) | [Control](control-pia-150.json) | [Cases](barriers-pia-150.json) |

Each file includes signed bias, absolute and centered errors, paired high and low levels, time of the first occurrence of each window extreme, exact support and per-method solver diagnostics. Window maxima can fall on different tides. Their clock gap does not by itself measure a phase lag. The discharge sign is positive seaward, while the direction panels use the sign of the preceding measured change in exterior stage. Actual local currents may reverse at a different time.

[Screening comparisons](screen.json) · [Measured geometry sources](archives.md) · [Reproduction guide](reproduce.md) · [Study overview](README.md)
