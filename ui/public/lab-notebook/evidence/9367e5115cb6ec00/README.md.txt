# Salt forecasts at 43 Bay and Delta gauges

**Test an orderly transition between two different lengths of station history on a fresh calendar.** Near launch, the preceding fortnight helps estimate the tidal swing and the latest salt level. In the second week, the earlier method with up to a month of data did better. Blending those two estimates helped in this historical calculation. It also made every qualifying station worse on one April start. Keep the forecast model unchanged.

This study measures electrical conductivity, a salt indicator, in µS/cm. Lower errors are better. Each number averages the root mean square error at each qualifying station and launch with equal weight. That gives coastal stations with large absolute fluctuations considerable influence on the result. The win counts, individual errors and station omissions matter as much as the mean.

## How the forecast changed with lead time

The [linked historical comparison](comparison.json) uses four launches on April 1 and September 1 in 2017 and 2018. The [follow-up](handoff.json) reproduces all 467 earlier station and time-band results for the detailed tide control to within 0.0001 µS/cm. Each row below uses the same observations for all methods. Support can differ between rows. The 80% target rule applies separately to each band.

| Lead | Station starts | Hold latest | Longer history | Recent correction | Blend from launch | Blend after day 5 |
|---|---:|---:|---:|---:|---:|---:|
| Days 1–5 | 112 | 299.44 | 208.36 | 170.36 | 180.11 | 170.36 |
| Days 8–14 | 119 | 303.26 | 206.83 | 229.65 | 196.77 | 191.86 |
| Day 14 | 119 | 285.23 | 196.29 | 255.47 | 195.64 | 196.47 |
| All 14 days | 117 | 308.01 | 216.50 | 210.42 | 196.45 | 188.21 |

The recent correction uses two successive weeks of earlier readings. The older week supplies a predictable tide. The closing week corrects the starting level and half the fitted tidal difference. The longer method estimates up to nine frequencies using as many as 28 days and limits the adjustment when past fluctuations have little tidal structure. The first blend gives the recent estimate full weight at launch, about 37% after five days and 6% after fourteen. The second waits five days to start the same decline.

- **Timing matters.** Starting the transition immediately reduced full-period mean error by 9.3% against longer history and 6.6% against the recent correction. It beat the longer method in 73 of 117 cases and holding in 84. At 28 sites and starts it was over 5% worse than the longer method. Waiting five days yielded a better mean, 66 wins and 45 such losses. A constant half blend reached 192.36. The reverse transition reached 205.15, so part of the gain may come from averaging different errors.
- **A failure worth keeping.** On April 1, 2018, the blend from launch lost at all ten qualifying gauges against longer history. Its mean error of 86.05 also exceeded holding at 79.02. In both Septembers gains at a few salty sites had a large influence. Excluding any one launch still left a mean improvement of 9.46 to 28.13 against the longer method. Excluding any one station left 15.35 to 21.04. These are sensitivity ranges, not statistical confidence intervals.
- **Scope.** All four launch periods and both endpoint scores were known when the transition experiment was registered. The extra blends are exploratory. We have no matching Sturgeon hydraulic or DSM2 series for this calendar. An external model comparison is unavailable. These data cannot establish issued forecast skill.

## What transferred from the 2026 experiments

For the direct tide and restoration tests we also used March 18 and August 18 each year. The eight verification intervals do not overlap. They came from the same earlier archives and had supplied observations or history in other studies. At 43 gauges there were 344 possible station starts. The direct tide qualified on 282 and used 369,451 observed quarter hours. The two-week restoration qualified on 271. The original [supply study](../bay_depth_supply_20261229/README.md) had a hydraulic background. This experiment isolates the correction using a synthetic tide from older station data.

| Matched comparison | Starts | Days 1–5 | All 14 days | Full-period wins |
|---|---:|---:|---:|---:|
| Seven-day fit, add the two tide interactions | 282 | 230.79 → 230.56 | 303.02 → 302.26 | 151 |
| Fourteen-day fit, add the same interactions | 279 | 226.45 → 223.98 | 304.41 → 302.42 | 180 |
| Restore older tide, add the interactions | 271 | 209.59 → 207.44 | 288.30 → 286.19 | 184 |
| Restore older tide, also shift toward the midpoint | 271 | 209.59 → 209.45 | 288.30 → 287.83 | 141 |
| Move the salt front toward a nearby gauge | 282 | 230.56 → 245.95 | 302.26 → 337.59 | 53 |

Adding the two tide interactions to the restoration produced small but consistent paired differences across the two years. The median improvement was only 0.018 µS/cm. No whole-period loss against that particular control exceeded 5%, yet the revised forecast beat holding in only 153 of 271 cases. The same change to the direct seven-day tide hurt 2017. The midpoint shift also introduced 35 losses above 5% in days 1–5. Timing and position of the salt source remain a larger limit.

## What happened at Port Chicago

Only five launches qualified. Holding the last reading averaged 2,122.92 over five days. The direct tide with interactions scored 1,272.05 and the corrected older tide 1,241.55. Both beat holding in all five. By fourteen days, holding averaged 2,183.82 against 2,324.72 and 2,569.65 respectively. Both estimates then won in only three of five starts.

The [movement diagnostic](cycles.json) shows why a fixed trend is risky. Port Chicago was freshening before all three supported 2018 starts. On March 18, the previous 25 hours averaged 8,111. The next two periods averaged 5,928 and 4,487. After several missing periods the reading was much lower. The precise transition is unresolved. Moving the estimate toward the fresher Mallard Island level cut the fortnight error from 6,126 to 4,229, still above holding at 3,393. In August and September, conductivity rose again instead. The same movement increased errors from 3,596 to 5,670 and from 1,726 to 3,341. Holding the front longer or requiring a neighboring decline failed broadly too. The current channel graph supplies a possible path only. A real supply forecast needs a directional flow constraint and an estimate of how long the freshening will last.

## What to check next

The [hourly test](hourly.json) retained one of every four prelaunch quarter hours. At the 272 starts supported at every offset, the direct tide moved from 310.39 to between 310.09 and 311.23. No genuinely hourly record qualified to test that result here. Test real reporting patterns, time of publication and outages before changing gauge eligibility. The next forecast test needs new dates and a fixed transition rule, including a wet spring, against both component forecasts, holding and any comparable issued model. See the [replay guide](reproduce.md), [input receipts](inputs.json) and [full audit](checks.txt).
