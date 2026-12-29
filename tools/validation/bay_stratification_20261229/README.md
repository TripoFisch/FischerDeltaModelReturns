# When saltier water stays near the bed

At Bay Point the two conductivity meters are nearly eight metres apart vertically. The original two-layer calculation mixed almost all the difference away within a quarter hour. Keeping the lower flow separate worked better, but simply turning off mixing let salt accumulate indefinitely near Van Sickle. We tested a short vertical profile within each channel, with ordinary mixing restored whenever the flow tends to overturn the layers.

**The best transferable result so far is an experiment.** The channel and the profile now transport the same amount of water in each half. Capping the profile's vertical range by the available salt difference between neighboring gauges kept its contrast from growing without support. The same rule improved velocity and both turn times on five supported site-months. It also cut the Bay Point vertical conductivity error at both mesh sizes. It still misses much of the observed salt difference and many opposing currents. No released model was changed.

## What the meters say

Days 15–28 UTC in August 2021, January 2022 and August 2022. Compare the same rows in the [supply experiment](supply.json). The original column is the coupled two-layer straining control on these observations. The new column has 12 equal-volume cells. A 24-cell check is included in the last column.

| Site and measured quantity | Original | 12 cells | 24 cells |
|---|---:|---:|---:|
| Bay Point current error, cm/s | 5.70 | 5.29 | 5.33 |
| Bay Point lower minus upper conductivity error, µS/cm | 2,821 | 2,321 | 2,321 |
| Bay Point flood turn error, minutes | 9.93 | 8.85 | 8.87 |
| Bay Point ebb turn error, minutes | 6.40 | 5.55 | 5.58 |
| Van Sickle current error, cm/s | 4.53 | 3.64 | 3.65 |
| Van Sickle flood turn error, minutes | 6.32 | 4.40 | 4.38 |
| Van Sickle ebb turn error, minutes | 4.85 | 4.80 | 4.79 |

Velocity and conductivity use the mean of monthly RMS errors. Turn errors are absolute differences averaged over common layer reversals. All 522 observed turns were retained. The gauges sample every 15 minutes, making very small timing gains hard to resolve. Bay Point contributes 3,614 matched intervals. Van Sickle contributes 2,688, with no vertical conductivity score because its second sensor has no height identification.

At Bay Point correctly detected opposing currents increased from 14 to 22 of 144 with no false alarms. At Van Sickle they rose from 15 to 38 of 74, but false alarms also rose from 2 to 11. At Toland both periods lack adequate first-half coverage. Its second-half velocity improved while salt error worsened from 41 to 163 µS/cm in January 2022 and from 1,217 to 1,701 in August 2021. Preserve those failures.

## What is still missing

The study prescribes the sampled mean flow and a real horizontal lower-sensor difference. Only vertical salt and relative velocities evolve. The local lower reading contributes to both pressure and the vertical verification target. The remote forcing control and the prior-fortnight salt benchmark make that dependence visible. No model contest or 14-day operational forecast was run.

The [replay guide](reproduce.md) gives the exact equations, cases, field sources and commands. The [audit](checks.txt) includes every alternative, both eligible stations and the partial Toland transfer. A deployment decision would require a separate conservative longitudinal transport test with prognostic depth, incoming salt and current, independent periods, and control of the Van Sickle false alarms.

The [tougher control](retest.json) matters. Carrying the measured mean vertical difference from days 1–14 gave errors of 1,299, 2,625 and 1,430 µS/cm in chronological order. The coupled model lost all three comparisons. Using only the distant Martinez and Mallard Island pressure pair increased the model's average error from 2,321 to 2,453 µS/cm. Its timing correlation was close to zero. Better than the old salt calculation still falls short of useful prediction of the salt front.
