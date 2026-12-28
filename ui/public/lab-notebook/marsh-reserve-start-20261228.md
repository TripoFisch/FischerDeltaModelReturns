# Can a reserve salinity gauge supply a missing restart?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/marsh-reserve-start-20261228.html) · Delta salinity · 2026-12-28 · completed

Using the reserve at First Mallard on November 2 reduced free RMS from 2.535 to 1.126 PSU. Holding still did better at 1.117.

## Question

Can the observed salinity history at First Mallard start the model on both dates, including the one missing USGS?

## Method

Keep the same site and model path. Invert the project's monotonic PSS-78 branch for positive reserve salinity by bisection, require recovery within 1e-8 PSU and do not convert missing values. Compare with the USGS run where available and report the omission otherwise. Test future observation invariance, receipt coverage and failure on implausible readings.

## Measured

Both branches must beat holding and free at both starts, with no greater than five percent RMS loss in any supported band or held site and no such loss against the existing start where available. This is a local research substitute only.

## Results

Using the reserve at First Mallard on November 2 reduced free RMS from 2.535 to 1.126 PSU. Holding still did better at 1.117.

At Second Mallard on days 11–14 error increased from 1.233 to 2.594 PSU. The November 19 results closely followed the USGS treatment.

## Physics

Past salinity could initialize the existing approach with a checked inverse conversion.

## Prediction

Evidence for a reliable substitute is insufficient.

## Decision

Reject automatic reserve substitution.

## Limitations

No matched DSM2 run or verified historical delivery clock. Isolated component on historical water. First Mallard projections fall outside nominal half width. November 2 used observed future boundaries.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-28 · Registered on December 28 before testing this question.
- 2026-12-28 · Results checked on 28 December UTC. Reject automatic reserve substitution.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/marsh-reserve-start-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/marsh-reserve-start-20261228.json)
