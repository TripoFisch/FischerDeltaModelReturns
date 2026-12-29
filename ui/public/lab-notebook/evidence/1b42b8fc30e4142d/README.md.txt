# How long should a station forecast remember its starting salt level?

**Keeping the starting correction helped in the first five days. Later, a simple weekly tide often came closer to the measurements.** One promising follow-up lets the starting correction go after day five. It reduced the average two-week error on both later calendars. We had already seen those results when we proposed that change. It needs another test with fresh dates.

This study covers Port Chicago and 42 other Bay and Delta station positions. We measured electrical conductivity in µS/cm as an indicator of salt. At each station and launch we calculated the square root of the average squared difference between prediction and measurement. Each qualifying station start contributes equally to the regional average. Smaller numbers mean closer agreement. A single big miss at a salty station can outweigh many improvements at fresher sites.

**No model change.** These are historical calculations. Even the estimates based only on earlier gauge readings use archived versions of those readings. Their original time of arrival is unknown. The hydraulic simulations also use reconstructed conditions. The comparisons below establish how different estimates fit the measurements on common clocks. They cannot establish who issued the better forecast.

## The original forecast on different calendars

We reproduced [the earlier experiment](../bay_front_cadence_20261229/README.md) on four starts in April and September 2017 and 2018. We froze its equations for April 1, 2022 and April 1 and September 1, 2023. These three historical station windows were new to the forecast formula. A previous project had used them for a different test. Six recent launches in August through November 2026 provided additional comparisons on known dates.

The **recent estimate** takes a tide fitted to the older of two weeks, updates its level and half its change in tidal response and lets the level correction decay over five days. **Longer history** uses up to 28 days, reducing the tide's contribution when the prior variations have little periodic structure. **Transition** begins with the recent estimate and gives it about 37% weight after five days and 6% after two weeks. **Direct weekly tide** uses only the latest week and its closing 25-hour level. **Holding** repeats the last acceptable measurement.

| Historical sample | Starts | Holding | Longer history | Recent estimate | Transition | Direct weekly tide |
|---|---:|---:|---:|---:|---:|---:|
| 2022–23, days 1–5 | 110 | 262.81 | 183.76 | 168.01 | **154.16** | 159.84 |
| 2022–23, week two | 105 | 427.33 | 385.27 | 366.33 | 371.48 | **336.22** |
| 2022–23, day 14 | 108 | 439.46 | 393.92 | 382.34 | 386.40 | **349.60** |
| 2022–23, full window | 106 | 364.89 | 309.02 | 295.15 | 290.85 | **271.01** |
| 2026, days 1–5 | 129 | 603.91 | 422.33 | 414.86 | **399.64** | 434.48 |
| 2026, week two | 132 | 646.17 | 483.97 | 479.90 | 470.80 | **452.63** |
| 2026, day 14 | 133 | 687.76 | 534.62 | 538.08 | 529.76 | **523.40** |
| 2026, full window | 132 | 610.80 | 446.52 | 438.76 | **426.91** | 428.44 |

Each line uses only station starts with both weeks of input support and at least 80% of that line's measurement times. The score window runs to 336 hours except on November 19, which has 332 hours. Overlapping periods within a start describe the same event. [All results](paired.json) include unsupported and partially observed bands separately. The [numerical audit](checks.txt) reproduces the means and station counts.

- **Full-period wins were uneven.** The transition beat holding at 58 of 106 earlier calendar starts and 74 of 132 recent starts. It beat longer history at only 48 and 63 respectively. Losses over 5% against longer history occurred at 37 and 36 starts. Without September 2023, the transition lost to the recent component on the earlier comparison. Without September 3 it also lost on the 2026 comparison.
- **A station-level guard helped at a cost.** Weighting the correction by the agreement between two successive weekly tides cut those large losses from 37 to 8 and from 36 to 11. Average errors rose to 296.45 and 429.57. Changing only the closing tide's phase had little effect. Retaining the initial shift or choosing weights from two previous weeks also failed to improve both leads in both groups.
- **Gauge problems matter.** A simulated 30% spike at each gauge's last reading raised full-period errors to 370.96 and 508.64. Moving all clock labels one hour earlier barely changed the average. Ending the record one day earlier helped on the earlier calendars and hurt in 2026. These are sensitivities. They do not identify an actual instrument fault.

## What happened at Port Chicago?

For the latest two weeks to support an estimate, the preceding week must contain enough recent observations. August 19 and October 3, 2026 had no usable older week. For a broader comparison we use the direct weekly estimate in those cases. This increases support to 213 recent full-period station starts. The November 19 record at Port Chicago had 796 measured times out of 1,328 and misses the full-window coverage rule.

| 2026 start | Measured quarters | Holding | Gauge estimate | Hydraulic replay | Corrected replay | Equal average | DSM2 QUAL |
|---|---:|---:|---:|---:|---:|---:|---:|
| August 19 | 1,276 | 4,299 | 3,181 | 1,806 | 1,824 | 2,370 | N/A |
| September 3 | 1,280 | 4,267 | 2,447 | 1,989 | 1,836 | 2,068 | N/A |
| October 3 | 1,274 | 3,867 | 1,745 | 2,865 | 2,347 | 1,820 | 2,864 |
| October 18 | 1,278 | 3,656 | 1,565 | 3,226 | 2,232 | 1,516 | 3,228 |
| November 2 | 1,290 | 3,793 | 1,928 | 2,540 | 2,022 | 1,670 | 2,543 |
| November 19, sparse diagnostic only | 796 | 4,263 | 2,497 | 2,323 | 2,542 | 2,334 | N/A |

