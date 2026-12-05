# Martinez filtering and observation cadence: completed comparison

Preserving native 15-minute Martinez observations with the fixed gap-aware screen modestly improves aggregate daily-mean error in all four reused cases. The gain is concentrated near Port Chicago: 13 of 32 station-event MAEs improve and 19 worsen. None of those local harms reaches the predeclared material threshold, but they are real changes, and interior aggregate error increases in three cases. This is a useful boundary-data candidate, not a general Delta accuracy breakthrough or operational forecast validation.

No production adapter, calibration, geometry or deployment changed. The same old-source initial state and exact hydraulic arrays were used in every branch. All four frozen controls reproduce the earlier own-water trajectories exactly; all observations, timestamps and non-Martinez sources pass parity checks.

## What was fixed before scoring

Five branches were declared: the old frozen boundary; rebuilt hourly primary data with the existing filter; hourly range-only data; native 15-minute data with a gap-aware inherited 500 uS/cm filter; and native 15-minute range-only data. Range-only branches retain spike suspects as diagnostics. The 500 threshold is inherited, not scientifically validated or selected by these target scores. Every source flag and individual QC/fill decision is archived. All retrieved flags were blank; that does not independently certify valid physics.

The candidate evaluates the isolated-point screen only when both hard-valid neighbors are exactly 15 minutes away. The historical screen can use the following reading. Filling keeps the existing six-hour interpolation rule and carry-forward outside it; six hours is not a maximum hold duration. Native instantaneous values are held on the five-minute solver clock, with no fitted lag or concentration multiplier. Initial inventory is unchanged; only Martinez concentration after the origin changes.

All four 14-day windows and all eight targets have been reused. Known future forcing and latest-revised observations make this a conditional historical experiment, not an as-issued 14-day forecast. The old depth-averaged geometry remains.

## Aggregate scores and controls

Aggregate absolute error of accepted station-day means, uS/cm. Each row uses one shared model-only mask. At least 48 of 96 common quarter-hours are required per day.

| Window | Frozen | Rebuilt H | H range | 15m gap-aware | 15m range | Raw QUAL | Our/HYDRO |
|---|---:|---:|---:|---:|---:|---:|---:|
| oct03 | 827.922 | 827.922 | 837.124 | 823.715 | 820.577 | 815.651 | 827.395 |
| reserved_oct18 | 591.128 | 591.128 | 591.008 | 581.996 | 575.727 | 583.687 | 590.360 |
| nov02 | 610.151 | 608.613 | 614.763 | 598.773 | 595.727 | 600.738 | 609.992 |
| storm_nov17 | 523.133 | 519.566 | 531.536 | 512.118 | 509.199 | 529.647 | 526.888 |

Native gap-aware changes versus frozen are -4.207, -9.132, -11.378 and -11.015 uS/cm, or 0.51%, 1.54%, 1.86% and 2.11% improvement. Three meet the fixed aggregate material threshold (at least 1 uS/cm and 1%); the first does not. Removing the hourly filter alone materially harms October 3 and the storm relative to frozen. At the same range-only checks, preserving 15-minute cadence improves aggregate MAE by 16.55, 15.28, 19.04 and 22.34 uS/cm relative to hourly sampling, while retaining local harms.

The hourly reconstruction differs from frozen by only about 0.000003 uS/cm aggregate MAE in October. Its November improvements of 1.538 and 3.567 uS/cm belong to the unresolved revision/ingestion-history bracket, not a pure filter effect. The earlier 57 unexplained common-support November hourly differences remain unresolved.

Native gap-aware beats this old-boundary raw QUAL reference in three absolute-error aggregates, but QUAL was not rerun with the changed Martinez input. This is a different-forcing whole-path comparison, not an equal-input solver victory. Relative daily error remains worse than raw QUAL in all four cases; against frozen it worsens slightly in the first October case (30.9560% to 30.9795%).

