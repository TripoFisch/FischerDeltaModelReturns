# Does the new tide prediction transfer to previously unscored early summer and winter?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-calendar-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

On separate June and December dates the nonlinear correction improved 38 of 41 station starts and cut average error by 10.2%.

## Question

A successful result on earlier familiar years may overstate generality in periods of seasonal changes.

## Method

Use the identical methods as in generalize, with no tuning between cohorts. Acquire 30 days before through 15 days after 1 June and 1 December 08 UTC, 2016 and 2020, on the same 13 USGS stations. Keep both collections separate. Freeze all predictions before looking at the verification periods. Retain any gauge that is missing as a documented exclusion.

## Measured

Require at least 90% prior support on 21 days and 90 of the last 100, no gaps beyond 12 hours. At least 80% whole and within each scored window. Report equally weighted errors, gains, misses, sign and day 14. Require mean and median improvement, no >5% weekly or entire deterioration and check both delays, ±15 minutes and ±3% and unqualified readings. Keep event and net volume checks separate. Report harms. No promotion from repeated dates, isolated site outputs or historical forcing.

## Results

The prior quarter estimate scored 237.65 and the nonlinear version 213.32, with a median improvement of 8.40. The original tide scored 260.72. Holding the last reading scored 975.74 and lost to the new method 40 times. Ten starts lacked earlier support and one lacked targets.

June 2016 improved from 199.79 to 172.99 and December from 299.97 to 280.83. June 2020 improved from 225.32 to 193.82 and December from 222.15 to 200.33.

On day 14 the change was 227.45 to 198.72 at 36 of 41. With one day of input delay the full-duration change was 235.30 to 210.98 at 37 of 41. The worst deterioration across checks was 4.47%.

## Physics

A fixed adjustment transferred to other seasons without importing contemporaneous measurements. A point prediction does not impose an adjustment to water movement.

## Prediction

The method cleared these independent calendar checks. No equally timed external forecast was available.

## Decision

Retain the frozen algorithm as a candidate benchmark and keep these dates separate for any later comparison. No operating switch.

## Limitations

Site starts receive equal weight. Error is root mean square signed-discharge error in m³/s at the native gauge, without smoothing the target. These are reconstructed issue-time estimates with later USGS snapshots. Actual delivery and subsequent revisions are unknown. Sensor perturbations are sensitivity scenarios. Their outcomes are correlated and must not be counted as new forecasts.

Replayed USGS continuous discharge 00060. Later revisions and delivery times unknown. No 2025 access. Prior predictions are sealed before scores. The 2022–24 and 2026 dates were used in earlier studies. June and December of 2016 and 2020 are separate tests of this rule. No common issued external reference identified. Peak times and sign are diagnostics, not ecological thresholds.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-calendar-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-calendar-20261229.json)
