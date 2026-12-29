# Salt timing and forecast uncertainty in San Francisco Bay and the Delta

**The most useful change was to combine two imperfect clues.** One estimates how early or late the tide reached a station in the previous two days. The other asks whether the shape of the salt pulse resembled the one fifteen days earlier. Giving those two estimates equal weight reduced the regional average error in all three calendar groups over both weeks. The gains were small. They were uneven between stations and several individual approaches made timing worse. No operating model changed.

Electrical conductivity is a proxy for salt. All errors below are in µS/cm. For each station and start we averaged the squared differences at the measured quarter hours, then took the square root. Each qualifying station and start counts once in the regional average. This retains the effect of large misses in saltier water. A lower error is better. The measurements use [the earlier snapshots](../bay_tide_memory_20261229/inputs.json) of 43 Bay and Delta sites. They do not cover every station in California.

## What was known

Each station calculation ends at its simulated launch, and scoring begins 15 minutes later. Every method sees the same measured times for scoring. A station needs a sufficiently complete preceding week and observations at 80% or more of a scored period. The latest week controls eligibility even when 15-day-old measurements are missing. See the [measurement rules, code and replay commands](reproduce.md).

The April and September 2017 and 2018 starts informed development. We also used April 2022, April and September 2023, and six starts in August through November 2026. All of them appeared in previous work. We repeated the checks seven days earlier within the same histories. These additional clocks share observations and weather with other tests. The original agency arrival times and revisions are unknown. All scores here are retrospective. They cannot establish the performance of an issued forecast.

## Station estimates

**Earlier method** uses [the 25-hour transition](../bay_tide_memory_20261229/README.md) from the earlier study. **Lag** fits the first 118 hours of the latest week and estimates timing offsets in the last two 25-hour blocks. **Echo** blends half the short variation observed 15 days earlier with the predicted wave. **Guarded echo** reduces that contribution when the past and recent tidal shapes disagree. **Equal average** combines the lag and guarded echo estimates. **Joined** first shifts the tide, then adds the guarded echo. All of these leave the simulated water and salt budgets unchanged.

| Period | Station starts | Hold | Earlier method | Lag | Echo | Guarded echo | Equal average | Joined |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2017–18, both weeks | 117 | 308.01 | 206.95 | 207.60 | 203.04 | 202.35 | 203.28 | 202.77 |
| 2022–23, both weeks | 107 | 394.68 | 284.68 | 284.06 | 290.42 | 287.12 | 283.48 | 286.10 |
| 2026, both weeks | 213 | 576.92 | 402.88 | 402.06 | 398.97 | 397.56 | 398.18 | 397.25 |
| 2022–23, days 1–5 | 111 | 287.85 | 166.92 | 164.39 | 171.91 | 165.92 | 161.71 | 162.56 |
| 2026, days 1–5 | 210 | 538.86 | 346.44 | 344.05 | 342.25 | 341.33 | 340.49 | 339.54 |
| 2026, day 14 | 215 | 644.73 | 490.27 | 489.99 | 479.52 | 481.50 | 483.97 | 481.36 |

Day 14 has 80 possible readings on November 19 and 96 on the other dates. The two-week clock ends at 332 hours on November 19.

The equal average lowered the full-period error on 70 of 107 starts in 2022–23 and 125 of 213 in 2026. It lost on 33 and 74 respectively. None of these two-week losses exceeded 5%. On the first five days in 2026, one of 210 cases worsened by more than 5%. One of 120 older cases also crossed that threshold in the seven-day test with an earlier launch. These misses disqualify the approach under our original safeguard. A simple weekly estimate still beat the equal average in the second week of 2022–23, 353.55 against 354.06. The [complete station scores](joined.csv) and [initial alternatives](scores.csv) retain losses, ties, outages and missing comparisons.

### What timing means

For each eligible 25-hour block we compared the predicted wave at successive quarter-hour shifts, up to two hours either way. We removed the mean first. A weak or flat record cannot resolve timing. The best shift measures how far the shape must move to align with later measurements. It cannot establish an instrument clock error. For days 1–5 the lag estimate reduced the mean absolute shift from 41.46 to 33.99 minutes on 237 usable 2022–23 blocks, and from 58.33 to 55.63 minutes on 556 recent blocks. It made 277 development blocks worse, 44.51 to 53.83 minutes. At Port Chicago the recent full-period shift increased from 22.18 to 23.45 minutes, despite a slightly smaller conductivity error. See [all blocks](timing.csv) and [the audit](results.txt).

### Starting a week earlier

The first comparison window moved back seven days. The last target in the new window is the original launch reading. August 12 and September 26 of 2026 had no usable earlier histories. Only four of the six recent starts contributed.

