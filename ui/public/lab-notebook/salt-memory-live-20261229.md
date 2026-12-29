# Can forecasts from earlier dates warn when to trust forecast changes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-live-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The meter’s own earlier errors predicted a useful weight, with very uneven results.

## Question

A rising-salt phase in one month may give an incorrect sign for another, particularly when winds or releases change.

## Method

Start with the frozen two-component controls. Recursively solve a convex least-squares weight between the previous local lunar estimate and hydraulic estimate. Use only fully finished earlier periods, with one vote per site-date after dividing squared losses by the squared previous observed level plus the squared variation. Fit global, leave-target-out and same-site weights, without borrowing September 18 outcomes to tune choices. Use an even split when no history. Lock weights at issue, never at verification. Compare the end-of-period change separately.

## Measured

Use each of the original six dated launches plus September 18, with the first observed result used only after sealing every raw prediction for that launch. Do not let a later initialization train an earlier issue. Require at least 24 valid target readings per scored band and the previous support rule of 126 occupied hours in seven days and a recent reading before any adjustment. Preserve the physical model elsewhere. Measure magnitude, excluded stations, paired hold, deletion of each entire station or start and DSM2 QUAL at five and seven sites on the matching three launches. Keep first five days, week two and day 14 separate. Retain the original seven-window 5 percent station stress gate. Show unmodified control results on identical samples. No direct promotion on known data.

## Results

Using completed earlier forecasts at each station reduced mean error from 433.93 to 389.61 µS/cm and raised wins against holding from 96 to 136 of 231. The separate September interval fell from 493.88 to 296.6. Day 14 across the six starts fell from 434.73 to about 417.0.

The Nov 2 result worsened from 398.9 to 466.3. Against DSM2 this rule won 8 of 15 and 13 of 21 with errors 729.1 and 934.9. Port Chicago had the largest absolute penalty and 57 whole-period losses exceeded 5%.

Pooling previous gauges or excluding the target meter gave 461.7 or 463.1. The benefit requires information about this specific instrument. The first date uses an equal share.

## Physics

Earlier station residuals carry real information about representativeness. The local predictor still misses abrupt changes in regime.

## Prediction

Weights only use earlier completed dates. These seven launches are known development windows, not an unseen season.

## Decision

Reject unrestricted site weights. Investigate bounded physical indicators of changes in regime.

## Limitations

Development test for an optional meter estimate, separate from transport. Seven earlier dates and comparisons have been examined already. The purely historical instrument forecasts use only prior readings. A prediction with a hydraulic input has later boundary information and is conditional. Reporting delay, seasonal dependence and shared sensors prevent interpreting the total as independent samples. No unmonitored location acquires skill from a successful meter.

Development test for an optional meter estimate, separate from transport. Seven earlier dates and comparisons have been examined already. The purely historical instrument forecasts use only prior readings. A prediction with a hydraulic input has later boundary information and is conditional. Reporting delay, seasonal dependence and shared sensors prevent interpreting the total as independent samples. No unmonitored location acquires skill from a successful meter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-live-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-memory-live-20261229.json)
