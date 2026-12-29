# Do the reversal probabilities survive a different sensor heading?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-heading-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Reversal probabilities kept their advantage when the meter axis rotated or the outer bins were omitted.

## Question

The week of paired residuals reduced probability error in the four survey groups. Is that gain an artifact of how the current meter samples the water column?

## Method

Rerun the signed weekly probabilities after rotating each instrument axis by ten degrees in both directions or dropping an additional bin at both ends with seven or more depth bins. Refit on that support. Hold the main heading on the same target observations for each pair. Score the same three signed outcomes at 2 cm/s and each nominal 90% marginal speed range. Compare with each view's own earlier four-week event frequency and the sharp turning prediction. Also remove one survey campaign at a time, identified by the first five characters of its station code. Keep serially dependent samples together. Report actual observations retained and comparisons lost.

## Measured

Keep as an independent-test candidate only if probability error stays below both controls averaged across stations in each group on each support, declines against historical rates for every leave-one-campaign-out average and has no single-station loss above 5% on the primary support. Require the 90% range to contain at least 80% of readings at group level. This is a diagnostic of sensitivity, not a sensor calibration or a confidence interval on skill.

## Results

All 30 instruments supplied all four views. Across the 16 group and support combinations, the probability score was always below both the historical frequency and the deterministic signed estimate.

In the latest four Bay surveys, the paired score was 0.03523 on the original axis, 0.03526 and 0.03687 on the rotated axes, and 0.03050 with fewer bins. The corresponding historical scores were 0.04110, 0.04239, 0.04348 and 0.03501.

Mean range coverage by group and support varied from 84.4% to 97.1%. Across 32 campaign omissions the smallest relative probability improvements were 18.3% against history and 26.8% against direct calls.

## Physics

Changes in the measurement direction and the sampled thickness affected individual events. They did not remove the advantage of accounting for recent joint errors.

## Prediction

This development check passed. An orientation sensitivity check cannot establish instrument accuracy, and the overconfident low-probability bin remains unresolved.

## Decision

Freeze the signed paired-week estimator before testing new deployments. Do not substitute the probabilities for measured flows or for the current public solver.

## Limitations

Reopen the same thirty six-minute NOAA survey instruments from the four previously examined groups. This is development only. Retain the two-layer orientation, raw units and tidal clocks. Forecast only with 28 days before each historical issue and test 14 days. Simulated launch assumes archived observations available immediately. Exclude missing readings in pairs. Reject unsupported cases below 80% history or target and require the last seven training days at 80%. No matched two-layer DSM2 forecast, no new experimental holdout, no evidence about performance with future weather or about any discharge or salinity model.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/energy-flux-heading-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/energy-flux-heading-20261229.json)