| Earlier seven-day test | Starts | Hold | Earlier method | Lag | Guarded echo | Equal average | Joined |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2017–18 | 148 | 259.71 | 214.14 | 212.88 | 212.00 | 210.48 | 211.04 |
| 2022–23 | 120 | 367.43 | 231.89 | 227.85 | 231.33 | 228.45 | 228.45 |
| 2026 | 135 | 615.10 | 329.08 | 331.94 | 323.86 | 325.90 | 326.19 |

The lag alone lost its recent advantage. At Port Chicago it raised the four-start mean from 1,898.76 to 1,966.90. The guarded echo reduced it to 1,801.39. The [earlier clocks](earlier.json) and [results](followup.txt) show which launches contributed.

## Port Chicago and DSM2

The simulation comparison is separate. The hydraulic reconstruction can use conditions learned after launch. It was corrected using the same prelaunch level adjustment as the earlier study. The conditional estimates below average that reconstruction and the named station estimate. The same seven stations have archival DSM2 QUAL scores only on October 3, October 18 and November 2, 2026. Excluding uncertain cross sections at Port Chicago and Prisoners Point leaves five sites. The extra calculation can use different forcing and station data from QUAL. This comparison tests estimated concentrations at matching measured times.

| Both weeks | Cases | Holding | QUAL | Earlier midpoint | Guarded echo midpoint | Equal average midpoint |
|---|---:|---:|---:|---:|---:|---:|
| Entire 2026 group | 213 | 576.92 | N/A | 311.02 | 308.99 | 309.76 |
| Seven shared sites | 21 | 1,266.42 | 859.41 | 585.76 | 576.07 | 579.08 |
| Five clearer matches | 15 | 1,011.56 | 616.17 | 486.07 | 485.04 | 486.78 |

The guarded echo midpoint beat QUAL on 19 of 21, including 13 of 15 clearer matches. Both remaining losses exceeded 5%. At five days, on the clearer sites, it slightly worsened our midpoint from 442.50 to 442.95, still below QUAL's 606.86. Without the hydraulic trajectory the joined station estimate lost on average to QUAL at those five sites across both weeks, 673.30 against 616.17. Shifting only the modeled wave did not explain the gains.

At Port Chicago the original station error of 2,195.94 fell to 2,081.67 with the joined estimate across the five recent starts that met full-period coverage. The earlier hydraulic midpoint still did better at 1,856.48. The 15-day echo midpoint lowered that to 1,798.32. The November 19 target had just 796 of 1,328 readings and was excluded from the full-period average.

## What can go wrong when we repeat a pulse?

A missing historical reading can cause the correction to jump to zero. Across the original dates the largest step in this extra contribution at a gap was 2,276.36. Tapering the weight to zero before a gap removed the edge step but left a larger jump elsewhere. The largest change in the extra correction on any quarter was 5,937.31. The contributing observations at Port Chicago came from August 28, 2018 at 17:30 and 17:45 UTC. Four nearby readings were present. The isolated spike-and-recovery test did not flag this pair. We cannot conclude the gauge failed.

Replacing only flagged readings in the historical template left the worst jump unchanged. A triangular smoother acting on the correction cut the peak to 407.68. Restricting the correction to daily and twice-daily waves cut it to 199.90. Either could smooth a genuine salt front. The triangular method retained recent gains but raised full-period 2022–23 error from 284.68 to 285.25. [Wave comparisons](challenge.txt) and the [pulse test](pulses.txt) show both historical clocks.

## How reliable were the ranges?

The intended 80% ranges use only earlier forecast errors. A narrower range earns a better score if it still covers observations. A miss costs ten times the distance outside the nearer edge. Each adequately observed station-day has equal weight. Actual intervals are diagnostic, with no assumptions about gauge accuracy.

| Calibration | 2022–23 covered | 2022–23 score | 2026 covered | 2026 score |
|---|---:|---:|---:|---:|
| Fixed weekly variation | 81.14% | 1,396.79 | 68.77% | 2,074.46 |
| Fixed with changes in daily level | 86.28% | 1,198.99 | 60.84% | 1,651.47 |
| Expanding weekly variation | 80.07% | 1,334.54 | 69.45% | 2,151.74 |
| Expanding with a concentration allowance | 82.68% | 1,058.21 | 69.59% | 1,699.50 |
| Split by previous concentration, nonnegative | 81.88% | 1,030.93 | 71.06% | 1,711.53 |

There were 1,497 older and 2,989 recent station-days. Even the concentration split missed almost 29% of recent readings on this basis. Port Chicago had the opposite problem. Its range covered 94.05%. On day 14 the regional range covered only 66.47%, with 24.42% of readings above it. A logarithmic alternative brought Port Chicago closer to the target but worsened regional scores. **Withhold these ranges.** A stronger test needs independent issue dates, original input delivery times and additional evidence about the changing freshwater supply.