Model-only common sample totals are 10,661; 10,646; 10,629; and 10,519. Accepted station-days are 112, 112, 112 and 110; the same two Bacon Island storm days remain excluded by the fixed coverage rule. No candidate missing values censor observations.

The separate causal-baseline panel has 10,596; 10,512; 10,203; and 10,492 common samples. Its aggregates must not be paired with the preceding table. The 25-hour mean and previous-day-repeat baselines beat every new boundary branch in the first three cases; all model branches beat those two baselines in the storm. Persistence beats them in the first two cases and loses in the last two. Full values and exact masks are retained.

## Every station and regional harm

Changes below are candidate minus frozen daily MAE, uS/cm; positive means worse. This table preserves small harms as well as material changes. Numerical noise in the rebuilt October control is displayed as 0.000.

| Window | Station | Frozen MAE | Rebuilt H delta | H range delta | 15m gap-aware delta | 15m range delta |
|---|---|---:|---:|---:|---:|---:|
| oct03 | Old R at Bacon Island | 190.745 | 0.000 | -0.025 | +0.022 | +0.025 |
| oct03 | Middle R at Middle River | 54.349 | 0.000 | -0.001 | +0.001 | +0.001 |
| oct03 | San Joaquin R at Prisoners Point | 30.561 | 0.000 | -0.004 | +0.004 | +0.004 |
| oct03 | Sacramento R at Port Chicago | 2532.357 | 0.000 | +84.553 | -44.268 | -72.694 |
| oct03 | Sacramento R at Collinsville | 879.396 | 0.000 | -4.187 | +0.281 | +1.194 |
| oct03 | Sacramento R at Emmaton | 930.797 | 0.000 | -1.469 | +2.561 | +3.133 |
| oct03 | San Joaquin R at Antioch | 1550.154 | 0.000 | -4.882 | +7.308 | +9.063 |
| oct03 | San Joaquin R at Jersey Point | 455.019 | 0.000 | -0.371 | +0.435 | +0.508 |
| reserved_oct18 | Old R at Bacon Island | 88.196 | 0.000 | 0.000 | +0.002 | +0.006 |
| reserved_oct18 | Middle R at Middle River | 51.977 | 0.000 | 0.000 | 0.000 | 0.000 |
| reserved_oct18 | San Joaquin R at Prisoners Point | 44.637 | 0.000 | 0.000 | +0.001 | +0.002 |
| reserved_oct18 | Sacramento R at Port Chicago | 2910.659 | 0.000 | -1.009 | -72.939 | -122.777 |
| reserved_oct18 | Sacramento R at Collinsville | 448.686 | 0.000 | +1.114 | -4.272 | -10.478 |
| reserved_oct18 | Sacramento R at Emmaton | 586.988 | 0.000 | -0.305 | +1.073 | +2.763 |
| reserved_oct18 | San Joaquin R at Antioch | 459.828 | 0.000 | -0.730 | +2.983 | +7.002 |
| reserved_oct18 | San Joaquin R at Jersey Point | 138.056 | 0.000 | -0.029 | +0.095 | +0.267 |
| nov02 | Old R at Bacon Island | 121.533 | 0.000 | -0.016 | -0.009 | -0.004 |
| nov02 | Middle R at Middle River | 77.741 | 0.000 | 0.000 | 0.000 | 0.000 |
| nov02 | San Joaquin R at Prisoners Point | 67.291 | 0.000 | -0.005 | -0.003 | -0.001 |
| nov02 | Sacramento R at Port Chicago | 2175.301 | -12.391 | +82.387 | -73.318 | -108.651 |
| nov02 | Sacramento R at Collinsville | 651.295 | +0.075 | -26.501 | -9.200 | -2.524 |
| nov02 | Sacramento R at Emmaton | 785.127 | +0.001 | -5.242 | -2.588 | -1.457 |
| nov02 | San Joaquin R at Antioch | 792.070 | +0.013 | -13.470 | -5.770 | -2.678 |
| nov02 | San Joaquin R at Jersey Point | 210.849 | 0.000 | -0.253 | -0.138 | -0.076 |
| storm_nov17 | Old R at Bacon Island | 98.184 | 0.000 | -0.010 | -0.002 | +0.001 |
| storm_nov17 | Middle R at Middle River | 83.456 | 0.000 | 0.000 | 0.000 | 0.000 |
| storm_nov17 | San Joaquin R at Prisoners Point | 50.248 | 0.000 | +0.001 | 0.000 | 0.000 |
| storm_nov17 | Sacramento R at Port Chicago | 2684.608 | -27.729 | +60.733 | -90.711 | -112.354 |
| storm_nov17 | Sacramento R at Collinsville | 605.140 | -0.418 | +6.108 | +1.765 | +0.577 |
| storm_nov17 | Sacramento R at Emmaton | 165.886 | +0.007 | -1.258 | +0.144 | +0.334 |
| storm_nov17 | San Joaquin R at Antioch | 237.098 | +0.117 | -0.074 | +2.133 | +1.943 |
| storm_nov17 | San Joaquin R at Jersey Point | 199.736 | 0.000 | +0.522 | +0.124 | +0.022 |

