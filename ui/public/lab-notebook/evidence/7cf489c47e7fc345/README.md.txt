# Shag Slough, the upstream floodplain and Ryer Ferry

The old model ends two sloughs that meet in a stair-step channel north of Liberty Island. The channel on its own made the Shag error worse. Water passing that gauge has somewhere else to go. Giving the north of the already modeled island its own level and passage explained a much larger part of the tide. The combined wetlands then corrected much of the phase error farther down at Ryer, where water gathers from several branches. The terrain audit in the separate ryer-terrain entry challenges the first channel cross section, so these are mechanism tests.

## What happened to each station?

Later-window discharge RMSE in m³/s, same clocks and same stations for each column. CDEC locations throughout. Earlier runs are reported in the attached files. These are development replays. The same archival source forcing supports a controlled comparison. It has not been verified as available at each forecast issue time.

| Gauge | Pairs | Original | All wetlands with Prospect |
| --- | ---: | ---: | ---: |
| Delta Cross Channel (DLC) | 1,340 | 49.61 | 65.11 |
| Freeport (FPT) | 5,207 | 120.37 | 115.74 |
| Sacramento below Georgiana Slough (GES) | 5,185 | 69.88 | 70.89 |
| Georgiana Slough (GSS) | 5,356 | 18.90 | 22.62 |
| Miner (MIR) | 5,244 | 98.73 | 29.22 |
| Ryer Ferry (RYF) | 5,352 | 567.51 | 212.20 |
| Sacramento above Delta Cross Channel (SDC) | 5,253 | 73.00 | 74.76 |
| Shag Slough (SGG) | 5,351 | 94.95 | 36.33 |
| Steamboat (SSS) | 2,667 | 41.55 | 44.39 |
| Sutter (SUT) | 5,266 | 48.02 | 28.42 |

At the alternate USGS Shag location the same comparison is 91.36 to 37.81 m³/s. At Sutter the number of opposite-sign predictions on confirmed strong currents fell from 955 to 211. Later coverage at Steamboat is limited to two windows. Delta Cross Channel has only one. September 3 at Shag had 639 complete pairs and was excluded from pooled comparisons. Private water trajectories retain November 19’s shorter support. Measured readings have no independent calibration error estimate here.

In the later four windows, Ryer’s main twice-daily oscillation averaged 2,190 m³/s in the measured data, 2,058 m³/s in the original simulation and 2,245 m³/s with all wetlands. The initial description of an excessive oscillation was too general. It is early and too small in this band on average. Its timing improved from 33 minutes early to 4 minutes early. Shag’s measured tide averaged 121 m³/s, with the original at 9 and the combined case at 129. Its early arrival shrank from 93 to 20 minutes. The timing figures are mean signed harmonic offsets, not the error at each individual turning tide.

The pooled discharge error over all observed pairs is dominated by the scale of Ryer Ferry. Five sites improved and five worsened on the later trials. Water-level errors after removing mean offsets decreased at all ten sites. The north/south Liberty redistribution by itself improved nine discharge sites over all supported starts and worsened Miner by 0.74 m³/s. Combining wetlands but omitting Prospect on the earlier dates reduced Ryer from 393 to 195 m³/s and Shag from 91 to 30, but worsened Steamboat from 19.2 to 23.2 m³/s. Inserting Prospect there as well increased Miner from 24.6 to 108 m³/s. Those negative controls prohibit backdating the geometry.

## Read the files

* `stations.csv` gives each clock, week and site. The two following files preserve the paired comparisons. `pooled.csv` uses supported windows only and `tides.csv` keeps the same clocks for the two-frequency decomposition.
* `margins.csv` reports signed trial minus control differences. Negative values favor the trial. `network.csv` includes only the primary placement, so the second Shag position never doubles its weight. A tie means identical numerical RMSE. Small differences may be inconsequential.
* `decision.json` keeps the tests specified in plan.md including the losses that vetoed a general solution. `receipt.json` contains numerical closure and source hashes. The two controls are plain and paired. The latter includes the unchanged Prospect spur. The mapped control is the previously saved Prospect trial without the new subdivision at Shag.
* The original attempt stopped before solving because a topology assertion assumed the unexpanded network. Rechecking the actual expanded state showed the two expected New Hope and West of Snodgrass blocks. Both were preserved in all runs and their initial state accounted for. The failed preflights produced no trajectories. No thresholds changed.

## Reproduce privately

Expose the registered prior study modules including prospect_reference, prospect_spur, prospect_overflow and the original input archives. Set the same W, X and L paths as those studies. Use a new, private directory for every batch.

1. Run `island_run.py SOURCE REFERENCE RAW date:mode` for each of six approved dates and ten modes in island_mesh.py. The six control cases at the second SGG position use `island_control.py SOURCE REFERENCE SPUR_SCORE RAW date`. These reproduce the mapped projection exactly before calculating the second placement.
2. Run `island_grade.py PRIVATE LAB REFERENCE SPUR_SCORE RAW NEW_SCORES` after all 66 records exist. Run `tradeoffs.py NEW_SCORES` to write the station margins. Keep water series and station data private.
3. Copy just the JSON and CSV evidence alongside the code and run `verify_island.py`. The verifier reconstructs eligibility, denominators and all decision tests.
