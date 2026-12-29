# Is there room for a less conservative correction without a broader station loss?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-gain-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A stronger starting correction can help, but every extra gain comes with less margin for measurement error.

## Question

The inverse fit cleared all nominal station windows with two regularizers. Does weaker regularization recover more or create a trade-off?

## Method

Compare penalty one-half, one-quarter and one-eighth of a station day on the same initial water and innovations. Keep the unit case and prescribed projection onto the current state. Check monotonicity of the inverse objective for each starting date, independent controls, the original local exclusions and all station windows. Do not select from these six starts for live activation.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation.

## Results

Halving the penalty improved 207 of 233 cases. Mean relative error fell 0.644% overall and 0.410% in week two. It beat holding the reading 98 times instead of 96. The five-site comparison averaged 606.62 against 616.17 µS/cm, with 12 of 15 wins.

Quarter and eighth penalties reduced overall error by 1.19% and 2.08%, but caused three and 16 station-window losses above 5%. Prelaunch residuals decreased at every step.

At the half penalty, a separate 3% downward shift of the verification data produced two losses above 5%. The ordinary control survived.

## Physics

The inverse recovers a larger fraction of the prior signal at a cost in sensitivity to local model and sensor errors.

## Prediction

The half penalty passes the main trial, but the two sensitivity failures prevent promotion.

## Decision

Retain it as a bound on gain. Use the unit penalty as the reference for transfer.

## Limitations

No operational gain selected using these test dates.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-cloud-gain-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-cloud-gain-20261229.json)