Across 446 accepted station-days, native gap-aware improves 157, worsens 254 and ties 35. Its five material station-event improvements include Port Chicago in all four windows; no station-event harm reaches the fixed threshold. The diagnostic 15-minute range-only branch has one material station-event harm versus frozen: Antioch in October 18, +7.002 uS/cm (+1.52%). The full daily, quarter-hour, flow-sign, week-one/week-two, tidal and regional results remain in the evidence, including every smaller harm.

| Window | Western frozen | Western 15m gap-aware | Interior frozen | Interior 15m gap-aware |
|---|---:|---:|---:|---:|
| oct03 | 1447.517 | 1433.708 | 456.166 | 457.719 |
| reserved_oct18 | 1315.444 | 1290.065 | 156.539 | 157.155 |
| nov02 | 1203.908 | 1175.539 | 253.897 | 252.713 |
| storm_nov17 | 1151.878 | 1122.277 | 134.790 | 135.255 |

The gap-aware branch passes the predeclared broad-promise reporting gate. That gate permits small local and regional harms and requires aggregate direction, not a material improvement in every case. Even the hourly reconstruction passes because October roundoff counts toward direction; neither a gate pass nor the higher range-only score proves scientific measurement validity.

## Emmaton remains a separate transport problem

The candidate changes Emmaton only slightly and does not repair its oversized, early tidal variation. Positive lag means model late; negative means early. These are fixed harmonic diagnostics, not lag corrections.

| Window | Frozen daily MAE | Candidate daily MAE | Frozen / candidate amplitude ratio | Frozen / candidate lag (h) |
|---|---:|---:|---:|---:|
| oct03 | 930.797 | 933.358 | 2.4168 / 2.4208 | -1.5772 / -1.5776 |
| reserved_oct18 | 586.988 | 588.061 | 2.2692 / 2.2705 | -1.9689 / -1.9693 |
| nov02 | 785.127 | 782.539 | 2.8620 / 2.8590 | -2.3097 / -2.3088 |
| storm_nov17 | 165.886 | 166.030 | 2.6345 / 2.6345 | -1.9636 / -1.9634 |

Emmaton centered RMSE worsens in the first two and storm cases and improves in November 2. Port Chicago centered RMSE improves in three cases but worsens in October 18 despite its improved daily mean. The next Emmaton numerical comparison therefore keeps this boundary experiment separate, so any numerical effect is identifiable.

## Physical accounting and observation support

All five branches have identical initial inventory. Martinez water exchange, including both tidal directions, is unchanged. Its gross incoming EC-volume rises by 1.800%, 2.108%, 1.749% and 2.516% with native gap-aware data. This is the measured flow-weighted input effect, not a prescribed multiplier; outgoing EC-volume and final stored inventory are recorded independently. Gross tidal inflow is not net freshwater discharge.

