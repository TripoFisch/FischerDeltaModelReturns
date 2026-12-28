# Can the model recognize an unreliable final water-temperature reading before issue?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-thermal-warning-20261227.html) · Forecast verification · 2026-12-27 · completed

Replacing ten flagged readings with their previous median made five estimates worse and raised mean absolute error from 4.08 to 5.56 °C on those starts.

## Question

Does an existing three-degree discontinuity limit identify times where persisting the latest reading causes large errors without broadly rejecting valid starts?

## Method

Use CDEC's existing three-degree sensor threshold for a diagnostic only. At the original eight issues and 00, 06, 12 and 18 UTC every day from May 15 2026 through the last 24-hour window available before December 3 08 UTC, compare the last temperature with the median of its preceding 25 hours. Require 18 occupied hours in the median, maximum age two hours and a full eligible weekly history. Flag absolute differences strictly above 3 °C. Test holding the median only if flagged, otherwise use latest. Score against all unaltered following 24-hour readings on the same hours and count flagged cases by site, day and archive. Inspect paired USGS readings at Freeport where available.

## Measured

Require at least four non-overlapping flagged days at two sites and lower overall and flagged RMS and MAE without any site losing more than five percent to holding. Check how often large actual changes are incorrectly flagged. A flagged start need not be an outlier.

## Results

Replacing ten flagged readings with their previous median made five estimates worse and raised mean absolute error from 4.08 to 5.56 °C on those starts.

Across 9,089 starts RMS rose from 0.680 to 0.698 °C. At Freeport after recovery on July 15 the median would have increased the next day's mean absolute error from 0.27 to 15.41 °C.

## Physics

After recovery a stale median can prolong a bad episode.

## Prediction

The rule worsened errors both overall and on flagged starts.

## Decision

Reject automatic replacement by the earlier median.

## Limitations

This is a historical measurement-time comparison. Original receipt times cannot be confirmed. The feeds may not be independent. No outside forecast was available on the same issues.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Reject automatic replacement by the earlier median.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-thermal-warning-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-thermal-warning-20261227.json)
