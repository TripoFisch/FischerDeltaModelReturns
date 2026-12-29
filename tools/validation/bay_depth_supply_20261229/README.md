# Why Port Chicago looked too salty in November

**The correction kept an old salt difference for too long.** Port Chicago had grown fresher for several days, then briefly swung back toward higher salt just before the November 19 start. The previous method started with a +3,435 µS/cm adjustment and kept 67% of it even after the ordinary correction faded. Its largest excess came during the saltier part of the simulated tide.

The four river-flow gauges east of the Bay do not show a renewed rise in outflow at launch. Their earlier flow peak could still have been working through the estuary. That remains an explanation to test. Speeding up the arrival of all that freshwater at a single branch spoiled the other dates.

## What the instruments show

Conductivity rises with dissolved salt. Here we use specific conductance in µS/cm. A full observed tide includes both salty and relatively fresh water. Averaging over 25 hours helps compare levels from one day to the next.

| Observation before November 19 | Earlier | Later |
|---|---:|---:|
| Flow past four Delta stations, adjacent 72-hour estimates | 675 m³/s | 445 m³/s |
| Port Chicago, 25-hour means over the prior six cycles | 22,928 | 17,145 in the fifth cycle |
| Port Chicago, fifth to final cycle | 17,145 | 19,260 |
| Grizzly Bay, first to final cycle | 19,106 | 15,992 |
| Collinsville, first to final cycle | 9,401 | 5,531 |

At Port Chicago the first three 25-hour averages **after** launch were 18,419, 16,352 and 15,799. Those readings were used only for verification. Six later blocks met the 75-reading requirement in total. Across the full November window only 796 of 1,328 quarter hours were available. [The station sequence](sequence.json) preserves coverage, timing and phase diagnostics for all six dates.

The uncorrected simulation averaged 203 too high during the saltier half of the November tide. The earlier travel estimate averaged 3,438 too high during that half and 1,329 too high during the fresher half. Shifting the comparison by one quarter hour each way reduced RMS at best from 3,383 to 3,380 on a common interior sample. That is small relative to the offset.

All four [USGS flow series](discharge.json) were provisional. A strict tide-removal filter could not produce a complete four-channel change at any of the six starts because of Dutch Slough gaps. At November 19 the inferred decline was 231 m³/s. Leaving out Dutch Slough as a sensitivity test gave a decline of 218. Removing the tides with a different filter gave a decline of 419 over the three larger sites. Ending a day earlier changed the original estimate to a small increase. The [filter comparison](filtering.json) shows a disagreement in direction at other starts, including October 3. The sum includes water entering or leaving storage. It is not a direct measurement of freshwater arriving at Port Chicago.

## A genuine difference in reporting frequency

On the November launch Mallard Island delivered 23 observations across 23 of the last 25 hours. The usual gap was one hour and the longest was two. The earlier requirement of 75 quarter-hour readings excluded Mallard as an indicator of the inland edge of the front despite its coverage through the day.

| Diagnostic at Port Chicago | Earlier quarter-hour rule | Hourly support allowed |
|---|---:|---:|
| Nearest qualifying fresher station | Collinsville | Mallard Island |
| Estimated volume along that route | 289.81 million m³ | 146.40 million m³ |
| November RMS when testing earlier river flow as the delivery clock | 2,544 | 2,328 |

The existing saline-end estimate does not use this volume. It did not change at Port Chicago. Twelve stations across the region passed the new test on this one date. Letting them inform their neighbors and their own initial levels changed full-window regional error from 374.49 to 373.45. One case deteriorated by over 5%, and two did so in week two. This warrants a reporting-frequency audit on independent dates. We neither filled target gaps nor identified why the archive switched cadence. [See the station support and routes](further.json).

## Did any forecasts get closer to the readings?

These are **historical tests**, with observed inputs cut off at the simulated launch time. The hydraulic calculations also depend on historically reconstructed forcing. Only the standalone gauge controls can run without that later model trajectory. The archive does not establish when revised observations were available to a forecaster.

Each row below averages station root mean square errors, giving every qualifying station and start the same weight. Lower numbers are better. The hydraulic comparison spans 231 station periods with a matched last reading and 294,497 readings. There were 233 eligible measurement periods before requiring a comparable hold. Five starts have 14 full days and November 19 has 332 hours.

