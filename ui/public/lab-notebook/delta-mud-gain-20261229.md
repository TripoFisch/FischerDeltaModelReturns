# Should we trust the whole change in a marsh instrument?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-gain-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Requiring all seven days to agree on the sign of the salt error retains most of the benefit and clears the initial verification checks.

## Question

An isolated salt reading can be unrepresentative of either a large model cell or the next day. How much of a stable signal survives bounded changes in trust?

## Method

On the broad unit solution use one half or three quarters of the previous-week salt update. Independently bound added salt by requiring the consecutive prelaunch daily residuals to agree in sign and by subtracting their median absolute spread. Compare to untouched and full updates, original positions, alternate locations and leave-one-instrument-out. No rate limit learned from evaluation dates.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. At the two marsh stations require lower mean and non-increasing median relative errors across starts, week two and day 14 separately and no >5% station-window loss over matched support. Report both map alternatives and held values. Original point and release corrections stay in scope even if their global contribution is small. No calibration on verification time.

## Results

Half and three-quarter weight reduce mean paired western errors by 8.73% and 12.55%. Requiring a common sign, then subtracting the median absolute spread from the median daily error, reduces them 14.90%. This brings the absolute mean from 4,030.96 to 3,220.70 µS/cm. Ten of twelve improve.

Week two improves 9.74% and day 14 improves 7.88%. All reported map, cadence and reading combinations have lower mean and median relative error over those periods. The largest short loss under the verification stress is 4.92%. Only five of twelve beat holding and just four do in week two.

The wider network averages 433.09 µS/cm with 208 of 233 improving. Wins over the last observation stay at 96 of 231, including 23 of 48 excluded locations and 113 of 220 on day 14. At five better aligned sites, 12 of 15 beat DSM2 QUAL at 607.39 vs 616.17. On five days 11 of 15 win at 592.51 vs 606.86. The broader full panel wins 16 of 21.

## Physics

A smaller, persistent correction carries more useful information into the second week than a single observation. All variants use the original hydraulic solution.

## Prediction

The residual spread removes some apparent signal. There is very little margin below the verification limit. Changing launch inputs is a different test from perturbing the subsequent score.

## Decision

Retain as a development candidate only. Challenge the earlier inputs and the washout mechanism before choosing a method.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-mud-gain-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-mud-gain-20261229.json)