The largest network inventory residual, normalized by initial inventory plus gross incoming and outgoing EC-volume, is 1.645e-9, below the fixed 1e-6 gate. The maximum absolute residual is 474,393.359 EC*m3, or at most 4.550e-8 of initial inventory. The largest input-increment reconstruction discrepancy is 5.453 EC*m3, or 4.156e-14 of the declared input scale, below the 1e-9 gate. These proxy conductivity-volume quantities are not kilograms of salt; remaining numerical residuals are retained rather than forced to zero. No assimilation increment was applied.

QA counts below cover the entire fetched primary cache used for preparation, not just scored timestamps. Every rejected or filled row remains in the archived decisions. The fixed six-hour rule was preserved, so these are support descriptions rather than new fill acceptance limits.

| Preparation | Native slots | Raw rows | Hard-valid | Retained | Filled slots | Maximum fill age (h) |
|---|---:|---:|---:|---:|---:|---:|
| Rebuilt H | 2882 | 2881 | 2880 | 2311 | 571 | 5 |
| H range | 2882 | 2881 | 2880 | 2880 | 2 | 1 |
| 15m gap-aware | 11525 | 11521 | 11518 | 10187 | 1338 | 2.5 |
| 15m range | 11525 | 11521 | 11518 | 11518 | 7 | 1 |

The independent audit found a small reporting precision issue in water-only totals: the executed diagnostic sums float32 flow before multiplying by 300 seconds. For October 3 it reports 5,573,090,304 m3, while a float64 sum of the same saved flows gives 5,573,090,452.661 m3 (2.667e-8 relative rounding). The maximum incoming-water difference across cases is 8.628e-8 relative. The audit uses an explicit five-float32-epsilon tolerance for this water-only diagnostic; EC-volume integrals retain their stricter check. Model trajectories, scores and physical EC-volume ledgers are unaffected. A future implementation should accumulate diagnostic water sums in float64. This experiment's executed code and original reported totals remain unchanged.

## Decision and reproduction

Retain native-cadence, gap-aware preparation as a research candidate and reject blanket removal of the hourly screen. Before operational adoption, independently establish sensor QA/flag semantics and the local spike criterion, implement a declared latency and stale-data policy, and test previously unused events or prospective runs. Do not choose the range-only branch merely because its aggregate error is lower. Proceed with the separately frozen Emmaton numerical experiment; do not combine fixes before their individual effects are measured.

The independent NumPy audit passed 27,428 scalar checks: 544 station/branch panels, 7,582 accepted daily branch rows, 204 aggregate/region panels and 20 budgets, with zero unexplained discrepancies. It imports no research metric functions and records the water-only rounding allowance explicitly. Its [source](audit_martinez.py) and [receipt](independent-audit.json) are preserved.

Nine focused tests passed with the actual native module. The bounded one-CPU/8 GiB job completed successfully in 533.112 CPU seconds, with journal-rounded 1.1G peak memory. GEFS remained active; the worker was verified active afterward. No deployment was performed.

The plan was frozen before scores. Declaration signature: `3e26693bb1dd1d7b8b4d6928fc65692290a10940153c8fb193c7abd103121388`. Source archive SHA256: `907338c163d4c165dbc2c0ced4ff3a23980ba3ca9ba27a1115d28ec918567431`. The exact baseline is `b0f8f6534899b89f166c0e2260b6be4eb5fc0246`; the archive additionally includes this new research lane, so the baseline commit alone is not the executed source.

See [summary.json](summary.json) for the full station/regime metrics and budgets subset (a multi-megabyte JSON file), [execution-receipt.json](execution-receipt.json) for runtime and artifact hashes, [declaration.json](declaration.json) for all input/code/native hashes, [evidence-manifest.json](evidence-manifest.json) for the complete archive contents, and [evidence.tar.gz](evidence.tar.gz) for original arrays, all per-row QC/fill decisions, full scores and logs. [README.md](README.md) gives the exact reproduction commands.