| Station estimate | Region | Port Chicago | Cases better than holding the last reading |
|---|---:|---:|---:|
| Unadjusted historical simulation | 436.12 | 2,458 | 96 of 231 |
| Five-day adjustment | 396.34 | 2,134 | 113 of 231 |
| Earlier travel rule | 374.49 | 1,854 | 121 of 231 |
| Release the offset when flow rises | 378.50 | 1,986 | 121 of 231 |
| Use the earlier river flow for continuous flushing | 385.38 | 2,185 | 120 of 231 |
| Move salty and fresh ends separately | 373.34 | 1,849 | 124 of 231 |
| Allow two extra tidal interactions | 369.16 | 1,787 | 123 of 231 |
| Extra interactions and a midpoint for the starting level | 366.57 | 1,661 | 122 of 231 |

The two extra tide terms describe how the daily and twice-daily swings can interact and distort a simple sinusoid. Keeping the earlier level calculation, these terms improved 179 of 231 comparisons. Three worsened by more than 5%, all in November, at Rio Vista Bridge, False River and Old River near Tracy. The mean advantage over the original travel estimate held under each earlier cutoff and both 3% scale changes. These tidal terms had been developed on October 3, October 18 and November 2. The average over the three remaining starts went from 409.70 to 407.33. Their first five days barely changed, from 309.06 to 309.07. On November 19 alone the regional mean rose from 696 to 698.

The midpoint uses the center of the high and low parts of a tidal swing to estimate the initial difference between model and measurement. Adding it to the extra tide terms improved every Port Chicago start and reduced the aggregate mean at each launch, but several individual stations lost ground.

| Lead | Matched periods | Earlier travel | Extra tide terms | Extra tide terms with midpoint | Midpoint losses over 5% against travel |
|---|---:|---:|---:|---:|---:|
| Days 1–5 | 231 | 300.77 | 298.35 | 297.95 | 36 |
| Days 8–14 | 231 | 414.96 | 408.14 | 405.17 | 4 |
| Day 14 | 218 | 403.95 | 400.50 | 397.27 | 4 |
| Whole window | 231 | 374.49 | 369.16 | 366.57 | 10 |

The seven customary comparison stations are Bacon Island, Middle River, Prisoners Point, Port Chicago, Collinsville, Antioch and Jersey Point. Adding Emmaton gives the eight flagged sites. For the other 35 stations, the midpoint moved the first five days from 225.60 to 227.75. With six or 24 hours of recent reports withheld the simpler tide adjustment had a slight regional advantage over the midpoint. The 3% perturbation tests sensitivity. The instrument accuracy at these dates remains unknown.

**DSM2 comparison.** Only October 3, October 18 and November 2 have a matching historical QUAL comparison. The midpoint and extra tide terms averaged 558 against 859 and won 21 of 21 over the full period at seven locations. Over five days the same method won 20 of 21. Removing Port Chicago and Prisoners Point for position uncertainty left 15 of 15 over the whole period and 14 of 15 over five days. There is no new comparison with an issued DSM2 forecast. The other three dates have no competing model score.

**Standalone gauge test.** Among 230 eligible periods, repeating the fitted tide gave 446.19. Adding the average of the most recent one-cycle movements in the two ends of the salt range gave 428.17 and won 149 of 230 against holding. It still worsened 46 cases by more than 5% against the repeating tide. Projecting the two ends independently raised the November Port Chicago error by 1,830. None of the trials establishes accurate future salt delivery.

**Decision.** Keep the hydraulic solver and public forecast unchanged. We used six dates opened in earlier investigations. The tide terms deserve a separate test over new starts and with observed reporting delays. Check the midpoint separately, particularly during the first five days and at hourly stations. For the physical source, measure water speed and salt concentration together at several depths across the channel through several tides. That would help distinguish delivery of new salt from water moving back and forth past one gauge.

[Reproduction guide](reproduce.md) · [Clock and source index](inputs.json) · [Station comparisons](paired.json) · [Follow-up comparisons](probes.json) · [Numerical checks](checks.txt)
