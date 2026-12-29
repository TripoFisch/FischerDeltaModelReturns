# Does the predicted river actually reverse at the right time?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-events-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A more accurate tide shape also improved when the flow turned, with fewer missed and spurious turns.

## Question

A reduction in overall residuals can coexist with missing reversals or inventing a reversal near slack.

## Method

Compare signs, missed and false reverse hours and one-to-one changes in direction within 90 minutes, same turn, no gap bridging, using the same 13 sites and cases. Preserve native gauge sign. Repeat with a quiet band of 3% of typical prelaunch tidal variation to test ambiguity near slack. Measure lag on paired crossings and count missed and unmatched turns. Use matched 2026 solver results for context. Flag cases with better average but worse event counts.

## Measured

Require at least 90% prior support on 21 days and 90 of the last 100, no gaps beyond 12 hours. At least 80% whole and within each scored window. Report equally weighted errors, gains, misses, sign and day 14. Require mean and median improvement, no >5% weekly or entire deterioration and check both delays, ±15 minutes and ±3% and unqualified readings. Keep event and net volume checks separate. Report harms. No promotion from repeated dates, isolated site outputs or historical forcing.

## Results

On familiar dates 8,600 observed turns gave 1,405 missed and 518 false with the quarter forecast. The partial nonlinear correction missed 1,292 and produced 475 false. Mean absolute lag among matched events fell from 29.37 to 27.10 minutes.

Across 1,832 observed turns on the separate calendar, misses fell from 146 to 129 and false turns from 67 to 57. Matched timing error fell from 28.45 to 25.53 minutes. Wrong direction occupied 7.01% then 6.28% of measured intervals.

Requiring a crossing outside a 3% band also reduced misses from 142 to 123 and false turns from 69 to 55 on the separate dates. The event detector passed identity, shift, censoring, quiet and constant controls.

## Physics

Count each event once within the same continuous series. A few minutes of improvement in an average of quarter-hour errors does not imply minute-scale resolution at a single turn.

## Prediction

Direction and event checks support the average error gains on both sets. Events outside 90 minutes count as unmatched.

## Decision

Keep both event counts and paired timing alongside RMS errors. Do not infer either fish passage or channel transport from this statistic.

## Limitations

Site starts receive equal weight. Error is root mean square signed-discharge error in m³/s at the native gauge, without smoothing the target. These are reconstructed issue-time estimates with later USGS snapshots. Actual delivery and subsequent revisions are unknown. Sensor perturbations are sensitivity scenarios. Their outcomes are correlated and must not be counted as new forecasts. Time is pooled across gauges. The quiet band uses the scale of the tide predicted from earlier measurements.

Replayed USGS continuous discharge 00060. Later revisions and delivery times unknown. No 2025 access. Prior predictions are sealed before scores. The 2022–24 and 2026 dates were used in earlier studies. June and December of 2016 and 2020 are separate tests of this rule. No common issued external reference identified. Peak times and sign are diagnostics, not ecological thresholds.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-mouth-events-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-mouth-events-20261229.json)
