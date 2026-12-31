# Surveyed cross sections above Shag Slough

Changing the channel geometry moved the result. Moving the same borrowed profile onto a finer numerical grid made very little difference. Both surveyed versions improve flow and timing at Shag and Ryer. Both still miss Steamboat. All three assume that one third of the Liberty area curve operates through the new northern compartment. The separate liberty-surface study found a much smaller footprint there, so this is deliberately a controlled test of channel geometry alone.

## Geometry

At mean tide the distributed form represents 99.2% of mean area and 101.9% of surveyed effective friction. The single equivalent section matches both by design there. At low tide the distributed resistance is 15.6% high and the equivalent 18.0% low. Agreement at the design level is insufficient.

An independent spatial omission check used only two out of every three sections to reconstruct the 21 others. Mean absolute errors in area were 43.20 m² and 49.24 m² against an average measured section of 146.03 m². Distributed and equivalent resistance were respectively 44% and 33% low on average in that test. Individual sections remain uncertain. The network check uses all 63 eligible observations in both variants. The omitted cross sections test the geometry method. None of the six river periods is an independent validation window.

## River consequences

For the mapped Prospect plus wetland test, October and November discharge errors in m³/s are shown below. Each value is root mean square error against identical measurements. The original and the archived DSM2 share the archived hydraulic forcing. Eligibility and exact denominators vary by site. Later coverage at Steamboat is limited to two periods and Delta Cross Channel to one.

| Gauge | Original | DSM2 | Distributed | Equivalent |
| --- | ---: | ---: | ---: | ---: |
| Delta Cross Channel | 49.61 | 50.80 | 65.18 | 65.07 |
| Freeport | 120.37 | 120.42 | 116.04 | 116.08 |
| Below Georgiana | 69.88 | 69.99 | 71.62 | 71.58 |
| Georgiana | 18.90 | 18.93 | 22.19 | 22.13 |
| Miner | 98.73 | 98.72 | 28.50 | 28.46 |
| Ryer Ferry | 567.51 | 567.81 | 207.45 | 209.17 |
| Above Delta Cross Channel | 73.00 | 73.15 | 74.77 | 74.79 |
| Shag at CDEC position | 94.95 | 94.95 | 31.28 | 31.05 |
| Shag at alternate position | 91.36 | 91.36 | 28.48 | 28.05 |
| Steamboat | 41.55 | 41.60 | 44.37 | 44.31 |
| Sutter | 48.02 | 47.98 | 29.05 | 29.14 |

The two Shag rows use the same gauge. The alternate is a sensitivity. Among ten independent site series, all ten level errors improve and five flow errors worsen. The original coarse donor and its same-shape mesh control yielded Shag flow errors of 36.33 and 36.32 m³/s. Refinement alone explains little.

Discharge near a high Prospect stage also matters. With the same 345 Sutter and 340 Miner readings used in prospect-device-network, the distributed case reduces Sutter error from 47.21 m³/s on the paired wetland control to 38.41. Miner falls from 56.91 to 49.76. These tests omit the additional crest overflow. Strong-current sign misses at Sutter fall from 955 in the original to 236 and 242. Steamboat sign misses also fall, yet its mean absolute phase error on the twice-daily tide grows from 38 to 45 minutes and its amplitude error almost doubles. More correct signs alone do not imply better flow.

At Shag the original average absolute timing error on the main twice-daily wave was 92.9 minutes. The distributed and equivalent geometries reduce it to 8.5 and 5.3 minutes. Ryer falls from 33.2 to 4.5 and 4.7 minutes. In the two earlier falsification windows, a potentially false Prospect activation sends Miner from 24.55 to 108.99 and 109.17 m³/s. These runs do not support a generic new contact or a guessed activation date. Their better timing does justify resolving site-specific flow routes with independently dated evidence.

## What the files show

* geometry.csv, withheld_sections.csv and eligible.json cover the static preflight. mesh.csv separates numerical resolution from channel profile at each station and level.
* The three subdirectories contain the same evidence on different geometry. Receipt records include both arms, maximum head error and opposing pressure, reservoir volumes, contact peaks, cumulative residuals and internal cancellation. Each successful simulation has a projection fingerprint. No route was scored after a failed budget.
* The stations, pooled, tides and omitted tables cover every supported period, both meter positions and leave-one-start-out checks. The network and margins files report geographic losses as well as gains. high.csv uses the earlier prospect-device-network clock and fixed native level at node 307. In the verdict, protected requires local improvement, both Ryer tests and every guard. An empty comparison is insufficient to pass.

## Private reproduction

Use the original ryer-network environment, study import paths and the six station support files. Run section_run.py geometry RAW. For each of distributed, equivalent and mesh, run section_run.py BASE REFERENCE RAW VARIANT DAY:METHOD ... using every pair of the six open starts and stair, redistribute, combined, coupled. Run grade_sections.py PRIVATE LAB216 REFERENCE SPUR_SCORE ISLAND_RUNS RAW SCORE after all trajectories are locked. For each variant call high_stage.high_scores with that variant's RAW folder, REFERENCE, SPUR_SCORE, PRIVATE, LAB216 and its SCORE folder, all as paths. Retain only the summarized CSV and JSON files in the same relative locations. Run verify_sections.py and verify_high_stage.py. No binaries, individual readings or trajectory archives are included.
