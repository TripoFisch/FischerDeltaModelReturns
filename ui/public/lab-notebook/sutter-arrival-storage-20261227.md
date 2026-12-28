# Does the altered inflow still close the balance at the river split?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sutter-arrival-storage-20261227.html) · River budgets and transport · 2026-12-27 · completed

All three runs preserved the sampled pre-issue state and passed the local water balance checks.

## Question

Do these hydrographs preserve the local water budget and the upstream initialization?

## Method

Recompute the midpoint control volume from half the four end channels and all channels 415–420. Sum all external contributions at nodes 335–341. Match original step-mean transport and compare every retained pre-issue discharge, volume and lateral at five-minute steps.

## Measured

Require identical pre-issue samples, nonnegative channel storage and flow-boundary volume integrated with the solver weighting. Require storage residual below 0.01 m³/s RMS and 1 m³/s peak. Distinguish local consistency from a basin-wide mass budget.

## Results

All three runs preserved the sampled pre-issue state and passed the local water balance checks.

Relative to original forcing, Verona removed 115.22 million m³, Verona plus Fair Oaks removed 115.98 million and the full route removed 85.36 million. Storage residuals were 0.00726 to 0.00744 m³/s RMS and stayed below 0.452 at peak.

All 2,065 saved times through issue matched for flows, stored water and laterals. All saved channel volumes stayed positive.

## Physics

The midpoint control volume closes below the declared thresholds while inflow differs after issue.

## Prediction

Local closure establishes numerical consistency, with no independent skill inference.

## Decision

Keep the balance and time-alignment checks for subsequent trials.

## Limitations

One previously studied storm with revised observations. Altering upstream flow breaks the equal-input comparison to DSM2. This test cannot demonstrate an issued forecast win.

The check covers only the river fork.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Keep the balance and time-alignment checks for subsequent trials.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sutter-arrival-storage-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sutter-arrival-storage-20261227.json)