The station estimate struggled on August 19 and September 3. The physical simulation was closer then. In October and early November the station method was closer. Adding the modeled change in the 25-hour level to the local forecast helped on several dates, but it deteriorated to 3,235 in the sparse November 19 diagnostic. A direction change in consecutive 25-hour means on that start suggested using the longer estimate instead. Doing so improved five-day error at Port Chicago from 2,721 to 2,271 and hurt regionally from 400 to 407.

## What did the hydraulic reconstruction add?

The corrected replay compares the station's prelaunch 25-hour block with the model's opening 25 hours. It adds the average offset where at least 75 readings qualify, then lets it fade over 120 hours. The historical trajectory can depend on conditions reconstructed after launch. These adjustments are made to station estimates only. They do not change simulated salt flux or mass.

The existing local estimate and the corrected replay were already useful together. [Reproducing the old combination](mixture.json) showed how little of the improvement could be credited to the latest formula alone. The old midpoint used an earlier local tide with a level correction only when two indicators agreed. The new midpoint uses the transition and falls back to the direct weekly tide where the earlier week is missing. The simpler midpoint uses the direct weekly tide throughout.

| Matched 2026 period | Starts | Holding | Raw replay | Corrected replay | Old midpoint | New midpoint | Simpler midpoint |
|---|---:|---:|---:|---:|---:|---:|---:|
| Days 1–5 | 210 | 538.86 | 399.90 | 313.45 | 301.19 | **287.10** | 294.88 |
| Week two | 214 | 619.99 | 434.84 | 415.70 | 345.35 | 347.61 | **338.21** |
| Day 14 | 215 | 644.73 | 441.67 | 433.65 | 355.00 | 356.65 | **349.16** |
| Full window | 213 | 576.92 | 414.56 | 370.85 | 319.38 | 315.75 | **313.00** |

The new midpoint beat the corrected replay in 151 of 213 full-period cases, with 51 losses over 5%. The largest improvement was at Antioch on September 3, down 791.02. The largest loss was at Port Chicago on August 19, up 546.41. The new midpoint beat the earlier midpoint on the regional average after removing any individual start or station. The simpler midpoint did better on the full window in every such comparison. Reversing the direction of the modeled level change made things markedly worse.

### Against DSM2

The archive has matching historical QUAL results at seven stations on October 3, October 18 and November 2. They cover Bacon Island, Middle River, Prisoners Point, Port Chicago, Collinsville, Antioch and Jersey Point. Positions are less certain at Prisoners Point and Port Chicago, so we show a stricter five-site group too. There is no comparable QUAL score for Emmaton here.

| Sample | Pairs | QUAL | Raw replay | Gauge with weekly fallback | New midpoint | Midpoint beats QUAL |
|---|---:|---:|---:|---:|---:|---:|
| Seven sites, first five days | 21 | 860.91 | 851.02 | 658.98 | 537.80 | 17 of 21 |
| Seven sites, full window | 21 | 859.41 | 853.08 | 749.46 | 595.25 | 17 of 21 |
| Five sites, first five days | 15 | 606.86 | 593.32 | 552.43 | 442.50 | 11 of 15 |
| Five sites, full window | 15 | 616.17 | 607.94 | 691.09 | 491.62 | 11 of 15 |

The gauge estimate alone loses on average at the five better-aligned sites on the full window. The new midpoint improved that average, with four losses over 5% against QUAL. These comparisons use the same measured times. Access to local station history and the hydraulic forcing differ. Neither side represents an independent set of archived, actually issued forecasts.

## Letting go after day five

A [separate follow-up](handover.json) kept the first 120 hours fixed. Then it moved from the two-week transition to the direct weekly tide. A half-cosine takes the old weight smoothly from 1 to 0 over 25 hours. We checked a slower 120-hour change, an abrupt switch, fixed weights and the opposite direction. The largest quarter-hour change attributable to switching alone was 111 µS/cm over the 25-hour transition, 23 for the slower one and 2,831 for the abrupt switch.

| Full-window group | Starts | Keep transition | Direct weekly tide | 25-hour switch | 120-hour switch |
|---|---:|---:|---:|---:|---:|
| 2017–18 station development | 117 | 196.45 | 223.37 | 206.95 | 198.79 |
| 2022–23 stations | 107 | 306.93 | 287.28 | 284.68 | 284.04 |
| 2026 stations | 213 | 407.60 | 408.55 | 402.88 | 399.14 |
| 2026 paired with corrected replay | 213 | 315.75 | 313.00 | 311.02 | 310.26 |

The station fallback adds the previously unsupported April 2022 Port Chicago case to the 2022–23 sample. The 25-hour rule beat the two fixed estimates after omitting any one date or gauge in either later group. It hurt on the 2017–18 development dates and raised 2026 station-only error at Port Chicago from 2,173 to 2,196. Paired with reconstruction, the new rule scored 585.76 against QUAL's 859.41 on 21 starts, winning 18. This final step used the same events that suggested it. Carry both smooth durations to a fresh test before changing a forecast.

## Why the uncertainty bands are still unreliable

The [first interval test](intervals.json) estimated the 10th and 90th percentiles of measured minus forecast error separately by lead day, using only the four earliest starts. A week of local variation provided the scale. On the 1,483 qualifying 2022–23 station days, measured values fell inside the intended 80% interval 82.29% of the time on average. Across 1,847 qualifying station days in 2026, coverage fell to 65.96%.

Port Chicago had the opposite problem in 2026. Its average band covered 98.29% of observations and spanned 15,984 µS/cm. [Removing the predictable tide](coverage.json) before estimating local variation narrowed the average band to 7,375 and brought coverage to 84.02% over 48 station days. Regional coverage fell to 63.56%. No candidate passed the regional and local tests together. Do not use these as operational error bars.

The [reproduction guide](reproduce.md) records the masks, earlier calculations, adverse variants, source access, and all commands to repeat the checks.
